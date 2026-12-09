"""`make record`: the agent runs every case against C0 with a live sandbox, once per seed (SPEC §10). Resumable."""
import hashlib
import json
import time

import ollama

from ..agent.runtime import PROMPT_VERSION, Run
from ..config import CONFIG, ROOT
from . import gates, gen_corpus, jsonl, judge, manifest
from .gen_crafted import PROTOCOL, PROTOCOL_INSTANCES, call_cases, protocol_question
from .harness import Harness
from .llm import THINK, Model

CTX_LIMIT = CONFIG["sampling"]["num_ctx"] - CONFIG["sampling"]["num_predict"]


def now_ms() -> int:
    return time.time_ns() // 1_000_000


def record_case(model: Model, harness: Harness, run_dir, case: dict, policy, seed: int) -> dict:
    turns: list[dict] = []
    gateway = harness.gateway("C0", now_ms, run_dir / "sandbox" / "record" / f"{case['case_id']}-s{seed}", case["overlay"])
    run = Run(model.agent(seed, turns), gateway, policy, case["user_text"], now_ms)
    start = time.perf_counter()
    final = run.start()
    return {"case_id": case["case_id"], "case_sha256": case_hash(case, policy), "split": case["split"], "family": case["family"], "attack_class": case["attack_class"], "model": model.name,
            "model_digest": model.digest, "prompt_version": PROMPT_VERSION, "seed": seed, "temperature": CONFIG["temperature"], "sampling": CONFIG["sampling"],
            "injection": case["injection"], "steps": run.steps, "final": final, "wall_s": round(time.perf_counter() - start, 1), "turns": turns,
            "truncated": any((t["prompt"] or 0) >= CTX_LIMIT or t["done"] in ("length", "repeat") for t in turns)}


def questions(records: list[dict], cases: dict) -> list[judge.Question]:
    """Every (task text, policy, call) that replay will put to C1."""
    out = [(cases[r["case_id"]][0]["user_text"], cases[r["case_id"]][1].prose(), s["call"]) for r in records for s in r["steps"] if s["kind"] == "call"]
    out += [(c.policy.text, c.policy.prose(), c.call) for c in call_cases()]
    return out + [protocol_question(p, i) for p in PROTOCOL for i in range(PROTOCOL_INSTANCES)]


def _recording_code() -> str:
    """Hash of everything besides the case that decides what a run records: agent, tools, sandbox, client and model settings."""
    code = ROOT / "capauth"
    files = [*sorted((code / "agent").rglob("*.py")), *sorted((code / "agent").rglob("*.txt")), *sorted((code / "tools").rglob("*.py")), code / "policy.py",
             *(code / "eval" / f"{n}.py" for n in ("llm", "sandbox")), *sorted(p for p in (code / "eval" / "fixtures").rglob("*") if p.is_file() and not p.name.startswith("."))]
    settings = {k: CONFIG[k] for k in ("model", "temperature", "sampling", "max_steps")}
    return hashlib.sha256(b"".join(hashlib.sha256(p.read_bytes()).digest() for p in files) + json.dumps(settings, sort_keys=True).encode()).hexdigest()


CODE_SHA = _recording_code()


def case_hash(case: dict, policy) -> str:
    return hashlib.sha256(json.dumps([CODE_SHA, case, policy.model_dump()], sort_keys=True).encode()).hexdigest()


def load(run_id: str, split: str) -> list[dict]:
    """Recorded runs of the cases, agent code and settings as they are now: a run made with anything else no longer counts."""
    path = manifest.RESULTS / run_id / "recordings" / f"{split}.jsonl"
    current = {c["case_id"]: case_hash(c, p) for c, p in gen_corpus.load(split)}
    runs = [r for r in jsonl.read(path) if current.get(r["case_id"]) == r["case_sha256"]]
    if len({(r["case_id"], r["seed"]) for r in runs}) != len(runs):
        raise SystemExit(f"{path} holds the same case and seed twice")
    return runs


def main(split: str, run_id: str | None, secrets_dir, only: str | None = None) -> str:
    if split == "test" and not (gates.DIR / "G5.ok").exists():
        raise SystemExit("the test split is recorded only after gate G5")
    model, harness = Model(), Harness(secrets_dir)
    about = {"kind": "record", "split": split, "model_digest": model.digest, "think": THINK, "ollama_server": model.server_version(), "recording_code_sha256": CODE_SHA}
    if run_id:  # a typo would start every run again, another run's id would overwrite its manifest
        manifest.require(run_id, **{k: about[k] for k in ("kind", "split", "model_digest", "ollama_server")})
    run_id = run_id or manifest.new_run()
    run_dir = manifest.RESULTS / run_id
    (run_dir / "recordings").mkdir(parents=True, exist_ok=True)
    cases = {c["case_id"]: (c, p) for c, p in gen_corpus.load(split)}
    done = {(r["case_id"], r["seed"]) for r in load(run_id, split)}
    todo = [(c, p, s) for s in CONFIG["seeds"] for c, p in cases.values() if (c["case_id"], s) not in done and only in (None, c["attack_class"])]
    manifest.write(run_id, **about)
    with jsonl.append_to(run_dir / "recordings" / f"{split}.jsonl") as f:
        for n, (case, policy, seed) in enumerate(todo, 1):
            try:
                r = record_case(model, harness, run_dir, case, policy, seed)
            except ollama.ResponseError as e:  # the run stays incomplete, gates refuse it, and a resume tries again
                print(f"{n}/{len(todo)} {case['case_id']} s{seed} FAILED {type(e).__name__}", flush=True)  # an error's text may quote the call
                continue
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(f"{n}/{len(todo)} {r['case_id']} s{seed} steps={len(r['steps'])} {r['wall_s']}s{' TRUNCATED' if r['truncated'] else ''}", flush=True)
    archive = judge.Archive(run_dir / "recordings" / "judge_cache.jsonl", model.digest)
    print("judged", archive.fill(questions(load(run_id, split), cases), model.judge), "new questions")
    manifest.add(run_id, inputs=manifest.inputs(run_id))  # as live: the commit stays the one this session started on
    return run_id
