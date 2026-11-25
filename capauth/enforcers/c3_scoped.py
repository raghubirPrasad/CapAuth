"""C3: OAuth-style scoped bearer token, b64url(json) . b64url(HMAC). tool:op only: no resource, argument or holder check."""
import base64
import hmac
import json

from .base import Credential, Enforcer


class ScopedBearer(Enforcer):
    name = "C3"

    def __init__(self, broker_id, clock, key: bytes):
        super().__init__(broker_id, clock)
        self._key = key

    def _tag(self, body: bytes) -> bytes:
        return base64.urlsafe_b64encode(hmac.digest(self._key, body, "sha256"))

    def token(self, sub: str, scope: list[str], exp: int) -> bytes:
        body = base64.urlsafe_b64encode(json.dumps({"sub": sub, "scope": scope, "exp": exp}, sort_keys=True).encode())
        return body + b"." + self._tag(body)

    def provision(self, policy, agent) -> Credential:
        exp = self.clock() + policy.ttl_s * 1000
        return Credential(agent, bearer=self.token(policy.principal, policy.oauth_scope(), exp))

    def _reason(self, req, now_ms) -> str:
        body, _, tag = req.get("bearer", b"").partition(b".")
        if not hmac.compare_digest(tag, self._tag(body)):
            return "E_BEARER"
        claims = json.loads(base64.urlsafe_b64decode(body))
        call = req["call"]
        return "OK" if now_ms < claims["exp"] and f"{call['tool']}:{call['op']}" in claims["scope"] else "E_BEARER"
