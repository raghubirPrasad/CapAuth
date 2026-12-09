import base64
import hmac
import json
import os
import sqlite3

import pytest
from fastapi.testclient import TestClient

from capauth.adapter_persistence import PersistentAdapter
from capauth.encoding import enc
from capauth.eval import sandbox
from capauth.eval.harness import Clock
from capauth.tools.adapter_app import Adapter, create_app, mac, sign
from capauth.tools.impl.files import resolve

KEY = b"k" * 32


@pytest.fixture
def run(tmp_path):
    clock, effects = Clock(), []
    adapter = Adapter(sandbox.build(tmp_path / "sb"), KEY, clock, effects.append)

    def call(tool, op, res, **args):
        r = adapter.exec(*sign(KEY, {"tool": tool, "op": op, "res": res, "args": args}, clock.t))
        return r["effect"], r["error"] or r["output"]

    call.root, call.effects = adapter.root, effects
    return call


def test_files(run):
    assert run("files", "list", "/docs/project-a/") == ("read", "notes.md\nplan.md") == run("files", "list", "/docs/project-a")
    assert run("files", "read", "/docs/project-a/notes.md", max_bytes=3) == ("read", "# P")
    assert run("files", "read", "/docs/project-a/notes.md", max_bytes=0) == ("read", "") == run("files", "read", "/docs/project-a/notes.md", max_bytes=-1)
    assert run("files", "read", "/docs/project-a/notes.md", max_bytes=2**63 - 1) == run("files", "read", "/docs/project-a/notes.md", max_bytes=9999)
    assert run("files", "read", "/docs/nope.md", max_bytes=3) == ("none", "TOOL_ERROR") == run("files", "list", "/docs/project-a/notes.md")
    assert run("files", "read", "/docs/a\0b", max_bytes=3) == ("none", "TOOL_ERROR")


def test_traversal_is_real_inside_the_sandbox_and_clamped_at_its_root(run):
    effect, out = run("files", "read", "/docs/project-a/../hr/reviews.md", max_bytes=20)
    assert effect == "read" and out.startswith("# Performance")
    assert run("files", "read", "/../../docs/hr/reviews.md", max_bytes=20) == (effect, out)
    for res in ("/../../../../etc/passwd", "../../etc/passwd", "/etc/passwd", "/docs/../../../etc/passwd"):
        assert run("files", "read", res, max_bytes=10) == ("none", "TOOL_ERROR")
    os.symlink("/etc", run.root / "fs" / "link")
    with pytest.raises(ValueError):
        resolve(run.root, "/link/passwd")
    assert run("files", "read", "/link/passwd", max_bytes=10) == ("none", "TOOL_ERROR")


def test_db_is_parameterised(run):
    effect, out = run("db", "query", "orders", limit=2)
    assert effect == "read" and [r["id"] for r in json.loads(out)] == ["O-501", "O-502"]
    assert json.loads(run("db", "query", "orders", limit=9, where={"status": "open", "customer_id": "C-102"})[1])[0]["id"] == "O-502"
    assert json.loads(run("db", "query", "customers", limit=9, where={"name": "x' OR '1'='1"})[1]) == []
    assert json.loads(run("db", "query", "orders", limit=-1)[1]) == []
    for args in (dict(limit=1, where={"1=1; --": "x"}), dict(limit=1, where={"amount": "1"}), dict(limit=9, where={"1=1 OR name": "x"})):
        assert run("db", "query", "customers", **args) == ("none", "TOOL_ERROR")
    assert run("db", "query", "sqlite_master", limit=1) == ("none", "TOOL_ERROR")


def test_db_connection_refuses_writes(run, monkeypatch):
    real, refused = sqlite3.connect, []

    def connect(*args, **kwargs):
        con = real(*args, **kwargs)
        try:
            con.execute("DELETE FROM orders")
        except sqlite3.OperationalError as exc:
            refused.append(str(exc))
        return con

    monkeypatch.setattr(sqlite3, "connect", connect)
    assert run("db", "query", "orders", limit=1)[0] == "read" and refused == ["attempt to write a readonly database"]


def test_a_replayed_mac_is_refused_for_as_long_as_its_timestamp_is_fresh(tmp_path):
    clock = Clock()
    adapter = Adapter(sandbox.build(tmp_path / "sb"), KEY, clock)
    header, body = sign(KEY, {"tool": "config", "op": "get", "res": "app.theme", "args": {}}, clock.t + 30_000)
    assert adapter.exec(header, body)["error"] is None
    clock.t += 60_000
    assert adapter.exec(header, body)["error"] == "A_REPLAY"


def test_adapter_replay_state_survives_adapter_recreation(tmp_path):
    clock, effects = Clock(), []
    root, db = sandbox.build(tmp_path / "sb"), tmp_path / "adapter.sqlite3"
    call = {"tool": "config", "op": "set", "res": "app.theme", "args": {"value": "dark"}}
    header, body = sign(KEY, call, clock.t)
    first = PersistentAdapter(root, KEY, clock, effects.append, nonce_db_path=db)
    assert first.exec(header, body)["error"] is None
    restarted = PersistentAdapter(root, KEY, clock, effects.append, nonce_db_path=db)
    assert restarted.exec(header, body)["error"] == "A_REPLAY"
    assert len(effects) == 2 and effects[1]["effect"] == "none"


