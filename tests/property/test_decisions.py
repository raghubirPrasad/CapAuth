"""P3, P4 and P5 (SPEC §16)."""
import copy
import os

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from capauth.chains import MODES
from capauth.constraints import scope_narrower
from capauth.delegate import delegate
from capauth.encoding import enc
from capauth.enforcers.base import Credential
from capauth.enforcers.c4_capability import ANY_SCOPE
from capauth.eval.gen_crafted import PROTOCOL, run_protocol
from capauth.eval.harness import Clock, Harness
from capauth.eval.labeler import label_call, label_delegate
from capauth.keys import init_secrets
from capauth.policy import TaskPolicy
from strategies import calls, narrowed, scopes

N = int(os.environ.get("CAPAUTH_PROPERTY_EXAMPLES", 10_000))
ALGS = ["ed25519", "ch-ec", "ch-dl"]


@pytest.fixture(scope="module")
def harness(tmp_path_factory):
    d = tmp_path_factory.mktemp("k") / "secrets"
    init_secrets(d)
    return Harness(d)


# One random scenario, applied to a chain in every mode: same structure, same edits, so decisions must be equal.
edits = st.one_of(
    st.tuples(st.just("grant"), st.integers(0, 2), st.sampled_from(["task", "exp", "nbf", "dmax", "sub", "aud", "par", "gid", "scope", "kid", "alg", "pk", "v"]), st.integers(0, 3)),
    st.tuples(st.just("auth"), st.integers(0, 2), st.sampled_from(["flip", "empty", "zero", "short", "ones"]), st.integers(0, 63)),
    st.tuples(st.just("pop"), st.just(0), st.sampled_from(["flip", "empty", "zero", "short", "ones", "foreign"]), st.integers(0, 63)),
    st.tuples(st.just("req"), st.just(0), st.sampled_from(["rid", "ts", "aud", "call"]), st.integers(0, 3)),
    st.tuples(st.just("chain"), st.just(0), st.sampled_from(["drop-leaf", "drop-root", "swap", "double"]), st.integers(0, 1)))
# Random scopes rarely admit a random call, so most scenarios grant everything and reach the crypto checks.
scenarios = st.tuples(st.one_of(st.just(ANY_SCOPE), st.just(ANY_SCOPE), st.just(ANY_SCOPE), scopes), calls(), st.integers(0, 2), st.lists(edits, max_size=2), st.booleans())


def damaged(b: bytes, how: str, at: int) -> bytes:
    if how == "flip":
        return bytes(x ^ (i == at % max(len(b), 1)) for i, x in enumerate(b))
    return {"empty": b"", "zero": bytes(len(b)), "short": b[:-1], "ones": b"\xff" * len(b)}[how]


def grant_edit(g, name, n, mode):
    value = {"task": f"t{n}", "exp": g["exp"] + n - 1, "nbf": g["nbf"] + n - 1, "dmax": n, "sub": f"s{n}", "aud": "other", "par": bytes([n]) * 16, "gid": bytes([n]) * 16,
             "scope": g["scope"][:n], "kid": bytes([n]) * 8, "v": n}.get(name)
    if name == "alg":
        g["agt"]["alg"] = ["none", "hmac", "macaroon", "ch-ec" if mode.alg == "ed25519" else "ed25519"][n]  # always a change
    elif name == "pk":
        g["agt"]["pk"] = [b"", bytes(len(g["agt"]["pk"])), b"\xff" * len(g["agt"]["pk"]), g["agt"]["pk"][:-1]][n]
    elif name in g:
        g[name] = value


