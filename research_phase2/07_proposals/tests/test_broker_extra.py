# Target: tests/unit/test_broker_extra.py (new file; DECISIONS D05, research_phase2/07_proposals/proposed_tests.md).
# Reuses the module-scoped `harness` fixture of test_broker.py, as test_gates.py imports from test_replay.py.
import json

import pytest
from fastapi.testclient import TestClient

from capauth.broker.app import create_app
from capauth.config import CONFIG
from capauth.delegate import delegate
from capauth.eval.gen_crafted import Env, identifiers, policy
from capauth.eval.harness import Clock
from test_broker import harness  # noqa: F401  (pytest fixture)

MODES = ["ed25519", "ch-ec", "ch-dl", "macaroon"]


def test_a_failing_audit_writer_turns_an_allowed_call_into_a_deny(harness, tmp_path):
    clock, d = Clock(), identifiers(0)

    def broken(line):
        raise OSError("audit disk full")

    g = harness.gateway("C4:ed25519", clock, tmp_path / "sb", audit=broken)
    cred = g.enforcer.provision(policy("x", d), g.enforcer.new_agent("a"))
    call = {"tool": "config", "op": "set", "res": d["key"], "args": {"value": "dark"}}
    r = TestClient(create_app(g), raise_server_exceptions=False).post("/v1/call", content=g.enforcer.wrap(call, cred, clock.t))
    assert (r.status_code, r.json()) == (403, {"allow": False, "reason": "E_INTERNAL", "error": None, "effect": "unknown", "output": ""})
    assert json.loads((tmp_path / "sb" / "config.json").read_text())[d["key"]] == "dark"  # the tool ran, hence "unknown"


def test_request_size_limit_is_64_kib_inclusive(harness):
    env = Env(harness, "ed25519", 0)

    def sized(n):  # root-only chain padded through its task text; the 3-byte text header is the same for every n used here
        chain = env.issuer.issue(env.orch, env.narrow, sub="alice", aud=CONFIG["broker_id"], nbf=env.t0, exp=env.t0 + 9_000, dmax=0, task="x" * n)
        return env.prove(env.req(chain), env.orch)

    n = 65_536 - len(sized(1_000)) + 1_000
    at, over = sized(n), sized(n + 1)
    assert (len(at), len(over)) == (65_536, 65_537)
    assert (env.send(at).reason, env.send(over).reason) == ("OK", "E_SIZE")


@pytest.mark.parametrize("alg", MODES)
def test_audience_of_a_child_link_alone_is_checked(harness, alg):
    env = Env(harness, alg, 0)
    send = lambda chain: env.send(env.prove(env.req(chain))).reason
    assert (send(env.forged()), send(env.forged(aud="other-broker"))) == ("OK", "E_AUD")


@pytest.mark.parametrize("alg", MODES)
def test_a_revoked_middle_link_revokes_the_chain(harness, alg):
    env = Env(harness, alg, 0)
    w2 = env.broker.new_agent("w2")
    chain = delegate(env.chain, env.worker.sk, env.narrow, w2)  # root -> worker -> w2
    send = lambda: env.send(env.prove(env.req(chain), w2)).reason
    assert send() == "OK"
    env.revoked.add(chain[1]["g"]["gid"])
    assert send() == "E_REVOKED"
