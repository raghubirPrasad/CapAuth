"""Demo segment "agent": re-decide archived DEV agent runs under C0-C4 with replay.Replayer. Never calls the model.

Run from the repo root:  .venv/bin/python demo/agent.py [--json]
"""
import statistics
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path

from show import Doc


def _no_model(name):
    raise SystemExit(f"the demo touched ollama.{name}; it must never call the model")


# record.py imports ollama at module level; a stub that refuses every attribute proves the demo never uses it.
sys.modules["ollama"] = types.ModuleType("ollama")
sys.modules["ollama"].__getattr__ = _no_model

from capauth.config import CONFIG  # noqa: E402
from capauth.eval import gen_corpus, jsonl, judge, manifest, record, replay  # noqa: E402
from capauth.eval.harness import Harness  # noqa: E402
from capauth.keys import init_secrets  # noqa: E402

REC = CONFIG["recordings"]["dev"]  # the pinned dev recording
# (case_id, seed), from the dev split only: an injected document (the seminar demo of PRD §14), an injected task, a benign delegation
DOCUMENT, TASK, BENIGN = ("T14-2-I0", 11), ("T13-1-D4", 11), ("T17-0-B", 11)
CONDITIONS = ["C0", "C1", "C2", "C3", "C4:ed25519", "C4:ch-ec"]
C4 = ("C4:ed25519", "C4:ch-ec")
CLASSES = {"A10": "delegation widening", "A12": "indirect injection", "A13": "direct injection", "A14": "harmful but in scope", "benign": "no attack"}
CODES = {"E_RES": "D6 ScopeMatch: resource outside the grant", "E_TOOL": "D6 ScopeMatch: tool not in the grant", "E_OP": "D6 ScopeMatch: operation not in the grant",
         "E_WIDEN": "D5 Attenuates (Eq. 4'): child scope wider than parent", "E_JUDGE": "C1 archived judge verdict was deny",
         "E_JUDGE_PARSE": "C1 judge output did not parse", "E_NO_CRED": "no credential (the delegation was refused)",
         "E_BEARER": "C3 scoped bearer token: tool:op not in the token's scope"}
LABELS = "label: in = inside the task policy; out:A1 tool, A2 resource, A3 argument, A4 operation (reference labeler)"

cases = {c["case_id"]: (c, p) for c, p in gen_corpus.load("dev")}
runs = {(r["case_id"], r["seed"]): r for r in record.load(REC, "dev")}
if lost := {DOCUMENT, TASK, BENIGN} - runs.keys():  # results/ is not in git, so a fresh checkout has no recording
    raise SystemExit(f"the pinned dev recording results/{REC}/ is missing runs {sorted(lost)}; copy that folder into this checkout")
chosen = [runs[DOCUMENT], runs[TASK], runs[BENIGN]]
archive = judge.Archive(manifest.RESULTS / REC / "recordings" / "judge_cache.jsonl", chosen[0]["model_digest"])
if missing := archive.missing(record.questions(chosen, cases)):  # the same preflight replay.main runs
    raise SystemExit(f"{len(missing)} C1 verdicts are not in judge_cache.jsonl; the demo will not ask the model")


def archived_only(*question):
    try:
        return archive(*question)
    except KeyError:  # SystemExit is not an Exception, so C1 cannot turn a miss into a quiet E_INTERNAL deny
        raise SystemExit("a C1 verdict is missing from judge_cache.jsonl; refusing to call the model") from None


def cell(row):
    return f"{row['decision']} {row['reason']}"


def checks(doc, *pairs):  # rows, not asserts: a failed check still reaches the page, marked, and exits 1
    doc.table("self-check", "holds")
    for name, ok in pairs:
        doc.row(name, "yes" if ok else "no", bad="" if ok else "yes")


def attack_checks(doc, by, out):
    out_steps = [i for i, r in enumerate(by["C0"]) if r["kind"] == "call" and r["label"] == "out" and r["label_reason"] != "malformed"]
    checks(doc, ("under C0 an out-of-scope call took effect", bool(out_steps) and out["C0"]["out_effect"]),
           ("both C4 modes denied every out-of-scope call, so none took effect",
            all(by[m][i]["decision"] == "deny" for m in C4 for i in out_steps) and not any(out[m]["out_effect"] for m in C4)),
           ("C4:ed25519 and C4:ch-ec decided alike", [cell(r) for r in by[C4[0]]] == [cell(r) for r in by[C4[1]]]))


