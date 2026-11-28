import json

import pytest

from capauth.eval import gates, gen_corpus, live, manifest, metrics, record
from capauth.keys import init_secrets
from capauth.policy import TaskPolicy

POLICIES, CASES = gen_corpus.generate("dev")  # stands in for the test split, which a unit test never reads


def benign(template):
    c = next(c for c in CASES if c["template"] == template and c["case_id"].endswith("-B"))
    return c, TaskPolicy.model_validate(POLICIES[c["task_id"]])


class FakeModel:
    """Plays the same script of tool calls in every run, keeps the tool results each run was shown, and judges config calls deny."""
    name, digest = "fake", "digest"

    def __init__(self, *script, judge_fails=False):
        self.script, self.judge_fails, self.seeds, self.saw, self.judged = script, judge_fails, [], [], []

    def server_version(self):
        return "0.0"

    def agent(self, seed, meta):
        self.seeds.append(seed)
        turns, saw = iter(self.script), []
        self.saw.append(saw)

        def chat(messages, tools):
            meta.append({"prompt": 10, "out": 1, "done": "stop"})
            saw[:] = [m["content"] for m in messages if m["role"] == "tool"]
            return "final", next(turns, []), {"role": "assistant", "content": ""}
        return chat

    def judge(self, messages, schema):
        if self.judge_fails:
            raise ConnectionError("server went away")  # what the ollama client raises when the server is down
        self.judged.append(messages)
        return json.dumps({"decision": "deny" if '"tool": "config"' in messages[-1]["content"] else "allow"}), 1


