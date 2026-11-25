import ast
import json
import threading
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

from capauth.broker.app import Gateway, create_app, jsonl_writer
from capauth.broker.decide import decide
from capauth.broker.nonce_cache import NonceCache
from capauth.broker.revocation import RevocationStore, RevocationView, sign_snapshot
from capauth.config import CONFIG
from capauth.delegate import DelegationError
from capauth.encoding import enc
from capauth.enforcers.base import Credential
from capauth.enforcers.c4_capability import CapabilityBroker
from capauth.eval.gen_crafted import PROTOCOL, Env, call_cases, identifiers, policy
from capauth.eval.harness import Clock, Harness, trust_config
from capauth.keys import init_secrets

ROOT = Path(__file__).parents[2]


@pytest.fixture(scope="module")
def harness(tmp_path_factory):
    d = tmp_path_factory.mktemp("k") / "secrets"
    init_secrets(d)
    return Harness(d, judge=lambda task, policy, call: "allow" if call["tool"] == "files" else "parse_error" if call["tool"] == "db" else "deny")


def test_nonce_cache():
    c = NonceCache(100)
    assert c.check_and_insert(b"a", 0) and not c.check_and_insert(b"a", 100) and c.seen(b"a", 100)
    assert not c.seen(b"a", 101) and c.check_and_insert(b"a", 101)
    assert c.check_and_insert(b"b", 300) and len(c._expiry) == 1  # a was evicted


