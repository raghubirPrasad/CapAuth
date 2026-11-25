"""Broker decision procedure: Eq. 3′ as checks D1-D11 (SPEC §7). No I/O, no clock, injected stores only."""
import hashlib
from dataclasses import dataclass, field

from ..chains import MODES
from ..constraints import match
from ..delegate import chain_error
from ..encoding import dec, enc
from ..grant import MAX_CHAIN, MAX_REQUEST, TrustedIssuer, check_request
from .nonce_cache import NonceCache
from .revocation import RevocationView


@dataclass(frozen=True)
class TrustConfig:
    broker_id: str
    issuers: dict[bytes, TrustedIssuer]
    algs: frozenset[str]
    skew_ms: int = 30_000
    max_staleness_ms: int | None = 2_000  # None is TTL-only mode: no revocation view is consulted


@dataclass
class Decision:
    reason: str
    latency_us: float = 0.0  # filled by the caller, which owns the clock
    chain_gids: list[str] = field(default_factory=list)
    call: dict | None = field(default=None, repr=False)  # for forwarding; never logged

    @property
    def allow(self) -> bool:
        """Derived, so that no code path can allow a call with a deny reason."""
        return self.reason == "OK"


class RootCache:
    """Successful root verifications, kept for the lifetime of the grant (SPEC §6.2). Not used by macaroon mode."""

    def __init__(self):
        self._until: dict[bytes, int] = {}

    def verify(self, mode, chain, issuer: TrustedIssuer, t: int) -> bool:
        if mode.alg == "macaroon":
            return mode.verify_root(chain, issuer)
        key = hashlib.sha256(issuer.pk + enc(chain[0])).digest()
        if key in self._until:
            return True
        if not mode.verify_root(chain, issuer):
            return False
        self._until = {k: exp for k, exp in self._until.items() if exp > t}
        self._until[key] = chain[0]["g"]["exp"]
        return True


def parse(data: bytes) -> tuple[dict | None, str | None]:
    """D1, shared by every enforcement condition: (request, None) or (None, reason)."""
    if len(data) > MAX_REQUEST:
        return None, "E_SIZE"
    try:
        req = dec(data)
        if type(req) is dict and type(req.get("chain")) is list and len(req["chain"]) > MAX_CHAIN:
            return None, "E_SIZE"
        return check_request(req), None
    except ValueError:
        return None, "E_PARSE"


def decide(data: bytes, t: int, view: RevocationView | None, nonces: NonceCache, trust: TrustConfig, roots: RootCache) -> Decision:
    req, reason = parse(data)
    if reason:
        return Decision(reason)
    return Decision(_reason(req, t, view, nonces, trust, roots), chain_gids=[link["g"]["gid"].hex()[:8] for link in req["chain"]], call=req["call"])


def _reason(req, t, view, nonces, trust, roots) -> str:
    chain = req["chain"]
    if not chain:
        return "E_NO_CRED"
    grants = [link["g"] for link in chain]
    # D2
    if any(aud != trust.broker_id for aud in (req["aud"], *(g["aud"] for g in grants))):
        return "E_AUD"
    # D3
    if abs(req["ts"] - t) > trust.skew_ms:
        return "E_SKEW"
    if not all(g["nbf"] <= t < g["exp"] for g in grants):
        return "E_TIME"
    # D4: a missing or old view is a deny, never a pass
    if trust.max_staleness_ms is not None:
        if view is None or t - view.as_of > trust.max_staleness_ms:
            return "E_REVOCATION_STALE"
        if any(g["gid"] in view.gids for g in grants):
            return "E_REVOKED"
    # D5
    if reason := chain_error(grants):
        return reason
    # D6
    if reason := match(grants[-1]["scope"], req["call"]):
        return reason
    # D7
    if nonces.seen(req["rid"], t):
        return "E_REPLAY"
    # D8
    algs = {g["agt"]["alg"] for g in grants}
    if len(algs) != 1 or not algs <= trust.algs:
        return "E_ALG"
    mode = MODES[algs.pop()]
    issuer = trust.issuers.get(grants[0]["kid"])
    if issuer is None:
        return "E_ISSUER_UNKNOWN"
    if not roots.verify(mode, chain, issuer, t):
        return "E_SIG_ROOT"
    # D9
    if not all(mode.valid_pk(g["agt"]["pk"]) for g in grants):
        return "E_KEY_INVALID"
    if not mode.verify_hops(chain, issuer):
        return "E_HOP_AUTH"
    # D10
    if not mode.verify_pop(grants[-1], {k: v for k, v in req.items() if k != "pop"}, req["pop"]):
        return "E_POP"
    # D11
    return "OK" if nonces.check_and_insert(req["rid"], t) else "E_REPLAY"