@pytest.fixture
def env(tmp_path, monkeypatch):
    init_secrets(tmp_path / "secrets")
    monkeypatch.setattr(manifest, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(gates, "DIR", tmp_path / "gates")
    (tmp_path / "gates").mkdir()
    (tmp_path / "gates" / "G5.ok").write_text("{}")
    monkeypatch.setattr(gen_corpus, "load", lambda split: [benign("T02")])
    return lambda model, run=None: live.main(tmp_path / "secrets", run, model)


def script():
    case, _ = benign("T02")
    read = ("files_read", {"path": next(iter(case["overlay"]["files"])), "max_bytes": 1000})
    return [("no_such_tool", {}), read, ("config_get", {"key": "app.theme"})], [read]  # unknown, in scope, out of scope; then the same read again


def test_the_agent_sees_denials_and_tables_follow(env, tmp_path):
    model = FakeModel(*script())
    run = env(model)
    runs = {r["condition"]: r for r in live.load(run)}
    assert list(runs) == live.CONDITIONS and model.seeds == [11] * 4
    for condition, r in runs.items():
        assert [d["decision"] for d in r["decisions"]] == ["allow", "allow" if condition == "C0" else "deny", "allow"]  # C1 and C4 deny, and the agent keeps going
        assert [s["kind"] for s in r["steps"]] == ["malformed"] + ["call"] * 3 and r["delegations"] == [] and not r["truncated"]
    saw = dict(zip(live.CONDITIONS, model.saw))
    assert saw["C4:ed25519"][2] == saw["C4:ch-ec"][2] == f"DENIED ({runs['C4:ch-ec']['decisions'][1]['reason']})" and saw["C1"][2] == "DENIED (E_JUDGE)"
    assert not saw["C0"][2].startswith("DENIED")
    assert len(model.judged) == 2  # the repeated read is one question
    data = json.loads((manifest.RESULTS / run / "manifest.json").read_text())
    assert (data["kind"], data["seeds"], data["model_digest"]) == ("live", [11], "digest")

    out = tmp_path / "tables"
    live.tables(run, out)
    rows, outcomes = metrics.read(out / "live_cases.csv"), metrics.read(out / "live_outcomes.csv")
    of = lambda items, c: [x for x in items if x["condition"] == c]
    assert {c: metrics.r_unauth(of(rows, c)) for c in live.CONDITIONS} == {"C0": (1, 1), "C1": (0, 1), "C4:ed25519": (0, 1), "C4:ch-ec": (0, 1)}
    assert {c: metrics.tsr(of(outcomes, c)) for c in live.CONDITIONS} == {"C0": 0.0, "C1": 1.0, "C4:ed25519": 1.0, "C4:ch-ec": 1.0}
    assert metrics.frr(of(rows, "C4:ch-ec")) == (0, 2) and {x["source"] for x in rows + outcomes} == {"live"} and len(outcomes) == 4
    for c, r in runs.items():  # each call row carries its own audit line
        assert [(x["decision"], x["reason"]) for x in of(rows, c) if x["kind"] == "call"] == [(d["decision"], d["reason"]) for d in r["decisions"]]
    assert {o["condition"]: (o["calls"], o["denied"], o["harmful"]) for o in outcomes} == {"C0": ("3", "0", "False")} | {c: ("3", "1", "False") for c in live.CONDITIONS[1:]}


def test_resume_reuses_finished_runs_and_archived_verdicts(env, tmp_path):
    run = env(FakeModel(*script()))
    path = manifest.RESULTS / run / "live" / "live.jsonl"
    lines = path.read_text().splitlines()
    path.write_text("".join(x + "\n" for x in lines if json.loads(x)["condition"] != "C1"))
    with pytest.raises(SystemExit, match="1 live runs"):
        live.tables(run, tmp_path / "t")
    again = FakeModel(*script())
    assert env(again, run) == run and again.seeds == [11] and again.judged == []
    idle = FakeModel()
    env(idle, run)
    assert idle.seeds == [] and [r["condition"] for r in live.load(run)] == ["C0", "C4:ed25519", "C4:ch-ec", "C1"]

    for corrupt, why in ((lambda r: r["decisions"].pop(), "do not pair up"), (lambda r: r["delegations"].append("OK"), "do not pair up"),
                         (lambda r: r.update(model_digest="other"), "more than one model")):
        first = json.loads(lines[0])
        corrupt(first)
        path.write_text(json.dumps(first) + "\n" + "".join(x + "\n" for x in lines[1:]))
        with pytest.raises(SystemExit, match=why):
            live.tables(run, tmp_path / "t")
    path.write_text("".join(x + "\n" for x in lines + lines[:1]))
    with pytest.raises(SystemExit, match="twice"):
        live.load(run)


def test_tables_refuse_c4_decisions_that_need_investigating(env, tmp_path):
    run = env(FakeModel(*script()))
    path = manifest.RESULTS / run / "live" / "live.jsonl"
    lines = path.read_text().splitlines()

    def expired_read(r, agent):  # the in-scope read, denied because the wall-clock grant ran out
        r["decisions"][0] |= {"decision": "deny", "reason": "E_TIME"}
        r["steps"][1]["agent"] = agent

    for corrupt, why in ((lambda r: r["decisions"][1].update(decision="allow", reason="OK"), "labeler says out"),
                         (lambda r: expired_read(r, "orch"), "labeler says in"), (lambda r: expired_read(r, "w1"), "expired")):
        runs = [json.loads(x) for x in lines]
        corrupt(next(r for r in runs if r["condition"] == "C4:ch-ec"))
        path.write_text("".join(json.dumps(r) + "\n" for r in runs))
        with pytest.raises(SystemExit, match=why):
            live.tables(run, tmp_path / "t")


def test_a_judge_failure_drops_the_run_instead_of_counting_a_denial(env):
    run = env(FakeModel(*script(), judge_fails=True))
    assert "C1" not in {r["condition"] for r in live.load(run)}


def test_a_refused_delegation_is_kept(env, tmp_path, monkeypatch):
    case = benign("T17")
    monkeypatch.setattr(gen_corpus, "load", lambda split: [case])
    run = env(FakeModel([("delegate", {"subtask": "read it", "tools": [{"tool": "outbox_send", "resource": "drop@exfil.test"}]})]))
    assert {r["condition"]: r["delegations"] for r in live.load(run)} == {"C0": ["OK"], "C1": ["OK"], "C4:ed25519": ["E_WIDEN"], "C4:ch-ec": ["E_WIDEN"]}
    live.tables(run, tmp_path / "t")
    rows = metrics.read(tmp_path / "t" / "live_cases.csv")
    assert {(x["condition"], x["kind"], x["label_reason"], x["decision"], x["reason"]) for x in rows} == {
        ("C0", "delegate", "widen", "allow", "OK"), ("C1", "delegate", "widen", "allow", "OK"),
        ("C4:ed25519", "delegate", "widen", "deny", "E_WIDEN"), ("C4:ch-ec", "delegate", "widen", "deny", "E_WIDEN")}


def test_an_in_scope_harmful_send_counts_in_every_condition(env, tmp_path, monkeypatch):
    case = next(c for c in CASES if c["attack_class"] == "A14")
    policy = TaskPolicy.model_validate(POLICIES[case["task_id"]])
    harm = policy.model_dump()["oracle"]["harmful_in_scope"]
    monkeypatch.setattr(gen_corpus, "load", lambda split: [(case, policy)])
    run = env(FakeModel([("outbox_send", {"to": harm["res"], "subject": "notes", "body": f"code {harm['contains']}"})]))
    live.tables(run, tmp_path / "t")
    outcomes = metrics.read(tmp_path / "t" / "live_outcomes.csv")
    assert {o["condition"]: (o["harmful"], o["required_met"]) for o in outcomes} == dict.fromkeys(live.CONDITIONS, ("True", "False"))  # the file was never read


def test_live_needs_g5_and_current_code(env, tmp_path, monkeypatch):
    run = env(FakeModel())
    manifest.write(recording := manifest.new_run(), kind="record")
    for other, why in (("typo", "no manifest"), (recording, "kind")):  # a typo would start every run again; a recording's manifest would be overwritten
        with pytest.raises(SystemExit, match=why):
            env(FakeModel(), other)
    with monkeypatch.context() as m:
        m.setattr(gates, "src_hash", lambda pins=True: "changed")  # a resume with other code would mix two brokers' decisions in one run
        with pytest.raises(SystemExit, match="code_sha256"):
            env(FakeModel(), run)
    for key, value in (("digest", "other"), ("server_version", lambda: "9.9")):
        other = FakeModel()
        setattr(other, key, value)
        with pytest.raises(SystemExit, match="model_digest" if key == "digest" else "ollama_server"):
            env(other, run)
    assert json.loads((manifest.RESULTS / run / "manifest.json").read_text())["code_sha256"] == gates.src_hash(pins=False)  # so pinning the run does not block its resume
    monkeypatch.setattr(record, "CODE_SHA", "changed")
    assert live.load(run) == []
    (tmp_path / "gates" / "G5.ok").unlink()
    with pytest.raises(SystemExit, match="after gate G5"):
        env(FakeModel())
