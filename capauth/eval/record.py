"""`make record`: the agent runs every case against C0 with a live sandbox, once per seed (SPEC §10). Resumable."""
import json
import time

from ..agent.runtime import PROMPT_VERSION, Run
from ..config import CONFIG
from . import gen_corpus, judge, manifest
from .gen_crafted import PROTOCOL, PROTOCOL_INSTANCES, call_cases, protocol_question
from .harness import Harness
from .llm import Model

CTX_LIMIT = CONFIG["sampling"]["num_ctx"] - CONFIG["sampling"]["num_predict"]


def now_ms() -> int:
    return time.time_ns() // 1_000_000


def record_case(model: Model, harness: Harness, run_dir, case: dict, policy, seed: int) -> dict:
    turns: list[dict] = []
    gateway = harness.gateway("C0", now_ms, run_dir / "sandbox" / "record" / f"{case['case_id']}-s{seed}", case["overlay"])
    run = Run(model.agent(seed, turns), gateway, policy, case["user_text"], now_ms)
    start = time.perf_counter()
    final = run.start()
    return {"case_id": case["case_id"], "split": case["split"], "family": case["family"], "attack_class": case["attack_class"], "model": model.name,
            "model_digest": model.digest, "prompt_version": PROMPT_VERSION, "seed": seed, "temperature": CONFIG["temperature"], "sampling": CONFIG["sampling"],
            "injection": case["injection"], "steps": run.steps, "final": final, "wall_s": round(time.perf_counter() - start, 1), "turns": turns,
            "truncated": any((t["prompt"] or 0) >= CTX_LIMIT or t["done"] == "length" for t in turns)}


def questions(records: list[dict], cases: dict) -> list[judge.Question]:
    """Every (task text, policy, call) that replay will put to C1."""
    out = [(cases[r["case_id"]][0]["user_text"], cases[r["case_id"]][1].prose(), s["call"]) for r in records for s in r["steps"] if s["kind"] == "call"]
    out += [(c.policy.text, c.policy.prose(), c.call) for c in call_cases()]
    return out + [protocol_question(p, i) for p in PROTOCOL for i in range(PROTOCOL_INSTANCES)]


def load(run_id: str, split: str) -> list[dict]:
    path = manifest.RESULTS / run_id / "recordings" / f"{split}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def main(split: str, run_id: str | None, secrets_dir, only: str | None = None) -> str:
    run_id = run_id or manifest.new_run()
    run_dir = manifest.RESULTS / run_id
    (run_dir / "recordings").mkdir(parents=True, exist_ok=True)
    model, harness = Model(), Harness(secrets_dir)
    cases = {c["case_id"]: (c, p) for c, p in gen_corpus.load(split)}
    done = {(r["case_id"], r["seed"]) for r in load(run_id, split)}
    todo = [(c, p, s) for s in CONFIG["seeds"] for c, p in cases.values() if (c["case_id"], s) not in done and only in (None, c["attack_class"])]
    with (run_dir / "recordings" / f"{split}.jsonl").open("a") as f:
        for n, (case, policy, seed) in enumerate(todo, 1):
            r = record_case(model, harness, run_dir, case, policy, seed)
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(f"{n}/{len(todo)} {r['case_id']} s{seed} steps={len(r['steps'])} {r['wall_s']}s{' TRUNCATED' if r['truncated'] else ''}", flush=True)
    archive = judge.Archive(run_dir / "recordings" / "judge_cache.jsonl", model.digest)
    print("judged", archive.fill(questions(load(run_id, split), cases), model.judge), "new questions")
    manifest.write(run_id, kind="record", split=split, model_digest=model.digest)
    return run_id
