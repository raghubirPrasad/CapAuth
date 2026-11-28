import httpx
import pytest
from fastapi.testclient import TestClient

from capauth.bench import e5_revocation as e5
from capauth.broker.revocation import RevocationStore
from capauth.config import CONFIG
from capauth.eval.harness import Clock, Harness
from capauth.keys import init_secrets, load_issuer_key


class Fake:
    """Clock, sleep and send for trial(): time moves only when the loop sleeps or a call takes its 2 ms."""

    def __init__(self, answer):
        self.t, self.t0, self._answer = 0.0, None, answer

    def clock(self):
        return self.t

    def sleep(self, s):
        assert s >= 0 and self.t < 10, "trial() never stopped"  # a loop that never sees a deny fails here instead of hanging
        self.t += s

    def send(self):
        self.t += 0.002
        return self._answer(self)

    def revoke(self):
        self.t0 = self.t

    def trial(self, revoke_at, **kw):
        return e5.trial(self.send, self.revoke, self.clock, self.sleep, revoke_at, **kw)


def test_delay_runs_from_t0_to_the_first_deny():
    f = Fake(lambda f: "E_REVOKED" if f.t0 is not None and f.t >= f.t0 + 0.025 else "OK")
    r = f.trial(0.045)  # revoked at the 0.05 tick; calls at 0.05, 0.06, 0.07 are allowed, the one at 0.08 is not
    assert f.t0 == pytest.approx(0.05) and r == {"delay_ms": pytest.approx(32), "reason": "E_REVOKED", "allows_after": 0}


def test_allows_after_the_first_deny_are_counted():
    answers = iter(["OK"] * 3 + ["E_REVOKED", "OK", "E_REVOKED", "OK"] + ["E_REVOKED"] * 200)
    r = Fake(lambda f: next(answers)).trial(0.025)
    assert r == {"delay_ms": pytest.approx(2), "reason": "E_REVOKED", "allows_after": 2}


@pytest.mark.parametrize("stale_from,allows", [(0.13, 3), (0.09, 0)])
def test_fail_closed_check_flags_allows_after_the_staleness_limit(stale_from, allows):
    r = Fake(lambda f: "E_REVOCATION_STALE" if f.t >= stale_from else "OK").trial(0.0, stale_after=0.095)
    assert (r["reason"], r["allows_after"], r["delay_ms"]) == ("E_REVOCATION_STALE", allows, pytest.approx(stale_from * 1000 + 2))


def test_a_deny_before_t0_is_a_broken_setup():
    with pytest.raises(RuntimeError, match="E_AUD before t0"):
        Fake(lambda f: "E_AUD").trial(1.0)


def test_issuer_snapshots_drive_the_broker_decision(tmp_path):
    d = tmp_path / "secrets"
    init_secrets(d)
    h, clock = Harness(d), Clock()
    service = e5.IssuerService(h.issuer, load_issuer_key(d), clock)
    store = RevocationStore(h.issuer.pk, CONFIG["clock_skew_ms"])
    g = e5.gateway(h, clock, store, 2000, tmp_path / "sb")
    cred = e5.grant(h, g.enforcer, clock())
    issuer = TestClient(service.app())
    fetch = lambda: issuer.get("/revocations").content
    ask = lambda: g.handle(g.enforcer.wrap(e5.CALL, cred, clock.t))["reason"]

    def stopped():
        raise httpx.ConnectError("issuer stopped")

    assert ask() == "E_REVOCATION_STALE"  # no snapshot yet
    assert e5.poll_once(fetch, store, clock) and ask() == "OK"
    service.set_up(False)
    assert issuer.get("/revocations").status_code == 503 and not e5.poll_once(fetch, store, clock)
    assert not e5.poll_once(stopped, store, clock)
    clock.t += 2000
    assert ask() == "OK"  # exactly at the limit
    clock.t += 1
    assert ask() == "E_REVOCATION_STALE"
    service.set_up(True)
    assert e5.poll_once(fetch, store, clock) and ask() == "OK"
    service.revoke(cred.chain[0]["g"]["gid"])
    assert ask() == "OK"  # the broker has not seen it yet
    clock.t += 1000
    assert e5.poll_once(fetch, store, clock) and ask() == "E_REVOKED"


def test_ttl_grant_is_backdated_not_shortened(tmp_path):
    d = tmp_path / "secrets"
    init_secrets(d)
    h, clock = Harness(d), Clock()
    g = e5.gateway(h, clock, RevocationStore(h.issuer.pk, 0), None, tmp_path / "sb")
    grant = e5.grant(h, g.enforcer, clock(), age_ms=29_000).chain[0]["g"]
    assert (grant["nbf"], grant["exp"]) == (clock.t - 29_000, clock.t + 1000)
    assert g.handle(g.enforcer.wrap(e5.CALL, e5.grant(h, g.enforcer, clock(), 29_000), clock.t))["reason"] == "OK"  # TTL-only: no view
