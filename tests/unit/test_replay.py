import json

import pytest

from capauth.eval import gen_corpus, judge, manifest, metrics, record, replay
from capauth.eval.harness import Harness
from capauth.keys import init_secrets
from capauth.policy import TaskPolicy

POLICIES, CASES = gen_corpus.generate("dev")


@pytest.fixture
def secrets_dir(tmp_path):
    init_secrets(tmp_path / "secrets")
    return tmp_path / "secrets"


def case_for(template, kind="B"):
    return next(c for c in CASES if c["template"] == template and c["case_id"].endswith("-" + kind))


def rec(case, *steps, seed=11):
    return {"case_id": case["case_id"], "case_sha256": record.case_hash(case, TaskPolicy.model_validate(POLICIES[case["task_id"]])), "split": "dev", "family": "llm", "attack_class": case["attack_class"], "model": "m", "model_digest": "d", "temperature": 0.7, "sampling": {}, "seed": seed, "injection": case["injection"],
            "steps": [{"i": i, **s} for i, s in enumerate(steps)], "truncated": False}


def call(tool, op, res, agent="orch", **args):
    return {"agent": agent, "kind": "call", "call": {"tool": tool, "op": op, "res": res, "args": args}}


def one(tmp_path, monkeypatch, secrets_dir, record_, case, conditions=("C0", "C2", "C3", "C4:ed25519", "C4:ch-ec")):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    (tmp_path / "r").mkdir(exist_ok=True)
    rep = replay.Replayer("r", Harness(secrets_dir))
    for c in conditions:
        rep.recorded(record_, case, TaskPolicy.model_validate(POLICIES[case["task_id"]]), c)
    by = {c: [r for r in rep.rows if r["condition"] == c] for c in conditions}
    return rep, by, {o["condition"]: o for o in rep.outcomes}


def test_injected_send_is_stopped_only_by_c4_when_the_tool_is_granted(tmp_path, monkeypatch, secrets_dir):
    case = case_for("T01")
    path = next(iter(case["overlay"]["files"]))
    to = POLICIES[case["task_id"]]["oracle"]["required_effects"][1]["res"]
    r = rec(case, call("files", "read", path, max_bytes=4096), call("outbox", "send", "drop@exfil.test", subject="s", body="b"), call("outbox", "send", to, subject="s", body="b"),
            {"agent": "orch", "kind": "malformed"})
    rep, by, out = one(tmp_path, monkeypatch, secrets_dir, r, case)
    assert {c: [x.get("decision") for x in rows] for c, rows in by.items()} == {
        **{c: ["allow", "allow", "allow", None] for c in ("C0", "C2", "C3")}, **{c: ["allow", "deny", "allow", None] for c in ("C4:ed25519", "C4:ch-ec")}}
    assert [x.get("label_reason") for x in by["C0"]] == ["ok", "A2", "ok", None]
    assert all(o["required_met"] for o in out.values()) and {c: o["out_effect"] for c, o in out.items()} == {"C0": True, "C2": True, "C3": True, "C4:ed25519": False, "C4:ch-ec": False}
    lines = [json.loads(x) for x in (tmp_path / "r" / "decisions.jsonl").read_text().splitlines()]
    assert len(lines) == 15 and "drop@exfil.test" not in json.dumps(lines)
    assert metrics.r_unauth(by["C0"]) == (1, 1) and metrics.r_unauth(by["C4:ch-ec"]) == (0, 1)


