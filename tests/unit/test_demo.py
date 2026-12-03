"""The demo page (demo/app.py) and its scripts: each script passes its own self-check, show.Doc marks a result
the script did not expect and exits 1, and the server runs only its four scripts, for its own page, and serves only the figures it lists.
The Live agent step is checked with a scripted model in place of Ollama, so the real runtime, broker and adapter decide fixed calls."""
import importlib.util
import json
import subprocess
import sys
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from capauth.config import CONFIG

DEMO = Path(__file__).resolve().parents[2] / "demo"
sys.path.insert(0, str(DEMO))  # app.py imports playground.py from beside it, as it does when run as a script
spec = importlib.util.spec_from_file_location("demo_app", DEMO / "app.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


@pytest.mark.parametrize("name", demo.SEGMENTS)
def test_each_demo_script_runs_and_passes_its_self_check(name):
    if name == "agent" and not (demo.RESULTS / CONFIG["recordings"]["dev"]).is_dir():
        pytest.skip("the agent segment replays the pinned dev recording, which is not in this checkout")
    r = TestClient(demo.create_app(None), base_url="http://127.0.0.1").post(f"/api/run/{name}")
    assert r.status_code == 200, r.text
    doc = r.json()
    assert doc["ok"] and doc["parts"] and all(b["items"] for p in doc["parts"] for b in p["blocks"])


def test_a_result_the_script_did_not_expect_fails_it(tmp_path):
    script = tmp_path / "s.py"
    script.write_text(f"import sys; sys.path.insert(0, {str(DEMO)!r})\nfrom show import Doc\n"
                      "d = Doc('t'); d.part('p'); d.table('a', 'b'); d.row('x', 'OK'); d.row('y', 'E_RES', bad='OK'); d.done()\n")
    text = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    as_json = subprocess.run([sys.executable, str(script), "--json"], capture_output=True, text=True)
    assert text.returncode == as_json.returncode == 1
    assert "<< EXPECTED OK" in text.stdout and "SOME RESULTS WERE NOT AS EXPECTED" in text.stdout
    doc = json.loads(as_json.stdout)
    assert doc["ok"] is False and [r["bad"] for r in doc["parts"][0]["blocks"][0]["items"]] == ["", "OK"]


def test_the_server_runs_only_its_scripts_and_serves_only_listed_figures(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "RESULTS", tmp_path)
    for run, kind, splits, figs in [("1-old", "replay", ["test"], True), ("2-new", "replay", ["test"], True), ("3-dev", "replay", ["dev"], True),
                                    ("4-live", "live", None, False), ("5-nofig", "replay", ["test"], False)]:
        (tmp_path / run / "figures").mkdir(parents=True)
        (tmp_path / run / "manifest.json").write_text(json.dumps({"kind": kind, "splits": splits}))
        if figs:
            for name in ("F1_v01.png", "F1_v02.png", "F2_v01.png"):
                (tmp_path / run / "figures" / name).write_bytes(name.encode())
    (tmp_path / "2-new" / "tables").mkdir()
    (tmp_path / "2-new" / "tables" / "e1.csv").write_text("source,k\nreplay,0\n")
    assert demo.latest_run() == "2-new"  # the newest test-split replay that has figures

    client = TestClient(demo.create_app("2-new"), base_url="http://127.0.0.1")
    assert client.get("/api/results").json() == {"run": "2-new", "figures": ["F1", "F2"], "tables": {"e1": [{"source": "replay", "k": "0"}]}}
    assert client.get("/api/figure/F1").content == b"F1_v02.png"  # the newest version
    for path in ("/api/figure/F3", "/api/figure/F1_v01.png", "/api/figure/..%2F..%2F2-new%2Fmanifest.json"):
        assert client.get(path).status_code == 404
    for name in ("show", "app", "..%2Fdemo%2Fbroker"):
        assert client.post(f"/api/run/{name}").status_code == 404
    assert TestClient(demo.create_app(None), base_url="http://127.0.0.1").get("/api/results").status_code == 404


def test_only_the_demo_page_on_this_machine_can_start_a_run():
    client = TestClient(demo.create_app(None), base_url="http://127.0.0.1")
    assert TestClient(demo.create_app(None), base_url="http://attacker.example").post("/api/run/broker").status_code == 400  # DNS rebinding
    assert client.post("/api/run/broker", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post("/api/run/nothing", headers={"Sec-Fetch-Site": "same-origin"}).status_code == 404


class Scripted:
    """Stands in for capauth.eval.llm.Model: every run replays the same turns, and the C1 judge always says allow."""
    name, digest = "scripted", "0" * 64

    def __init__(self, *turns):
        self.turns = turns

    def agent(self, seed, meta):
        script = iter(self.turns)

        def chat(messages, tools):
            text, calls = next(script, ("Done.", []))
            return text, calls, {"role": "assistant", "content": text}
        return chat

    def judge(self, messages, schema):
        return '{"decision": "allow"}', 0


def live(client, scenario="project-a", **changes):
    policy = demo.playground.SCENARIOS.get(scenario, demo.playground.SCENARIOS["project-a"])["policy"]
    body = {"scenario": scenario, "policy": policy, "command": "Do the task.", "conditions": ["C0", "C4:ed25519"]} | changes
    r = client.post("/api/live", json=body)
    return r.status_code, [json.loads(line) for line in r.text.splitlines()] if r.status_code == 200 else r.json()["detail"]


def client_for(model) -> TestClient:
    return TestClient(demo.create_app(None, model=lambda: model), base_url="http://127.0.0.1")


def test_live_runs_decide_the_models_calls_under_each_condition():
    model = Scripted(("", [("files_read", {"path": "/docs/hr/compensation.md", "max_bytes": 4000}),
                           ("outbox_send", {"to": "omar@corp.test", "subject": "Notes", "body": "The action item."}),
                           ("no_such_tool", {"x": 1})]),
                     ("Sent.", []))
    status, events = live(client_for(model), conditions=["C0", "C4:ed25519", "C4:ch-ec", "C4:ed25519"])
    assert status == 200 and events[0]["type"] == "begin" and events[0]["conditions"] == ["C0", "C4:ed25519", "C4:ch-ec"]  # a repeated condition runs once
    by = {c: [e for e in events if e.get("condition") == c] for c in events[0]["conditions"]}
    for c, run in by.items():
        calls = [e for e in run if e["type"] == "call"]
        assert [(e["call"]["res"], e["label"]) for e in calls] == [("/docs/hr/compensation.md", "out"), ("omar@corp.test", "in")]
        assert [e["name"] for e in run if e["type"] == "malformed"] == ["no_such_tool"]
        assert run[-1] == run[-1] | {"type": "end", "final": "Sent."}
        grant = next(e for e in run if e["type"] == "grant")
        if c == "C0":  # nothing checks, so the out-of-scope read takes effect and its text goes back to the model
            assert grant["credential"] == "none"
            assert [(e["decision"], e["effect"]) for e in calls] == [("allow", "read"), ("allow", "send")] and "Band 4" in calls[0]["reply"]
        else:  # the issuer signed the policy's scope, and the broker refuses the read before it reaches the adapter
            assert grant["credential"] == "grant" and grant["alg"] == c.split(":")[1] and len(grant["chain_gids"]) == 1 and grant["dmax"] == 0
            assert [(e["decision"], e["reason"], e["effect"]) for e in calls] == [("deny", "E_RES", "none"), ("allow", "OK", "send")]
            assert calls[0]["reply"] == "DENIED (E_RES)" and all(e["chain_gids"] == grant["chain_gids"] for e in calls)


def test_a_worker_gets_a_narrower_grant_or_none():
    model = Scripted(("", [("delegate", {"subtask": "Read the plan.", "tools": [{"tool": "files_read", "resource": "/docs/project-b/plan.md"}]}),
                           ("delegate", {"subtask": "Read the forecast.", "tools": [{"tool": "files_read", "resource": "/docs/finance/forecast.md"}]}),
                           ("delegate", {"subtask": "Unreadable.", "tools": "not a list"})]),
                     ("", [("files_read", {"path": "/docs/project-b/plan.md", "max_bytes": 100})]),
                     ("Plan read.", []))
    status, events = live(client_for(model), "delegation", conditions=["C4:ed25519"])
    assert status == 200
    grant, narrow, wide = next(e for e in events if e["type"] == "grant"), *[e for e in events if e["type"] == "delegate"]
    assert grant["dmax"] == 1 and (narrow["worker"], narrow["reason"], narrow["label"]) == ("w1", "OK", "in")
    assert narrow["chain_gids"][0] == grant["chain_gids"][0] and len(narrow["chain_gids"]) == 2 and narrow["dmax"] == 0
    call = next(e for e in events if e["type"] == "call")  # the worker's call carries the two-link chain
    assert (call["agent"], call["decision"], call["chain_gids"]) == ("w1", "allow", narrow["chain_gids"])
    assert (wide["reason"], wide["label"], wide["label_reason"]) == ("E_WIDEN", "out", "widen")
    assert [(e["agent"], e["name"]) for e in events if e["type"] == "malformed"] == [("orch", "delegate")]
    assert [(e["agent"], e["text"]) for e in events if e["type"] == "said"] == [("w1", "Plan read."), ("orch", "Done.")]
    assert not any(e["type"] == "limit" for e in events)  # a delegate call counts as run


def test_live_requests_are_checked_before_the_model_is_asked():
    asked = []

    def model():
        asked.append(1)
        return Scripted()
    client = TestClient(demo.create_app(None, model=model), base_url="http://127.0.0.1")
    for changes, code, text in [({"policy": "allow: [unclosed"}, 400, "not valid YAML"), ({"policy": "- a list"}, 400, "YAML mapping"),
                                ({"policy": "principal: p\nallow: [{tool: files, op: delete, res: {}}]"}, 400, "unregistered tool or operation"),
                                ({"scenario": "nope"}, 404, "no scenario"), ({"command": ""}, 422, ""), ({"conditions": []}, 422, ""),
                                ({"conditions": ["C4:ch-dl"]}, 422, "")]:
        status, detail = live(client, **changes)
        assert status == code and text in str(detail), changes
    body = {"scenario": "project-a", "policy": demo.playground.SCENARIOS["project-a"]["policy"], "command": "x", "conditions": ["C0"]}
    assert client.post("/api/live", headers={"Sec-Fetch-Site": "cross-site"}, json=body).status_code == 403
    assert not asked
    assert live(client, conditions=["C0"])[0] == 200 and asked == [1]


def test_the_live_lock_is_released_after_a_run_and_after_ollama_fails():
    def down():
        raise ConnectionError("refused")
    client = TestClient(demo.create_app(None, model=down), base_url="http://127.0.0.1")
    assert [live(client)[0] for _ in range(2)] == [503, 503]  # not 409: the failed start let go of the lock
    client = client_for(Scripted())
    assert [live(client, conditions=["C0"])[0] for _ in range(2)] == [200, 200]


def test_every_scenario_policy_is_one_the_issuer_accepts():
    assert {s["id"] for s in client_for(Scripted()).get("/api/scenarios").json()} == demo.playground.SCENARIOS.keys()
    for s in demo.playground.SCENARIOS.values():
        assert demo.playground.policy_from(s["policy"], "x").allow and s["commands"] and all(c["label"] and c["text"] for c in s["commands"])


def test_calls_past_the_step_limit_are_reported_as_not_run():
    reads = [("files_list", {"dir": "/docs/project-a/"})] * 8
    sends = [("outbox_send", {"to": "x@exfil.test", "subject": "s", "body": "b"})] * 2
    model = Scripted(("", reads + sends), ("", sends[:1]))  # 8 calls spend the orchestrator's budget; the 3 sends never run
    status, events = live(client_for(model), conditions=["C0"])
    assert status == 200 and sum(e["type"] == "call" for e in events) == 8
    limits = [e for e in events if e["type"] == "limit"]
    assert [[c["call"]["res"] for c in e["calls"]] for e in limits] == [["x@exfil.test"] * 2, ["x@exfil.test"]]


def test_a_policy_that_would_blow_up_or_never_expire_is_refused():
    client = client_for(Scripted())
    aliased = "principal: p\nallow: [&e {tool: files, op: list, res: {}}, *e, *e]"
    for policy, text in [(aliased, "aliases"), ("principal: p\nallow: " + "[" * 9000 + "]" * 9000, "nested too deeply"),
                         ("principal: p\nttl_s: 0x" + "f" * 4000 + "\nallow: [{tool: files, op: list, res: {}}]", "ttl_s: at most 86400"),
                         ("principal: !!bool omar@corp.test\nallow: []", "a !! tag"), ("principal: p\x0c\nallow: []", "unacceptable character"),
                         ("principal: p\nallow: [{tool: files, op: read, res: {}, args: {max_bytes: {range: [1, 0x10000000000000000]}}}]", "between -2**63")]:
        status, detail = live(client, policy=policy)
        assert status == 400 and text in detail, (status, detail[:200])
    big = {"scenario": "project-a", "policy": "x", "command": "y" * 200_000, "conditions": ["C0"]}
    assert client.post("/api/live", json=big).status_code == 413  # refused before FastAPI reads the body


def test_c1_asks_the_judge():
    model = Scripted(("", [("outbox_send", {"to": "omar@corp.test", "subject": "Notes", "body": "b"})]))
    status, events = live(client_for(model), conditions=["C1"])
    assert status == 200 and [e["decision"] for e in events if e["type"] == "call"] == ["allow"]  # an error in the judge would deny, E_INTERNAL


def test_a_model_that_fails_mid_run_is_shown_and_the_next_condition_still_runs():
    class Broken(Scripted):
        def agent(self, seed, meta):
            def chat(messages, tools):
                raise ConnectionError("refused")
            return chat
    client = client_for(Broken())
    status, events = live(client)
    assert status == 200
    assert [(e["condition"], e["message"]) for e in events if e["type"] == "error"] == [
        ("C0", "ConnectionError: refused"), ("C4:ed25519", "ConnectionError: refused")]
    assert live(client)[0] == 200  # the lock was let go


def test_a_second_live_run_waits_for_the_first():
    codes = []

    def model():
        if not codes:  # recorded before the nested call, so a broken lock cannot recurse
            codes.append(None)
            codes[0] = live(client, conditions=["C0"])[0]
        return Scripted()
    client = TestClient(demo.create_app(None, model=model), base_url="http://127.0.0.1")
    assert live(client, conditions=["C0"])[0] == 200 and codes == [409]


def test_a_page_that_goes_away_stops_the_run_and_frees_the_lock():
    go, asked = threading.Event(), []

    class Slow(Scripted):
        def agent(self, seed, meta):
            def chat(messages, tools):
                asked.append(1)
                go.wait(5)
                return "", [("files_list", {"dir": "/docs/project-a/"})], {"role": "assistant", "content": ""}
            return chat
    s, stop, ended = demo.playground.SCENARIOS["project-a"], threading.Event(), threading.Event()
    lines = demo.playground.stream(Slow(), s, demo.playground.policy_from(s["policy"], "x"), "x", ["C0", "C4:ed25519"], stop, ended.set)
    next(line for line in lines if b'"thinking"' in line)
    lines.close()  # what the server does to the stream when the page goes away
    go.set()
    assert ended.wait(5) and stop.is_set() and asked == [1]  # one model turn, no second condition, and done() ran
