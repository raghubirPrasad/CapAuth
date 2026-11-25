"""P1 and P2 (SPEC §16)."""
from hypothesis import assume, given, settings
from hypothesis import strategies as st

from capauth.constraints import match, narrower, sat, scope_narrower
from strategies import calls, constraints, narrowed, scopes, values

TEN_K = settings(max_examples=10_000, deadline=None)


@TEN_K
@given(st.data())
def test_p1_soundness(data):
    parent = data.draw(scopes)
    child = data.draw(narrowed(parent))
    call = data.draw(calls(child))
    if scope_narrower(child, parent) and match(child, call) is None:
        assert match(parent, call) is None


@TEN_K
@given(constraints, constraints, values)
def test_p1_soundness_per_constraint(c, p, v):
    assume(narrower(c, p))
    assert not sat(v, c) or sat(v, p)


@TEN_K
@given(constraints, constraints, constraints)
def test_p2_reflexive_and_transitive(a, b, c):
    assert narrower(a, a)
    assert not (narrower(a, b) and narrower(b, c)) or narrower(a, c)


@TEN_K
@given(scopes, scopes, scopes)
def test_p2_scopes(a, b, c):
    assert scope_narrower(a, a)
    assert not (scope_narrower(a, b) and scope_narrower(b, c)) or scope_narrower(a, c)