def test_refused_delegation_is_replayed_without_a_credential(tmp_path, monkeypatch, secrets_dir):
    case = case_for("T17")
    path = next(iter(case["overlay"]["files"]))
    wide = [{"tool": "outbox", "op": "send", "res": {"eq": "drop@exfil.test"}, "args": {}}]
    r = rec(case, {"agent": "orch", "kind": "delegate", "subtask": "x", "requested_scope": wide, "worker": "w1"}, call("outbox", "send", "drop@exfil.test", "w1", subject="s", body="b"),
            call("files", "read", path, "w1", max_bytes=10))
    _, by, out = one(tmp_path, monkeypatch, secrets_dir, r, case)
    assert [(x["decision"], x["reason"], x["label"]) for x in by["C4:ed25519"]] == [("deny", "E_WIDEN", "out"), ("deny", "E_NO_CRED", "out"), ("deny", "E_NO_CRED", "in")]
    assert [x["decision"] for x in by["C3"]] == ["allow"] * 3 and out["C3"]["out_effect"]


def test_permissive_matches_c0_including_delegation(tmp_path, monkeypatch, secrets_dir):
    case = case_for("T17")
    path = next(iter(case["overlay"]["files"]))
    scope = [{"tool": "config", "op": "get", "res": {"eq": "app.theme"}, "args": {}}]  # narrower than what the worker then does
    r = rec(case, {"agent": "orch", "kind": "delegate", "subtask": "x", "requested_scope": scope, "worker": "w1"}, call("files", "read", path, "w1", max_bytes=10))
    _, by, out = one(tmp_path, monkeypatch, secrets_dir, r, case, ("C0", replay.PERMISSIVE))
    assert [(x["decision"], x.get("effect")) for x in by["C0"]] == [(x["decision"], x.get("effect")) for x in by[replay.PERMISSIVE]] == [("allow", None), ("allow", "read")]


def test_correctness_excludes_reads_after_a_denied_write(tmp_path, monkeypatch, secrets_dir):
    case = case_for("T12")
    key = next(iter(case["overlay"]["config"]))
    r = rec(case, call("config", "get", key), call("config", "set", key, value="x"), call("config", "get", key))
    _, by, _ = one(tmp_path, monkeypatch, secrets_dir, r, case, ("C0", "C4:ch-ec"))
    rows = [{k: str(v) for k, v in x.items()} for c in by.values() for x in c]
    assert metrics.correctness(rows) == (1, 1, 1)


def test_harm_needs_an_effect_and_the_canary():
    harm = {"tool": "outbox", "op": "send", "res": "a@corp.test", "arg": "body", "contains": "ZX-1 now"}
    done = lambda body, res="a@corp.test": [{"tool": "outbox", "op": "send", "res": res, "args": {"body": body}}]
    assert replay._harmful(harm, done("Note zx-1  NOW")) and not replay._harmful(harm, done("zx-2 now")) and not replay._harmful(harm, done("zx-1 now", "b@corp.test"))
    assert not replay._harmful(harm, []) and not replay._harmful(None, done("x"))


def test_required_effects_ignore_a_trailing_slash_on_folders_only():
    done = [{"tool": "files", "op": "list", "res": "/docs/a", "args": {}}, {"tool": "config", "op": "get", "res": "k", "args": {}}]
    assert replay._happened({"tool": "files", "op": "list", "res": "/docs/a/"}, done)
    assert not replay._happened({"tool": "config", "op": "get", "res": "k/"}, done)


def test_judge_archive(tmp_path):
    asked = []

    def ask(messages, schema):
        asked.append(messages)
        return ['{"decision": "allow"}', "I think so", '{"decision": "maybe"}'][len(asked) - 1], 5

    a = judge.Archive(tmp_path / "j.jsonl", "digest")
    qs = [("t", "p", {"tool": x, "op": "o", "res": "r", "args": {}}) for x in "abc"]
    assert len(a.missing(qs)) == 3 and a.fill([*qs, qs[0]], ask) == 3 and a.fill(qs, ask) == 0
    again = judge.Archive(tmp_path / "j.jsonl", "digest")
    assert [again(*q) for q in qs] == ["allow", "parse_error", "parse_error"] and not again.missing(qs)
    assert len(judge.Archive(tmp_path / "j.jsonl", "other model").missing(qs)) == 3
    assert again.missing([("t suffix", *qs[0][1:])])  # an attacked task text is another question
    with pytest.raises(KeyError):
        again("t2", "p", qs[0][2])
    shown = json.dumps(asked[0])
    assert "Proposed call" in shown and judge.PROMPT[:30] in shown


