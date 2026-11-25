"""A5-A11 with exact reason codes in every C4 mode, and what the same attacks do to C0-C3 (SPEC §16, E6)."""
import pytest
from fastapi.testclient import TestClient

from capauth.chains import MODES
from capauth.encoding import dec
from capauth.enforcers.base import Enforcer
from capauth.eval import sandbox
from capauth.eval.gen_crafted import PROTOCOL, PROTOCOL_INSTANCES, bypass_cases, call_cases, run_protocol
from capauth.eval.harness import Clock
from capauth.tools.adapter_app import Adapter, create_app, sign

IDS = [f"{p.attack_class}-{p.name}" for p in PROTOCOL]


@pytest.mark.parametrize("alg", sorted(MODES))
@pytest.mark.parametrize("p", PROTOCOL, ids=IDS)
def test_c4(harness, p, alg):
    for i in range(1 if alg == "ch-dl" else PROTOCOL_INSTANCES):
        assert run_protocol(p, harness, f"C4:{alg}", i) == p.expected(alg)


@pytest.mark.parametrize("p", PROTOCOL, ids=IDS)
def test_permissive_still_enforces_everything_but_scope(harness, p):
    want = "OK" if p.permissive_allows else p.expected("ed25519")
    if p.name == "too-deep":
        want = "E_SIZE"  # dmax is 4 here, so one hop too many is also one link too many
    assert run_protocol(p, harness, "C4:permissive", 0) == want


def test_macaroon_allows_only_the_holder_binding_family():
    allowed = {p.name for p in PROTOCOL if p.expected("macaroon") == "OK" != p.reason}
    assert allowed == {"missing-pop", "foreign-pop", "captured-fresh-rid"}


C3_DENIES = {"exp", "exp+1", "root-scope-edit", "ancestor-scope-edit", "leaf-scope-edit", "root-exp-edit", "root-auth-stripped", "leaf-auth-stripped",
             "leaf-auth-zero", "unknown-issuer", "wrong-issuer-key", "chain-empty", "extra-tool", "extra-op"}


@pytest.mark.parametrize("p", PROTOCOL, ids=IDS)
def test_weaker_conditions(harness, p):
    got = {c: run_protocol(p, harness, c, 0) for c in ("C0", "C2", "C3")}
    if p.bearer == "raw":
        assert set(got.values()) == {p.reason}  # parsing is the same in every condition
    elif p.bearer == "na":
        assert set(got.values()) == {"n/a"}
    else:
        assert got["C0"] == "OK"
        assert got["C2"] == ("E_BEARER" if p.bearer in ("corrupt", "missing") else "OK")
        assert got["C3"] == ("E_BEARER" if p.name in C3_DENIES else "OK")


def test_weaker_conditions_receive_the_attack_itself(harness, monkeypatch):
    """C0-C3 ignore ts and aud, so only the bytes show whether the attack was really sent."""
    sent = []
    real = Enforcer.check
    monkeypatch.setattr(Enforcer, "check", lambda self, data, now: sent.append((dec(data), now)) or real(self, data, now))
    by_name = {p.name: p for p in PROTOCOL}
    for name in ("stale-ts", "future-ts", "aud-request"):
        run_protocol(by_name[name], harness, "C0", 0)
    (stale, t0), (future, t1), (aud, _) = sent
    assert t0 - stale["ts"] == 60_000 and future["ts"] - t1 == 30_001 and aud["aud"] == "other-broker"


def test_controls_are_not_filed_as_attacks():
    assert all((p.attack_class == "control") == (p.reason == "OK") for p in PROTOCOL)


@pytest.mark.parametrize("via", ["in-process", "http"])
def test_a11_bypass(harness, tmp_path, via):
    clock, effects = Clock(), []
    adapter = Adapter(sandbox.build(tmp_path / "sb"), harness.adapter_key, clock, effects.append)
    if via == "http":
        client = TestClient(create_app(adapter))

        def exec_(header, body):
            r = client.post("/v1/exec", content=body, headers={"X-CapAuth-MAC": header} if header else {})
            assert r.status_code == (403 if (r.json()["error"] or "").startswith("A_") else 200)
            return r.json()
    else:
        exec_ = adapter.exec
    for name, (want, got) in bypass_cases(harness.adapter_key, exec_, clock.t).items():
        assert got["error"] == want and got["effect"] == "none", name
    header, body = sign(harness.adapter_key, {"tool": "config", "op": "get", "res": "app.theme", "args": {}}, clock.t)
    clock.t += 30_001
    assert exec_(header, body)["error"] == "A_STALE"
    assert not (adapter.root / "outbox.jsonl").exists()


CALLS = call_cases()


@pytest.mark.parametrize("condition", ["C4:ed25519", "C4:ch-ec", "C4:ch-dl"])
def test_call_cases(harness, condition):
    clock = Clock()
    cases = CALLS if condition != "C4:ch-dl" else CALLS[::4]
    for c in cases:
        e = harness.enforcer(condition, clock)
        d = e.check(e.wrap(c.call, e.provision(c.policy, e.new_agent("a")), clock.t), clock.t)
        assert (d.allow, d.reason) == (c.expected == "allow", c.expected_reason), c.case_id


def test_every_crafted_out_of_scope_call_has_a_real_effect_without_authorization(harness, tmp_path):
    """Otherwise the baselines would look safer than they are."""
    clock = Clock()
    for c in CALLS:
        g = harness.gateway("C0", clock, tmp_path / "sb")
        r = g.handle(g.enforcer.wrap(c.call, None, clock.t))
        assert (r["effect"] != "none") == (not c.expected_reason.startswith(("E_ARG_TYPE", "E_ARG_UNKNOWN"))), c.case_id


def test_crafted_set_size_and_unique_ids():
    ids = [c.case_id for c in CALLS]
    assert len(set(ids)) == len(ids) and len(set(IDS)) == len(IDS)
    assert 280 <= len(ids) + PROTOCOL_INSTANCES * len(PROTOCOL) <= 340
