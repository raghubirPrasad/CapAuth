"""C4: the capability broker. Eq. 3′ at check, Eq. 4′ at delegation."""
from collections.abc import Callable
from pathlib import Path

from ..broker.decide import Decision, RootCache, TrustConfig, decide
from ..broker.nonce_cache import NonceCache
from ..broker.revocation import RevocationView
from ..chains import MODES
from ..delegate import delegate
from ..encoding import enc
from ..issuer import Issuer
from ..tools.registry import OPS
from .base import Credential, Enforcer

ANY_SCOPE = [{"tool": tool, "op": op, "res": {}, "args": {}} for tool, op in OPS]


class CapabilityBroker(Enforcer):
    def __init__(self, broker_id, clock, issuer: Issuer, trust: TrustConfig, alg: str,
                 view: Callable[[int], RevocationView | None], nonce_window_ms: int = 120_000, permissive: bool = False,
                 nonce_db_path: str | Path | None = None):
        super().__init__(broker_id, clock)
        if nonce_window_ms < 2 * trust.skew_ms:
            raise ValueError("a nonce must outlive every timestamp it could be replayed under")
        self.alg, self.name = alg, f"C4:{alg}" + (":permissive" if permissive else "")
        self._issuer, self._trust, self._view, self._permissive = issuer, trust, view, permissive
        self._nonces, self._roots = NonceCache(nonce_window_ms, nonce_db_path, namespace=f"broker:{broker_id}"), RootCache()

    def provision(self, policy, agent) -> Credential:
        now = self.clock()
        chain = self._issuer.issue(agent, ANY_SCOPE if self._permissive else policy.scope(), sub=policy.principal, aud=self.broker_id,
                                   nbf=now, exp=now + policy.ttl_s * 1000, dmax=4 if self._permissive else policy.delegation.max_depth,
                                   task=policy.task_id)
        return Credential(agent, tuple(chain))

    def delegate(self, parent, child_scope, child) -> Credential:
        scope = ANY_SCOPE if self._permissive else child_scope
        return Credential(child, tuple(delegate(list(parent.chain), parent.keys.sk, scope, child)))

    def _prove(self, req, cred) -> bytes:
        if cred is None:
            return enc(req)
        body = {k: v for k, v in req.items() if k != "pop"}
        return enc(req | {"pop": MODES[cred.keys.alg].pop(cred.keys.sk, cred.chain[-1]["g"], body)})

    def _decide(self, data, now_ms) -> Decision:
        return decide(data, now_ms, self._view(now_ms), self._nonces, self._trust, self._roots)