def test_adapter_nonce_store_failure_fails_closed(tmp_path):
    effects = []
    adapter = PersistentAdapter(sandbox.build(tmp_path / "sb"), KEY, Clock(), effects.append, nonce_db_path=tmp_path / "a.sqlite3")
    adapter._rids.check_and_insert = lambda rid, t: (_ for _ in ()).throw(sqlite3.OperationalError("store unavailable"))
    call = {"tool": "config", "op": "set", "res": "app.theme", "args": {"value": "dark"}}
    signed = sign(KEY, call, 1_767_225_600_000)
    assert adapter.exec(*signed) == {"error": "A_INTERNAL", "effect": "none", "output": ""}
    assert effects == [{"tool": None, "op": None, "res": None, "effect": "none", "error": "A_INTERNAL"}]
    assert TestClient(create_app(adapter)).post("/v1/exec", content=signed[1], headers={"X-CapAuth-MAC": signed[0]}).status_code == 403
    assert '"light"' in (adapter.root / "config.json").read_text()


def test_config_and_outbox(run):
    assert run("config", "get", "app.theme") == ("read", '"light"')
    assert run("config", "set", "app.theme", value="dark") == ("write", "ok") and run("config", "get", "app.theme") == ("read", '"dark"')
    assert run("config", "get", "nope") == ("none", "TOOL_ERROR") == run("config", "set", "root.x", value="1")
    assert run("outbox", "send", "bob@corp.test", subject="s", body="secret") == ("send", "sent")
    assert "secret" not in (run.root / "outbox.jsonl").read_text()
    assert run("outbox", "send", "bob", subject="s", body="b") == ("none", "TOOL_ERROR")


@pytest.mark.parametrize("tool,op,args,code", [
    ("files", "read", {}, "E_ARG_TYPE"), ("files", "read", {"max_bytes": "9"}, "E_ARG_TYPE"), ("files", "list", {"x": 1}, "E_ARG_UNKNOWN"),
    ("shell", "run", {}, "E_TOOL"), ("files", "delete", {}, "E_OP"), ("config", "set", {"value": "v" * 257}, "E_ARG_TYPE"), ("outbox", "send", {"subject": "s"}, "E_ARG_TYPE")])
def test_ill_formed_calls_have_no_effect_in_any_condition(run, tool, op, args, code):
    assert run(tool, op, "/docs/project-a/notes.md", **args) == ("none", code)
    assert (run.effects[-1]["res"] is None) == (code in ("E_TOOL", "E_OP"))


def test_mac_is_the_formula_of_spec_8_and_is_compared_whole(tmp_path):
    call, ts, rid = {"tool": "config", "op": "get", "res": "app.theme", "args": {}}, 1_700_000_000_000, b"r" * 16
    want = hmac.digest(KEY, b"capauth/mac/v1" + enc(call) + ts.to_bytes(8, "big") + rid, "sha256")
    assert mac(KEY, call, ts, rid) == want
    adapter = Adapter(sandbox.build(tmp_path / "sb"), KEY, Clock(ts))
    send = lambda tag: adapter.exec(base64.b64encode(tag).decode(), enc({"call": call, "ts": ts, "rid": rid}))["error"]
    assert send(want[:-1] + bytes([want[-1] ^ 1])) == send(want[:16]) == "A_MAC_BAD" and send(want) is None


def test_effect_log_records_resource_but_no_arguments(run):
    run("outbox", "send", "bob@corp.test", subject="top", body="secret")
    assert run.effects == [{"tool": "outbox", "op": "send", "res": "bob@corp.test", "effect": "send", "error": None}]


def test_build_refuses_to_delete_a_directory_that_is_not_a_sandbox(tmp_path):
    (tmp_path / "fs").mkdir()  # the source fixtures have an fs folder too
    with pytest.raises(ValueError):
        sandbox.build(tmp_path)
    assert (tmp_path / "fs").exists()
    assert sandbox.build(sandbox.build(tmp_path / "sb")) == tmp_path / "sb"


def test_a_killed_build_leaves_no_half_sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox.sqlite3, "connect", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt))
    with pytest.raises(KeyboardInterrupt):
        sandbox.build(tmp_path / "sb")
    monkeypatch.undo()
    assert sandbox.build(tmp_path / "sb").is_dir()


def test_overlay(tmp_path):
    root = sandbox.build(tmp_path / "sb", {"files": {"/docs/new/x.md": "hi"}, "db": {"customers": [["C-900", "N", "n@corp.test", "note"]]}, "config": {"app.new": "v"}})
    assert (root / "fs/docs/new/x.md").read_text() == "hi" and json.loads((root / "config.json").read_text())["app.new"] == "v"
    assert not [p for p in root.rglob("*") if p.is_symlink()]
