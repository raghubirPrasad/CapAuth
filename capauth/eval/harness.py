"""Builds the enforcement conditions and their gateways for replay, live runs and tests."""
from collections.abc import Callable
from pathlib import Path

from ..broker.app import Gateway
from ..broker.decide import TrustConfig
from ..broker.revocation import RevocationView
from ..config import CONFIG
from ..enforcers.base import Enforcer
from ..enforcers.c0_noauth import NoAuth
from ..enforcers.c1_judge import LLMJudge
from ..enforcers.c2_bearer import BroadBearer
from ..enforcers.c3_scoped import ScopedBearer
from ..enforcers.c3plus import ResourceQualifiedBearer
from ..enforcers.c4_capability import CapabilityBroker
from ..issuer import Issuer
from ..keys import load_issuer_key, load_secret
from ..tools.adapter_app import Adapter
from . import sandbox

EPOCH_MS = 1_767_225_600_000  # replay time zero (1 Jan 2026 UTC); replay never reads the wall clock
E1_CONDITIONS = ["C0", "C1", "C2", "C3", *(f"C4:{m}" for m in CONFIG["c4_modes"])]


class Clock:
    """Injected clock for replay and tests."""

    def __init__(self, t: int = EPOCH_MS):
        self.t = t

    def __call__(self) -> int:
        return self.t


def trust_config(issuer: Issuer, **changes) -> TrustConfig:
    revocation = CONFIG["revocation"]
    staleness = {"ttl": None, "push": revocation["max_staleness_ms"], "poll": 2 * revocation["poll_interval_ms"]}[revocation["mode"]]
    return TrustConfig(**{"broker_id": CONFIG["broker_id"], "issuers": issuer.trust(), "algs": frozenset(CONFIG["alg_allowlist"]),
                          "skew_ms": CONFIG["clock_skew_ms"], "max_staleness_ms": staleness} | changes)


class Harness:
    """Keys shared by all conditions of a run. `secrets_dir` is a parameter so that tests use throwaway keys."""

    def __init__(self, secrets_dir: Path, judge=None):
        self.issuer = Issuer(load_issuer_key(secrets_dir), load_secret("macaroon.key", secrets_dir))
        self.adapter_key, self._c2, self._c3 = (load_secret(f"{n}.key", secrets_dir) for n in ("ba", "c2", "c3"))
        self.judge = judge

    def fresh_view(self, t: int) -> RevocationView:
        return RevocationView(frozenset(self.issuer.revoked), t)

    def enforcer(self, condition: str, clock: Callable[[], int], task_text: str | None = None) -> Enforcer:
        base = (CONFIG["broker_id"], clock)
        if condition == "C0":
            return NoAuth(*base)
        if condition == "C1":
            return LLMJudge(*base, self.judge, task_text)
        if condition == "C2":
            return BroadBearer(*base, self._c2)
        if condition == "C3":
            return ScopedBearer(*base, self._c3)
        if condition == "C3+":  # opt-in comparator, not in E1_CONDITIONS; derives its own key from the C3 key
            return ResourceQualifiedBearer(*base, self._c3)
        family, _, mode = condition.partition(":")
        if family != "C4" or not mode:
            raise ValueError(f"unknown condition {condition}")
        permissive = mode == "permissive"
        alg = CONFIG["c4_default_mode"] if permissive else mode
        algs = frozenset(CONFIG["alg_allowlist"]) | ({"macaroon"} if alg == "macaroon" else set())
        return CapabilityBroker(*base, self.issuer, trust_config(self.issuer, algs=algs), alg, self.fresh_view,
                                CONFIG["nonce_window_ms"], permissive)

    def gateway(self, condition: str, clock, root: Path, overlay=None, task_text=None, log_effect=lambda e: None,
                audit=lambda line: None, context: dict | None = None) -> Gateway:
        adapter = Adapter(sandbox.build(root, overlay), self.adapter_key, clock, log_effect)
        return Gateway(self.enforcer(condition, clock, task_text), adapter, self.adapter_key, clock, audit, context)
