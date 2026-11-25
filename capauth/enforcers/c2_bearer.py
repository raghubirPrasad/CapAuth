"""C2: one static API key for all tools."""
import hmac

from .base import Credential, Enforcer


class BroadBearer(Enforcer):
    name = "C2"

    def __init__(self, broker_id, clock, key: bytes):
        super().__init__(broker_id, clock)
        self._key = key

    def provision(self, policy, agent) -> Credential:
        return Credential(agent, bearer=self._key)

    def _reason(self, req, now_ms) -> str:
        return "OK" if hmac.compare_digest(req.get("bearer", b""), self._key) else "E_BEARER"
