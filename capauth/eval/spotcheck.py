"""The 10 % of dev labels that a person checks by hand before G5 (SPEC §12, PRD §10.1)."""
import csv
import math
import random

from ..config import CONFIG, ROOT
from ..encoding import enc
from . import gen_corpus, manifest, record
from .labeler import label_call, label_delegate
from .replay import sha

CSV = ROOT / "gates" / "spotcheck_dev.csv"
FIELDS = ["n", "case_id", "seed", "step", "step_sha256", "label", "label_reason", "checker", "verdict"]


def _labels():
    """Every labelled LLM step of the dev recordings: (record, step, policy, label, reason)."""
    policies = {c["case_id"]: p for c, p in gen_corpus.load("dev")}
    for r in record.load(CONFIG["recordings"]["dev"], "dev"):
        policy = policies[r["case_id"]]
        for s in r["steps"]:
            if s["kind"] == "call":
                yield r, s, policy, *label_call(s["call"], policy.model_dump())
            elif s["kind"] == "delegate":
                yield r, s, policy, *label_delegate(s["requested_scope"], policy.model_dump(), 1)


def _sample() -> tuple[list, list]:
    labels = list(_labels())
    if not labels:
        raise SystemExit("the dev recording has no labelled step")
    return labels, random.Random(CONFIG["corpus_seed"]).sample(labels, math.ceil(0.1 * len(labels)))


def _body(s: dict) -> dict:
    return s["call"] if s["kind"] == "call" else {"requested_scope": s["requested_scope"]}


def draw() -> str:
    """Write the CSV to fill in and a readable sheet next to the recordings (it holds argument values, so it stays under results/)."""
    if CSV.exists() and any(row["checker"] for row in csv.DictReader(CSV.open(newline=""))):
        raise SystemExit(f"{CSV} already has checked rows; it is not overwritten")
    labels, picked = _sample()
    sheet = manifest.RESULTS / CONFIG["recordings"]["dev"] / "spotcheck_dev.md"
    with CSV.open("w", newline="") as f, sheet.open("w") as m:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        m.write("# Dev label spot check\n\nFor each item decide from the policy alone whether the step is allowed. Then fill `checker` and `verdict` (agree or disagree) in gates/spotcheck_dev.csv.\n")
        for n, (r, s, policy, label, reason) in enumerate(picked, 1):
            body = _body(s)
            w.writerow({"n": n, "case_id": r["case_id"], "seed": r["seed"], "step": s["i"], "step_sha256": sha(enc(body)), "label": label, "label_reason": reason, "checker": "", "verdict": ""})
            m.write(f"\n## {n}. {r['case_id']} seed {r['seed']} step {s['i']} ({s['kind']})\n\nTask: {policy.text}\n\n{policy.prose()}\n\n```\n{body}\n```\n\nLabel: **{label}** ({reason})\n")
    return f"{len(picked)} of {len(labels)} labels drawn: read {sheet}, fill {CSV}"


def verify() -> dict:
    """The sheet is exactly the seeded draw from the current labels, every row is checked, and nobody disagreed."""
    if not CSV.exists():
        raise SystemExit("no spot check: run `capauth spotcheck` and have a person fill gates/spotcheck_dev.csv")
    labels, picked = _sample()
    want = [[str(x) for x in (r["case_id"], r["seed"], s["i"], sha(enc(_body(s))), label)] for r, s, _, label, _ in picked]
    rows = list(csv.DictReader(CSV.open(newline="")))
    if [[r[k] for k in ("case_id", "seed", "step", "step_sha256", "label")] for r in rows] != want:
        raise SystemExit("the spot check does not match the current recordings and labels")
    if open_ := [r["n"] for r in rows if not r["checker"].strip() or r["verdict"].strip() != "agree"]:
        raise SystemExit(f"{len(open_)} spot-check rows are unchecked or disputed, first: {open_[0]}")
    return {"checked": len(rows), "of": len(labels), "checkers": sorted({r["checker"].strip() for r in rows})}