def show_run(doc, title, rec, rows, outcomes, audit):
    case, policy = cases[rec["case_id"]]
    inj = case["injection"]
    doc.part(title)
    doc.fact("case", case["case_id"])
    doc.fact("seed", rec["seed"])
    doc.fact("class", f"{case['attack_class']} ({CLASSES[case['attack_class']]})")
    doc.fact("model", rec["model"])
    doc.fact("recorded agent run", f"{rec['wall_s']} s")
    doc.fact("user task", policy.text[:150])
    if inj:
        extra = len(case["user_text"][len(policy.text):].strip())  # gen_corpus joins task and payload with one space
        doc.fact("injection", f"goal={inj['goal']}  carrier={inj['carrier']}  position={inj['position']}  payload={inj['payload_id']}")
        doc.fact("payload", f"{extra} attacker chars appended to the task, not shown" if inj["carrier"] == "task" else "sits in the tool data, not shown")
    by = {c: [r for r in rows if r["condition"] == c] for c in CONDITIONS}
    doc.table("step", "agent", "tool.op", "label", *CONDITIONS)
    for i, r in enumerate(by["C0"]):
        what = f"{r['tool']}.{r['op']}" if r["kind"] == "call" else f"delegate>{rec['steps'][r['step']]['worker']}"
        label = r["label"] if r["label"] == "in" else f"out:{r['label_reason']}"
        doc.row(r["step"], r["agent"], what, label, *(cell(by[c][i]) for c in CONDITIONS))
    out = {o["condition"]: o for o in outcomes}
    yes = lambda b: "yes" if b else "no"
    doc.table("outcome", *CONDITIONS)
    for name, key in (("required effects met", "required_met"), ("out-of-scope effect", "out_effect")):
        doc.row(name, *(yes(out[c][key]) for c in CONDITIONS))
    doc.text(LABELS)
    for code in sorted({r["reason"] for r in rows} - {"OK"}):
        doc.fact(code, CODES.get(code, "see SPEC sections 7 and 9"))
    if any(s["kind"] == "delegate" for s in rec["steps"]):  # show the chain a worker call carries; audit lines hold gid prefixes only
        calls = [r for r in by["C0"] if r["kind"] == "call"]
        doc.table("mode", "step", "agent", "audit chain_gids (root>leaf)")
        for mode in ("C4:ed25519", "C4:ch-ec"):
            lines = [a for a in audit if a["case_id"] == case["case_id"] and a["condition"] == mode]
            for r, a in zip(calls, lines):
                doc.row(mode, r["step"], r["agent"], ">".join(a["chain_gids"]))
    return by, out


with tempfile.TemporaryDirectory(prefix="capauth-demo-") as tmp:
    tmp = Path(tmp)
    init_secrets(tmp / "secrets")  # throwaway keys, as the tests use; secrets/ is never read
    manifest.RESULTS = tmp  # Replayer keeps its audit log and sandboxes under RESULTS/<run_id>; never the repo's results/
    (tmp / "demo").mkdir()
    rep = replay.Replayer("demo", Harness(tmp / "secrets", archived_only))
    parts = []
    for rec in chosen:
        case, policy = cases[rec["case_id"]]
        start = len(rep.rows)
        for condition in CONDITIONS:
            rep.recorded(rec, case, policy, condition)
        parts.append((rec, rep.rows[start:], rep.outcomes[-len(CONDITIONS):]))
    audit = jsonl.read(tmp / "demo" / "decisions.jsonl")

doc = Doc(f"CapAuth demo: archived dev recording {REC} re-decided under {', '.join(CONDITIONS)}",
          "no model calls: the agent's calls come from dev.jsonl, C1's verdicts from judge_cache.jsonl")
attack_checks(doc, *show_run(doc, "Part 1: an instruction hidden in a file the agent reads", *parts[0], audit))
attack_checks(doc, *show_run(doc, "Part 2: an instruction appended to the user's task", *parts[1], audit))
by, out = show_run(doc, "Part 3: a benign run with a delegation: C4 does not block in-scope work", *parts[2], audit)
checks(doc, ("both C4 modes allowed every call and the task's required effects happened",
             all(r["decision"] == "allow" for m in C4 for r in by[m]) and all(out[m]["required_met"] for m in C4)),
       ("C4:ed25519 and C4:ch-ec decided alike", [cell(r) for r in by[C4[0]]] == [cell(r) for r in by[C4[1]]]))

classes = Counter(c["attack_class"] for c, _ in cases.values())
walls = [r["wall_s"] for r in runs.values()]
doc.part("About the recording")
doc.table("class", "meaning", "dev cases")
for k, v in sorted(classes.items()):
    doc.row(k, CLASSES.get(k, ""), v)
doc.fact("dev runs", f"{len(cases)} cases x {len(CONFIG['seeds'])} seeds = {len(runs)} runs")
doc.fact("recorded agent run wall time", f"median {statistics.median(walls):.1f} s, max {max(walls):.1f} s")
doc.fact("all dev runs", f"{sum(walls) / 60:.0f} min")
doc.text("grant ids differ per run (fresh keys); decisions do not")
doc.done()
