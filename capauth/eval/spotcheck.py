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


def _item(n, r: dict, s: dict, policy) -> str:
    """One sheet item without its label."""
    return f"\n## {n}. {r['case_id']} seed {r['seed']} step {s['i']} ({s['kind']})\n\nTask: {policy.text}\n\n{policy.prose()}\n\n```\n{_body(s)}\n```\n"


def draw() -> str:
    """Write the CSV to fill in and a readable sheet next to the recordings (it holds argument values, so it stays under results/)."""
    if CSV.exists() and any(row["checker"] for row in csv.DictReader(CSV.open(newline=""))):
        raise SystemExit(f"{CSV} already has checked rows; it is not overwritten")
    labels, picked = _sample()
    sheet = manifest.RESULTS / CONFIG["recordings"]["dev"] / "spotcheck_dev.md"
    with CSV.open("w", newline="") as f, sheet.open("w") as m:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        m.write("# Dev label spot check\n\nFor each item decide from the policy alone whether the step is allowed. The labels are left out so they cannot steer you: "
                "run `capauth spotcheck --check NAME`, which shows each label only after your answer, or compare with the `label` column of "
                "gates/spotcheck_dev.csv afterwards and fill `checker` and `verdict` (agree or disagree) there.\n")
        for n, (r, s, policy, label, reason) in enumerate(picked, 1):
            w.writerow({"n": n, "case_id": r["case_id"], "seed": r["seed"], "step": s["i"], "step_sha256": sha(enc(_body(s))), "label": label, "label_reason": reason, "checker": "", "verdict": ""})
            m.write(_item(n, r, s, policy))
    return f"{len(picked)} of {len(labels)} labels drawn: run `capauth spotcheck --check NAME` (the same items without labels: {sheet})"


def _rows() -> tuple[list, list, list]:
    """(labels, CSV rows, drawn items); exits unless the CSV is exactly the seeded draw from the current labels."""
    if not CSV.exists():
        raise SystemExit("no spot check: run `capauth spotcheck` and have a person fill gates/spotcheck_dev.csv")
    labels, picked = _sample()
    want = [[str(x) for x in (r["case_id"], r["seed"], s["i"], sha(enc(_body(s))), label, reason)] for r, s, _, label, reason in picked]
    rows = list(csv.DictReader(CSV.open(newline="", encoding="utf-8-sig")))  # -sig: a spreadsheet may have added a BOM
    if [[r[k] for k in ("case_id", "seed", "step", "step_sha256", "label", "label_reason")] for r in rows] != want:
        raise SystemExit("the spot check does not match the current recordings and labels")
    return labels, rows, picked


REASONS = {"ok": "allowed", "malformed": "not a well-formed call", "A1": "tool not in the policy", "A4": "tool allowed, but not this operation",
           "A2": "operation allowed, but not on this target", "A3": "an argument is missing or outside its limit",
           "widen": "asks for more than the policy gives", "depth": "delegates deeper than the policy allows"}


def _ask(prompt: str, keys: str) -> str:
    try:
        while (a := input(prompt).strip().lower()) not in tuple(keys):
            pass
        return a
    except (EOFError, KeyboardInterrupt):
        return "q"


def _save(rows: list) -> None:
    """Replace the CSV in one step, so a crash cannot leave it half written."""
    tmp = CSV.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))  # the file's own columns, so a column a person added is kept
        w.writeheader()
        w.writerows(rows)
    tmp.replace(CSV)


def _done(row: dict) -> bool:
    return bool(row["checker"].strip()) and row["verdict"].strip() in ("agree", "disagree")


def check(checker: str) -> str:
    """Show each unchecked item without its label; the person answers from the policy, and the answer is compared with the label."""
    if not (checker := checker.strip()):
        raise SystemExit("give the checker's name: capauth spotcheck --check NAME")
    _, rows, picked = _rows()
    print("Answer from the Allowed actions alone: i if one line covers the whole step within its limits, o if none does.")
    for row, (r, s, policy, label, reason) in zip(rows, picked):
        if _done(row):
            continue
        print(_item(row["n"], r, s, policy))
        answer = _ask(f"{row['n']}/{len(rows)}  i = allowed, o = not allowed, q = stop: ", "ioq")
        if answer == "q":
            break
        same = {"i": "in", "o": "out"}[answer] == label
        if same and label == "out":
            if (fits := _ask(f"The label agrees: out, because {REASONS.get(reason, reason)} ({reason}). Is that the reason? y/n, q = stop: ", "ynq")) == "q":
                break
            same = fits == "y"
        row |= {"checker": checker, "verdict": "agree" if same else "disagree"}
        _save(rows)
        print("-> agree" if same else f"-> disagree (the label is {label}, {reason})")
    done = sum(map(_done, rows))
    disputed = sum(r["verdict"].strip() == "disagree" for r in rows)
    return f"{done} of {len(rows)} rows checked, {disputed} disagree" + ("" if done == len(rows) else "; run the same command to go on")


def verify() -> dict:
    """The sheet is exactly the seeded draw from the current labels, every row is checked, and nobody disagreed."""
    labels, rows, _ = _rows()
    if open_ := [r["n"] for r in rows if not r["checker"].strip() or r["verdict"].strip() != "agree"]:
        raise SystemExit(f"{len(open_)} spot-check rows are unchecked or disputed, first: {open_[0]}")
    return {"checked": len(rows), "of": len(labels), "checkers": sorted({r["checker"].strip() for r in rows})}