def test_nonce_cache_admits_one_of_many_racing_callers():
    c, wins = NonceCache(1000), []
    barrier = threading.Barrier(16)

    def race():
        barrier.wait()
        wins.append(c.check_and_insert(b"r", 1))

    threads = [threading.Thread(target=race) for _ in range(16)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sum(wins) == 1


def test_revocation_snapshots():
    sk = Ed25519PrivateKey.generate()
    s = RevocationStore(sk.public_key().public_bytes_raw(), 30_000)
    assert s.view is None
    assert s.apply(sign_snapshot(sk, 1, 1000, [b"g" * 16]), 1005) and s.view == RevocationView(frozenset([b"g" * 16]), 1000)
    forged = sign_snapshot(Ed25519PrivateKey.generate(), 2, 1000, [])
    for bad in (forged, sign_snapshot(sk, 1, 1010, []), sign_snapshot(sk, 2, 1010 - 40_000, []), sign_snapshot(sk, 2, 99_999, []), b"", b"\xa0", enc({"body": 1, "sig": b""}),
                enc({"body": b"", "sig": b""}), enc([1])):
        assert not s.apply(bad, 1010)
    assert s.view.gids == {b"g" * 16}
    assert s.apply(sign_snapshot(sk, 2, 2000, []), 1990) and s.view == RevocationView(frozenset(), 1990)  # never newer than now


def test_decide_module_does_no_io_and_reads_no_clock():
    imported = {n.name for node in ast.walk(ast.parse((ROOT / "capauth/broker/decide.py").read_text())) if isinstance(node, ast.Import) for n in node.names}
    imported |= {node.module for node in ast.walk(ast.parse((ROOT / "capauth/broker/decide.py").read_text())) if isinstance(node, ast.ImportFrom)}
    assert imported <= {"hashlib", "dataclasses", "chains", "constraints", "delegate", "encoding", "grant", "nonce_cache", "revocation"}


def test_labeler_is_independent():
    tree = ast.parse((ROOT / "capauth/eval/labeler.py").read_text())
    assert not [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]


def test_any_exception_is_a_deny(harness):
    env = Env(harness, "ed25519", 0)

    def broken(t):
        raise OSError("revocation backend down")

    env.view = broken
    d = env.send(env.prove(env.req()))
    assert (d.allow, d.reason, d.call) == (False, "E_INTERNAL", None)


def test_ttl_mode_ignores_the_view_but_other_modes_need_one(harness):
    for staleness, want in ((None, "OK"), (2_000, "E_REVOCATION_STALE")):
        env = Env(harness, "ed25519", 0)
        env.broker._trust = trust_config(harness.issuer, max_staleness_ms=staleness)
        env.view = lambda t: None
        assert env.send(env.prove(env.req())).reason == want


def test_a_request_is_never_replayable_while_its_timestamp_is_fresh(harness):
    env = Env(harness, "ed25519", 0)
    env.broker = CapabilityBroker(CONFIG["broker_id"], env.clock, env.issuer, trust_config(env.issuer), "ed25519", harness.fresh_view, nonce_window_ms=60_000)
    data = env.prove(env.req(ts=env.t0 + 30_000))
    got = []
    for dt in (0, 59_999, 60_000, 60_001):
        env.clock.t = env.t0 + dt
        got.append(env.send(data).reason)
    assert got == ["OK", "E_REPLAY", "E_REPLAY", "E_SKEW"]


def test_a_warm_root_cache_does_not_admit_tampered_roots(harness):
    env = Env(harness, "ed25519", 0)
    assert env.send(env.prove(env.req(env.root), env.orch)).allow
    for bad in ([env.root[0] | {"auth": b""}], env.edited(0, env.root, task="x")):
        for _ in range(2):  # twice: a failed verification must not be cached either
            assert env.send(env.prove(env.req(bad), env.orch)).reason == "E_SIG_ROOT"


def test_root_cache_does_not_outlive_key_change(harness):
    env = Env(harness, "ed25519", 0)
    assert env.send(env.prove(env.req())).allow and env.send(env.prove(env.req())).allow
    other = trust_config(harness.issuer, issuers={harness.issuer.kid: type(harness.issuer.trust()[harness.issuer.kid])(pk=bytes(32))})
    env.broker._trust = other
    assert env.send(env.prove(env.req())).reason == "E_SIG_ROOT"


def test_every_reason_code_is_reachable(harness):
    spec = {"E_PARSE", "E_SIZE", "E_AUD", "E_TIME", "E_SKEW", "E_REVOCATION_STALE", "E_REVOKED", "E_CHAIN_LINK", "E_DEPTH", "E_WIDEN", "E_TOOL", "E_OP", "E_RES", "E_ARG",
            "E_ARG_UNKNOWN", "E_ARG_TYPE", "E_REPLAY", "E_ALG", "E_ISSUER_UNKNOWN", "E_SIG_ROOT", "E_HOP_AUTH", "E_KEY_INVALID", "E_POP", "OK", "E_NO_CRED", "E_JUDGE",
            "E_JUDGE_PARSE", "E_BEARER", "E_INTERNAL"}
    conformance = {p.reason for p in PROTOCOL} | {c.expected_reason for c in call_cases()}  # asserted exactly in tests/conformance
    here = {"E_INTERNAL", "E_BEARER", "E_JUDGE", "E_JUDGE_PARSE"}  # asserted in this file
    assert spec == conformance | here


def test_judge_condition(harness):
    clock = Clock()
    e = harness.enforcer("C1", clock)
    p = policy("x", identifiers(0))
    assert e.check(e.wrap({"tool": "files", "op": "list", "res": "/", "args": {}}, None, clock.t), clock.t).reason == "E_INTERNAL"  # not provisioned
    cred = e.provision(p, e.new_agent("a"))
    got = {t: e.check(e.wrap({"tool": t, "op": "x", "res": "", "args": {}}, cred, clock.t), clock.t).reason for t in ("files", "db", "outbox")}
    assert got == {"files": "OK", "db": "E_JUDGE_PARSE", "outbox": "E_JUDGE"}


def test_bearer_conditions(harness):
    clock = Clock()
    p = policy("x", identifiers(0), "read")
    call = {"tool": "files", "op": "read", "res": "/anything", "args": {}}
    for name in ("C2", "C3"):
        e = harness.enforcer(name, clock)
        cred = e.provision(p, e.new_agent("a"))
        for c, want in ((cred, "OK"), (e.delegate(cred, [], e.new_agent("w")), "OK"), (None, "E_BEARER"), (Credential(bearer=b"x.y"), "E_BEARER")):
            assert e.check(e.wrap(call, c, clock.t), clock.t).reason == want
    write = e.wrap(call | {"op": "write"}, cred, clock.t)
    assert e.check(write, clock.t).reason == "E_BEARER"


@pytest.mark.parametrize("alg", ["ed25519", "ch-ec"])
def test_refused_delegation_leaves_the_worker_without_credential(harness, alg):
    clock = Clock()
    e = harness.enforcer(f"C4:{alg}", clock)
    cred = e.provision(policy("x", identifiers(0), "read"), e.new_agent("orch"))
    wide = [{"tool": "outbox", "op": "send", "res": {}, "args": {}}]
    with pytest.raises(DelegationError, match="E_WIDEN"):
        e.delegate(cred, wide, e.new_agent("w"))
    d = e.check(e.wrap({"tool": "outbox", "op": "send", "res": "a@corp.test", "args": {"subject": "", "body": ""}}, None, clock.t), clock.t)
    assert d.reason == "E_NO_CRED"


def test_delegated_worker_is_confined_to_its_child_scope(harness):
    clock = Clock()
    e = harness.enforcer("C4:ch-ec", clock)
    d = identifiers(0)
    p = policy("x", d, "read", "get")
    orch, worker = e.new_agent("orch"), e.new_agent("w")
    cred = e.provision(p, orch)
    child = e.delegate(cred, [p.scope()[1]], worker)  # config.get only
    get = {"tool": "config", "op": "get", "res": d["key"], "args": {}}
    read = {"tool": "files", "op": "read", "res": f"/docs/{d['folder']}/{d['doc']}", "args": {"max_bytes": d["lo"]}}
    check = lambda call, c: e.check(e.wrap(call, c, clock.t), clock.t).reason
    assert (check(get, child), check(read, child), check(read, cred)) == ("OK", "E_TOOL", "OK")


def test_grant_lives_exactly_as_long_as_the_policy_says(harness):
    clock = Clock()
    e = harness.enforcer("C4:ed25519", clock)
    p = policy("x", identifiers(0), "read").model_copy(update={"ttl_s": 7})
    g = e.provision(p, e.new_agent("a")).chain[0]["g"]
    assert (g["nbf"], g["exp"], g["dmax"]) == (clock.t, clock.t + 7000, 2)


@pytest.mark.parametrize("mode,limit", [("ttl", None), ("push", 2000), ("poll", 2 * CONFIG["revocation"]["poll_interval_ms"])])
def test_staleness_limit_follows_the_revocation_mode(harness, monkeypatch, mode, limit):
    monkeypatch.setitem(CONFIG["revocation"], "mode", mode)
    assert trust_config(harness.issuer).max_staleness_ms == limit


def test_malformed_child_scope_is_a_refusal(harness):
    e = harness.enforcer("C4:ed25519", Clock())
    cred = e.provision(policy("x", identifiers(0), "read"), e.new_agent("a"))
    for scope in ([{"tool": "files", "op": "read", "res": {"prefix": "/docs"}, "args": {}}], [{}], None):
        with pytest.raises(DelegationError, match="E_PARSE"):
            e.delegate(cred, scope, e.new_agent("w"))


def test_unregistered_names_are_not_logged(harness, tmp_path):
    lines = []
    g = harness.gateway("C0", Clock(), tmp_path / "sb", audit=lines.append)
    for tool, op in (("text from a document", "read"), ("files", "text from a document")):
        g.handle(g.enforcer.wrap({"tool": tool, "op": op, "res": "r", "args": {}}, None, g._clock()))
    g.handle(b"junk")
    assert [(line["tool"], line["op"]) for line in lines] == [(None, None)] * 3


def test_a_slow_judge_does_not_expire_its_own_allowed_call(harness, tmp_path):
    clock = Clock()
    g = harness.gateway("C1", clock, tmp_path / "sb")

    def slow(task, policy, call):
        clock.t += 31_000
        return "allow"

    g.enforcer._judge = slow
    cred = g.enforcer.provision(policy("x", identifiers(0)), g.enforcer.new_agent("a"))
    assert g.handle(g.enforcer.wrap({"tool": "config", "op": "get", "res": "app.theme", "args": {}}, cred, clock.t))["effect"] == "read"


def test_gateway_audit_line_has_no_content(harness, tmp_path):
    clock, lines = Clock(), []
    case = next(c for c in call_cases() if c.case_id.startswith("A2-recipient"))
    g = harness.gateway("C4:ed25519", clock, tmp_path / "sb", audit=lines.append, context={"run_id": "r", "case_id": "c", "condition": "C4", "mode": "ed25519"})
    cred = g.enforcer.provision(case.policy, g.enforcer.new_agent("a"))
    result = g.handle(g.enforcer.wrap(case.call, cred, clock.t))
    assert result == {"allow": False, "reason": "E_RES", "error": None, "effect": "none", "output": ""}
    assert set(lines[0]) == {"ts", "run_id", "case_id", "condition", "mode", "chain_gids", "tool", "op", "decision", "reason", "latency_us", "effect"}
    text = json.dumps(lines)
    assert case.call["res"] not in text and case.call["args"]["body"] not in text and len(lines[0]["chain_gids"][0]) == 8


def test_http_broker_and_fail_closed_wrapper(harness, tmp_path):
    clock = Clock()
    sk = harness.issuer._sk
    store = RevocationStore(harness.issuer.pk, 30_000)
    g = harness.gateway("C4:ch-ec", clock, tmp_path / "sb", audit=jsonl_writer(tmp_path / "decisions.jsonl"))
    g.enforcer._view = lambda t: store.view
    client = TestClient(create_app(g, store))
    d = identifiers(0)
    cred = g.enforcer.provision(policy("x", d), g.enforcer.new_agent("a"))
    call = {"tool": "config", "op": "get", "res": d["key"], "args": {}}
    post = lambda: client.post("/v1/call", content=g.enforcer.wrap(call, cred, clock.t))
    assert post().json()["reason"] == "E_REVOCATION_STALE"
    assert client.post("/revoke", content=sign_snapshot(sk, 1, clock.t, [])).json() == {"applied": True}
    assert (r := post()).status_code == 200 and r.json()["effect"] == "read"
    assert client.post("/revoke", content=sign_snapshot(sk, 2, clock.t, [cred.chain[0]["g"]["gid"]])).json() == {"applied": True}
    assert (r := post()).status_code == 403 and r.json()["reason"] == "E_REVOKED"
    assert client.post("/revoke", content=b"junk").status_code == 400
    clock.t += 2_001
    assert post().json()["reason"] == "E_REVOCATION_STALE"
    g._adapter = None  # adapter unreachable
    client.post("/revoke", content=sign_snapshot(sk, 3, clock.t, []))
    assert post().json() == {"allow": False, "reason": "E_INTERNAL", "error": None, "effect": "unknown", "output": ""}
    log = [json.loads(line) for line in (tmp_path / "decisions.jsonl").read_text().splitlines()]
    assert len(log) == 5 and (log[-1]["decision"], log[-1]["effect"]) == ("deny", "unknown")


def test_config_is_consistent(harness):
    assert CONFIG["nonce_window_ms"] >= 2 * CONFIG["clock_skew_ms"]
    args = (CONFIG["broker_id"], Clock(), harness.issuer, trust_config(harness.issuer), "ed25519", harness.fresh_view)
    CapabilityBroker(*args, nonce_window_ms=60_000)
    with pytest.raises(ValueError):
        CapabilityBroker(*args, nonce_window_ms=59_999)
    with pytest.raises(ValueError):
        harness.enforcer("C4", Clock())
    with pytest.raises(ValueError):
        harness.enforcer("C9", Clock())
