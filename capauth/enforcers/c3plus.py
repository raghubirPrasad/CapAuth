"""C3+: HMAC bearer authorization with resource and typed-argument scopes.

This controlled comparator keeps bearer semantics but models trusted token
re-issuance for narrowing. It is not an RFC 8693 implementation.
"""
import base64
import binascii
import hmac
import json

from ..constraints import scope_narrower, match
from ..delegate import DelegationError
from ..grant import check_scope
from .base import Credential, Enforcer


class ResourceQualifiedBearer(Enforcer):
    name = "C3+"

    def __init__(self, broker_id, clock, key: bytes):
        super().__init__(broker_id, clock)
        self._key = hmac.digest(key, b"capauth/c3plus/v1", "sha256")

    def _tag(self, body: bytes) -> bytes:
        return base64.urlsafe_b64encode(hmac.digest(self._key, body, "sha256"))

    def _token(self, claims: dict) -> bytes:
        body = base64.urlsafe_b64encode(json.dumps(claims, sort_keys=True, separators=(",", ":")).encode())
        return body + b"." + self._tag(body)

    def _claims(self, token: bytes) -> dict | None:
        if type(token) is not bytes:
            return None
        body, sep, tag = token.partition(b".")
        if not sep or not hmac.compare_digest(tag, self._tag(body)):
            return None
        try:
            claims = json.loads(base64.urlsafe_b64decode(body))
            if (type(claims) is not dict or claims.keys() != {"sub", "scope", "exp", "dmax"}
                    or type(claims["sub"]) is not str or type(claims["exp"]) is not int
                    or type(claims["dmax"]) is not int or claims["dmax"] < 0):
                return None
            check_scope(claims["scope"])
            return claims
        except (ValueError, TypeError, binascii.Error, UnicodeDecodeError, json.JSONDecodeError):
            return None

    def provision(self, policy, agent) -> Credential:
        return Credential(agent, bearer=self._token({"sub": policy.principal, "scope": policy.scope(),
                                                     "exp": self.clock() + policy.ttl_s * 1000,
                                                     "dmax": policy.delegation.max_depth}))

    def delegate(self, parent, child_scope, child) -> Credential:
        try:
            check_scope(child_scope)
        except ValueError:
            raise DelegationError("E_PARSE") from None
        claims = self._claims(parent.bearer)
        if claims is None or self.clock() >= claims["exp"]:
            raise DelegationError("E_BEARER")
        if claims["dmax"] == 0:
            raise DelegationError("E_DEPTH")
        if not scope_narrower(child_scope, claims["scope"]):
            raise DelegationError("E_WIDEN")
        return Credential(child, bearer=self._token(claims | {"scope": child_scope, "dmax": claims["dmax"] - 1}))

    def _reason(self, req, now_ms) -> str:
        claims = self._claims(req.get("bearer", b""))
        if claims is None or now_ms >= claims["exp"]:
            return "E_BEARER"
        return match(claims["scope"], req["call"]) or "OK"
