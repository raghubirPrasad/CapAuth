"""PROPOSAL P3 §16: C3+ decides like C4:ed25519 up to D6 on fresh root tokens."""
import copy
import os

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from capauth.config import CONFIG
from capauth.enforcers.base import Credential
from capauth.enforcers.c3plus import ResourceQualifiedBearer
from capauth.eval.harness import Clock, Harness
from capauth.keys import init_secrets
from strategies import calls, scopes

N = int(os.environ.get("CAPAUTH_PROPERTY_EXAMPLES", 10_000))


@pytest.fixture(scope="module")
def harness(tmp_path_factory):
    d = tmp_path_factory.mktemp("k") / "secrets"
    init_secrets(d)
    return Harness(d)


@settings(max_examples=N, deadline=None)
@given(st.data())
def test_c3plus_allows_exactly_when_c4_reaches_d6_ok(harness, data):
    scope = data.draw(scopes)
    call = data.draw(calls(scope))
    clock = Clock()
    c3, c4 = ResourceQualifiedBearer(CONFIG["broker_id"], clock, harness._c3), harness.enforcer("C4:ed25519", clock)
    agent = c4.new_agent("a")
    token = c3._token({"sub": "s", "scope": copy.deepcopy(scope), "exp": clock.t + 1000, "dmax": 0})
    chain = harness.issuer.issue(agent, copy.deepcopy(scope), sub="s", aud=c4.broker_id, nbf=clock.t, exp=clock.t + 1000, dmax=0, task="T")
    got = [e.check(e.wrap(call, cred, clock.t), clock.t).reason
           for e, cred in ((c3, Credential(agent, bearer=token)), (c4, Credential(agent, tuple(chain))))]
    assert got[0] == got[1]