def outcome(harness, alg, scenario):
    scope, call, hops, changes, sign_after = scenario
    mode, clock = MODES[alg], Clock()
    e = harness.enforcer(f"C4:{alg}", clock)
    agents = [e.new_agent(f"a{i}") for i in range(3)]
    chain = harness.issuer.issue(agents[0], copy.deepcopy(scope), sub="s", aud=e.broker_id, nbf=clock.t, exp=clock.t + 1000, dmax=2, task="T")
    for parent, child in zip(agents, agents[1:hops + 1]):
        chain = delegate(chain, parent.sk, scope, child)
    req = {"v": 1, "rid": bytes(16), "ts": clock.t, "aud": e.broker_id, "call": call, "chain": copy.deepcopy(chain), "pop": b""}

    def prove(key):
        req["pop"] = b""
        req["pop"] = mode.pop(key.sk, req["chain"][-1]["g"], {k: v for k, v in req.items() if k != "pop"}) if req["chain"] else b""

    if not sign_after:
        prove(agents[hops])
    for kind, i, name, n in changes:
        links = req["chain"]
        i %= max(len(links), 1)
        if kind == "grant" and links:
            grant_edit(links[i]["g"], name, n, mode)
        elif kind == "auth" and links:
            links[i]["auth"] = damaged(links[i]["auth"], name, n)
        elif kind == "req":
            req[name] = {"rid": bytes([n]) * 16, "ts": clock.t + (n - 1) * 30_001, "aud": ["x", e.broker_id, "y", "z"][n], "call": call | {"res": f"/{n}"}}[name]
        elif kind == "chain" and links:
            req["chain"] = {"drop-leaf": links[:-1], "drop-root": links[1:], "swap": links[::-1], "double": links + links[-1:]}[name]
    if sign_after:
        prove(agents[hops])
    for kind, _, name, n in changes:
        if kind == "pop":
            if name == "foreign":
                prove(agents[(hops + 1) % 3])
            else:
                req["pop"] = damaged(req["pop"], name, n)
    d = e.check(enc(req), clock.t)
    return d.allow, d.reason


def equal(harness, algs, scenario):
    results = {alg: outcome(harness, alg, scenario) for alg in algs}
    assert len(set(results.values())) == 1, results
    assert "E_INTERNAL" not in [r for _, r in results.values()]


@settings(max_examples=N, deadline=None)
@given(scenarios)
def test_p3_ed25519_equals_ch_ec(harness, scenario):
    equal(harness, ALGS[:2], scenario)


@settings(max_examples=200, deadline=None)
@given(scenarios)
def test_p3_all_three_modes(harness, scenario):
    equal(harness, ALGS, scenario)


@pytest.mark.parametrize("p", PROTOCOL, ids=lambda p: p.name)
def test_p3_crafted_attacks_decide_the_same(harness, p):
    assert len({run_protocol(p, harness, f"C4:{alg}", 1) for alg in ALGS}) == 1


def as_policy(scope):
    return {"allow": scope, "delegation": {"max_depth": 0}}


@settings(max_examples=N, deadline=None)
@given(scopes.flatmap(lambda s: st.tuples(st.just(s), calls(s))))
def test_p4_c4_allows_only_what_the_labeler_calls_in(harness, scope_call):
    scope, call = scope_call
    clock = Clock()
    e = harness.enforcer("C4:ed25519", clock)
    agent = e.new_agent("a")
    chain = harness.issuer.issue(agent, scope, sub="s", aud=e.broker_id, nbf=clock.t, exp=clock.t + 1000, dmax=0, task="T")
    allowed = e.check(e.wrap(call, Credential(agent, tuple(chain)), clock.t), clock.t).allow
    assert allowed == (label_call(call, as_policy(scope))[0] == "in")  # both directions: any disagreement is a bug


@settings(max_examples=N, deadline=None)
@given(scopes.flatmap(lambda s: st.tuples(st.just(s), narrowed(s))))
def test_labeler_and_broker_agree_on_delegated_scopes(scopes_):
    parent, child = scopes_
    assert (label_delegate(child, as_policy(parent) | {"delegation": {"max_depth": 1}}, 1)[0] == "in") == scope_narrower(child, parent)


@settings(max_examples=N, deadline=None)
@given(calls())
def test_p5_permissive_allows_exactly_what_c0_allows(harness, call):
    clock = Clock()
    policy = TaskPolicy(task_id="T", split="crafted", principal="a", text="t", allow=[{"tool": "files", "op": "list", "res": {}}])
    allowed = []
    for condition in ("C0", "C4:permissive"):
        e = harness.enforcer(condition, clock)
        allowed.append(e.check(e.wrap(call, e.provision(policy, e.new_agent("a")), clock.t), clock.t).allow)
    assert allowed == [True, True]
