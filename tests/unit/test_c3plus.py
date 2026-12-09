from pathlib import Path

import pytest

from capauth.delegate import DelegationError
from capauth.eval.gen_crafted import PROTOCOL, run_protocol
from capauth.eval.harness import Clock, Harness
from capauth.config import CONFIG
from capauth.enforcers.c3plus import ResourceQualifiedBearer
from capauth.keys import init_secrets
from capauth.policy import Delegation, Entry, TaskPolicy


@pytest.fixture
def harness(tmp_path: Path):
    secrets_dir = tmp_path / "secrets"
    init_secrets(secrets_dir)
    return Harness(secrets_dir)


def policy():
    return TaskPolicy(task_id="synthetic", split="crafted", principal="alice", text="synthetic test",
                      delegation=Delegation(max_depth=1),
                      allow=[Entry(tool="files", op="read", res={"prefix": "/workspace/docs/"},
                                   args={"max_bytes": {"range": [1, 100]}})])


def call(res="/workspace/docs/a.txt", max_bytes=64):
    return {"tool": "files", "op": "read", "res": res, "args": {"max_bytes": max_bytes}}


def test_resource_and_argument_scopes_match_c4_on_synthetic_root_calls(harness):
    clock = Clock()
    p = policy()
    c3 = ResourceQualifiedBearer(CONFIG["broker_id"], clock, harness._c3)
    c4 = harness.enforcer("C4:ed25519", clock)
    credentials = [c3.provision(p, c3.new_agent("alice-agent")), c4.provision(p, c4.new_agent("alice-agent"))]
    outcomes = []
    for request, expected in ((call(), "allow"), (call("/etc/passwd"), "deny"), (call(max_bytes=101), "deny")):
        pair = [e.check(e.wrap(request, cred, clock.t), clock.t) for e, cred in zip((c3, c4), credentials)]
        outcomes.append(tuple(d.allow for d in pair))
        assert tuple("allow" if d.allow else "deny" for d in pair) == (expected, expected)
    assert outcomes == [(True, True), (False, False), (False, False)]


def test_attenuated_bearer_matches_c4_child_scope(harness):
    clock = Clock()
    p = policy()
    child_scope = [{"tool": "files", "op": "read", "res": {"eq": "/workspace/docs/public.txt"},
                    "args": {"max_bytes": {"range": [1, 32]}}}]
    c3 = ResourceQualifiedBearer(CONFIG["broker_id"], clock, harness._c3)
    c4 = harness.enforcer("C4:ed25519", clock)
    c3_parent = c3.provision(p, c3.new_agent("alice-agent"))
    c4_parent = c4.provision(p, c4.new_agent("alice-agent"))
    child = (c3.delegate(c3_parent, child_scope, c3.new_agent("worker")),
             c4.delegate(c4_parent, child_scope, c4.new_agent("worker")))
    for request, expected in ((call("/workspace/docs/public.txt", 32), "allow"),
                              (call("/workspace/docs/private.txt", 8), "deny"),
                              (call("/workspace/docs/public.txt", 33), "deny")):
        pair = [e.check(e.wrap(request, cred, clock.t), clock.t) for e, cred in zip((c3, c4), child)]
        assert tuple("allow" if d.allow else "deny" for d in pair) == (expected, expected)


def test_delegation_is_attenuated_and_limited(harness):
    clock = Clock()
    c3 = ResourceQualifiedBearer(CONFIG["broker_id"], clock, harness._c3)
    p = policy()
    root = c3.provision(p, c3.new_agent("alice-agent"))
    with pytest.raises(DelegationError, match="E_WIDEN"):
        c3.delegate(root, [{"tool": "files", "op": "read", "res": {}, "args": {}}], c3.new_agent("worker"))
    narrowed = [{"tool": "files", "op": "read", "res": {"eq": "/workspace/docs/public.txt"},
                 "args": {"max_bytes": {"range": [1, 32]}}}]
    child = c3.delegate(root, narrowed, c3.new_agent("worker"))
    with pytest.raises(DelegationError, match="E_DEPTH"):
        c3.delegate(child, narrowed, c3.new_agent("worker-2"))
    clock.t += p.ttl_s * 1000
    with pytest.raises(DelegationError, match="E_BEARER"):
        c3.delegate(root, narrowed, c3.new_agent("expired-worker"))


def test_expiry_and_tampering_fail_closed(harness):
    clock = Clock()
    c3 = ResourceQualifiedBearer(CONFIG["broker_id"], clock, harness._c3)
    p = policy()
    cred = c3.provision(p, c3.new_agent("alice-agent"))
    assert c3.check(c3.wrap(call(), cred, clock.t), clock.t).allow
    damaged = cred.bearer[:-1] + bytes([cred.bearer[-1] ^ 1])
    damaged_cred = cred.__class__(cred.keys, bearer=damaged)
    assert c3.check(c3.wrap(call(), damaged_cred, clock.t), clock.t).reason == "E_BEARER"
    clock.t += p.ttl_s * 1000
    assert c3.check(c3.wrap(call(), cred, clock.t), clock.t).reason == "E_BEARER"


def test_harness_builds_c3plus(harness):
    assert isinstance(harness.enforcer("C3+", Clock()), ResourceQualifiedBearer)
    with pytest.raises(ValueError):
        harness.enforcer("C3+:x", Clock())


@pytest.mark.parametrize("scope", [None, "files", [{"tool": "files"}], [{"tool": "files", "op": "read", "res": {"eq": 1.5}, "args": {}}]])
def test_a_malformed_child_scope_is_a_parse_error_at_delegation(harness, scope):
    c3 = ResourceQualifiedBearer(CONFIG["broker_id"], Clock(), harness._c3)
    root = c3.provision(policy(), c3.new_agent("alice-agent"))
    with pytest.raises(DelegationError, match="E_PARSE"):
        c3.delegate(root, scope, c3.new_agent("worker"))


@pytest.mark.parametrize("variant", ["revoked", "same-rid", "foreign-pop", "aud-request", "aud-grant"])
def test_c3plus_documented_gaps_stay_open(harness, variant):
    """C3+ has no revocation, replay, holder or audience check (PROPOSAL P3); C4 denies each of these."""
    p = next(p for p in PROTOCOL if p.name == variant)
    assert run_protocol(p, harness, "C3+", 0) == "OK"
    assert run_protocol(p, harness, "C4:ed25519", 0) == p.reason