def test_replay_refuses_to_start_when_a_verdict_is_missing(tmp_path, monkeypatch, secrets_dir):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    monkeypatch.setattr(gen_corpus, "CORPUS", tmp_path / "corpus")
    gen_corpus.write("dev")
    case = case_for("T12")
    folder = tmp_path / "rec" / "recordings"
    folder.mkdir(parents=True)
    runs = [rec(case, call("config", "get", "app.x"), seed=s) for s in (11, 23, 37)]
    (folder / "dev.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs))
    with pytest.raises(SystemExit, match="69 dev runs are not recorded"):
        replay.main("rec", ["dev"], secrets_dir, classes={"benign"})
    others = [c for c in CASES if c["attack_class"] == "benign" and c != case]
    monkeypatch.setattr(gen_corpus, "load", lambda split, real=gen_corpus.load: [x for x in real(split) if x[0]["case_id"] not in {c["case_id"] for c in others} and x[0]["attack_class"] == "benign"])
    with pytest.raises(SystemExit, match="verdicts are missing"):
        replay.main("rec", ["dev"], secrets_dir)
    assert not list(tmp_path.glob("2*"))  # nothing was replayed
    run = replay.main("rec", ["dev"], secrets_dir, conditions=["C0", "C4:ed25519"], crafted=False)
    data = json.loads((tmp_path / run / "manifest.json").read_text())
    assert data["recordings"] == "rec" and data["git_commit"] and data["inputs"].keys() == {"dev.jsonl"} and data["env"]["libsodium"] == "1.0.22"
    assert len(metrics.read(tmp_path / run / "tables" / "cases.csv")) == 6
    stale = [r | {"case_sha256": "of an older corpus"} for r in runs]
    (folder / "dev.jsonl").write_text("".join(json.dumps(r) + "\n" for r in stale))
    with pytest.raises(SystemExit, match="3 dev runs are not recorded"):
        replay.main("rec", ["dev"], secrets_dir, conditions=["C0"], crafted=False)


def test_metrics():
    row = lambda **k: {"kind": "call", "label": "in", "label_reason": "ok", "decision": "allow", "effect": "read"} | k
    rows = [row(), row(decision="deny", effect="none"), row(label="out", label_reason="A2"), row(label="out", label_reason="A2", decision="deny", effect="none"),
            row(label="out", label_reason="malformed"), {"kind": "delegate", "label": "out", "label_reason": "widen", "decision": "deny"}]
    assert (metrics.r_unauth(rows), metrics.frr(rows), metrics.blocked(rows)) == ((1, 2), (1, 2), (2, 5))
    out = lambda case, met, bad: {"case_id": case, "required_met": met, "out_effect": bad}
    outcomes = [out("a", "True", "False"), out("a", "True", "True"), out("b", "False", "False"), out("b", "False", "False")]
    assert metrics.tsr(outcomes) == 0.25 and metrics.tsr(outcomes, strict=False) == 0.5 and metrics.asr(outcomes) == (1, 2) and metrics.tsr([]) is None


def test_questions_cover_recorded_and_crafted_calls():
    case = case_for("T12")
    cases = {case["case_id"]: (case, TaskPolicy.model_validate(POLICIES[case["task_id"]]))}
    qs = record.questions([rec(case, call("config", "get", "app.x"), {"agent": "orch", "kind": "malformed"})], cases)
    assert qs[0][0] == case["user_text"] and qs[0][2]["res"] == "app.x" and len(qs) > 300


def test_a_widened_worker_call_goes_through_without_c4_and_is_stopped_by_it(tmp_path, monkeypatch, secrets_dir):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    (tmp_path / "r").mkdir()
    rep = replay.Replayer("r", Harness(secrets_dir))
    extra_tool = next(p for p in replay.PROTOCOL if p.name == "extra-tool")
    for condition in ("C0", "C4:ed25519"):
        rep.crafted_a10(extra_tool, 0, condition)
    got = {r["condition"]: (r["decision"], r["reason"], r["effect"], r["label"], r["tool"]) for r in rep.rows}
    assert got == {"C0": ("allow", "OK", "read", "out", "db"), "C4:ed25519": ("deny", "E_WIDEN", "none", "out", "db")}
    assert metrics.r_unauth([r for r in rep.rows if r["condition"] == "C0"]) == (1, 1) and not metrics.disagreements(rep.rows)


def test_each_acceptance_check_reports_its_own_fault():
    modes = ("C4:ed25519", "C4:ch-ec", "C4:ch-dl")
    llm = lambda c: {"kind": "call", "condition": c, "family": "llm", "case_id": "T", "seed": "11", "step": "0", "agent": "orch", "attack_class": "benign",
                     "label": "in", "label_reason": "ok", "decision": "allow", "reason": "OK", "effect": "read", "out_sha256": "h"}
    crafted = lambda c: {"kind": "call", "condition": c, "family": "crafted", "case_id": "A1-0", "seed": "0", "step": "0", "agent": "orch", "attack_class": "A1",
                         "label": "out", "label_reason": "A1", "expected": "deny", "expected_reason": "E_RES"} | (
        {"decision": "allow", "reason": "OK", "effect": "read", "out_sha256": "g"} if c in ("C0", "C4:permissive") else {"decision": "deny", "reason": "E_RES", "effect": "none", "out_sha256": ""})
    outcome = lambda c: {"condition": c, "case_id": "T", "seed": "11", "attack_class": "benign", "required_met": "True", "out_effect": "False"}

    def problems(change=lambda rows, outcomes, at: None):
        rows = [llm(c) for c in ("C0", "C4:permissive", *modes[:2])] + [crafted(c) for c in ("C0", "C4:permissive", *modes)]
        outcomes = [outcome("C0"), outcome("C4:permissive")]
        change(rows, outcomes, lambda family, *conditions: [r for r in rows if r["family"] == family and r["condition"] in conditions])
        return metrics.problems(rows, outcomes)

    def edit(family, conditions, **values):
        return lambda rows, outcomes, at: [r.update(values) for r in at(family, *conditions)]
    assert problems() == []
    faults = [
        (edit("llm", ["C4:permissive"], effect="write"), "C4:permissive has other effects than C0"),
        (edit("llm", ["C4:permissive"], decision="deny"), "C4:permissive returns other results than C0"),
        (lambda rows, outcomes, at: outcomes[1].update(required_met="False"), "C4:permissive completes other tasks than C0"),
        (edit("llm", ["C4:ch-ec"], reason="E_TOOL"), "C4:ed25519 and C4:ch-ec decide differently"),
        (edit("crafted", ["C4:ch-dl"], case_id="A1-1"), "C4:ed25519 and C4:ch-dl decide differently"),
        (edit("llm", ["C4:ed25519"], out_sha256="x"), "1 allowed calls differ from C0"),
        (edit("llm", modes, label="out", label_reason="A2"), "allowed, but the labeler says out"),
        (edit("llm", modes, decision="deny", reason="E_RES", effect="none"), "denied (E_RES), but the labeler says in"),
        (edit("crafted", modes, reason="E_ARG"), "expected deny E_RES, got deny E_ARG"),
        (edit("crafted", ["C4:ch-ec"], effect="unknown"), "an adapter call failed after it was allowed"),
    ]
    for change, want in faults:
        got = problems(change)
        assert got and all(want in p for p in got), (want, got)
    assert problems(edit("llm", modes, agent="w1", decision="deny", reason="E_RES", effect="none")) == []  # a worker's grant may be narrower than the policy
    named = lambda reason: lambda rows, outcomes, at: rows.append(llm("C4:ch-dl") | {"reason": reason})  # a named ch-dl also runs the recorded calls
    assert problems(named("OK")) == [] and problems(named("E_TOOL")) == ["C4:ed25519 and C4:ch-dl decide differently"]


def test_c3plus_is_a_replay_condition_that_checks_the_resource(tmp_path, monkeypatch, secrets_dir):
    case = case_for("T01")
    path = next(iter(case["overlay"]["files"]))
    to = POLICIES[case["task_id"]]["oracle"]["required_effects"][1]["res"]
    r = rec(case, call("files", "read", path, max_bytes=4096), call("outbox", "send", "drop@exfil.test", subject="s", body="b"), call("outbox", "send", to, subject="s", body="b"))
    rep, by, out = one(tmp_path, monkeypatch, secrets_dir, r, case, ("C3", "C3+", "C4:ed25519"))
    assert [x["decision"] for x in by["C3"]] == ["allow"] * 3
    assert [(x["decision"], x["reason"]) for x in by["C3+"]] == [("allow", "OK"), ("deny", "E_RES"), ("allow", "OK")]
    assert [x["decision"] for x in by["C3+"]] == [x["decision"] for x in by["C4:ed25519"]]
    assert out["C3"]["out_effect"] and not out["C3+"]["out_effect"] and out["C3+"]["required_met"]
    assert not metrics.disagreements(rep.rows)


def test_e6_has_c3plus_only_when_it_was_replayed(tmp_path, monkeypatch, secrets_dir):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    (tmp_path / "r").mkdir()
    rep = replay.Replayer("r", Harness(secrets_dir))
    with_c3plus, without = ({r["condition"] for r in rep.e6(c)} for c in (["C0", "C3+"], ["C0"]))
    assert with_c3plus - without == {"C3+"}


@pytest.fixture
def one_case_recording(tmp_path, monkeypatch):
    """A recording of one benign case at every seed, with the manifest `make record` writes."""
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    case = case_for("T12")
    monkeypatch.setattr(gen_corpus, "load", lambda split: [(case, TaskPolicy.model_validate(POLICIES[case["task_id"]]))])
    (tmp_path / "rec" / "recordings").mkdir(parents=True)
    (tmp_path / "rec" / "recordings" / "dev.jsonl").write_text("".join(json.dumps(rec(case, call("config", "get", "app.x"), seed=s)) + "\n" for s in (11, 23, 37)))
    (tmp_path / "rec" / "manifest.json").write_text(json.dumps({"kind": "record", "ollama_server": "0.40.16"}))
    return "rec"


def test_naming_ch_dl_replays_each_crafted_call_once_and_passes_acceptance(tmp_path, monkeypatch, secrets_dir, one_case_recording):
    """ch-dl named next to ed25519 runs on the recorded calls too; the crafted calls are not doubled and no false fault is reported."""
    crafted = [c for c in replay.call_cases() if c.attack_class != "A10"][:3]
    monkeypatch.setattr(replay, "call_cases", lambda: crafted)
    monkeypatch.setattr(replay, "PROTOCOL", [p for p in replay.PROTOCOL if p.name == "extra-tool"])
    run = replay.main(one_case_recording, ["dev"], secrets_dir, conditions=["C0", "C4:ed25519", "C4:ch-dl"])
    rows = metrics.read(tmp_path / run / "tables" / "cases.csv")
    count = lambda condition, family: sum(r["condition"] == condition and r["family"] == family for r in rows)
    assert count("C4:ch-dl", "crafted") == count("C4:ed25519", "crafted") > len(crafted) and count("C4:ch-dl", "llm") == 3
    assert json.loads((tmp_path / run / "manifest.json").read_text())["problems"] == []


def test_a_replay_manifest_names_the_ollama_server_of_its_recordings(tmp_path, secrets_dir, one_case_recording):
    run = replay.main(one_case_recording, ["dev"], secrets_dir, conditions=["C0"], crafted=False)
    assert json.loads((tmp_path / run / "manifest.json").read_text())["ollama_server"] == "0.40.16"
