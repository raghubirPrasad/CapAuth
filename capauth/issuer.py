"""Trusted issuer: mints root grants (SPEC §6.2) and keeps the revocation list."""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .chains import MODES
from .grant import TrustedIssuer, check_scope, new_gid
from .keys import kid_of


class Issuer:
    def __init__(self, sk: Ed25519PrivateKey, k_root: bytes = b""):
        self._sk, self._k_root = sk, k_root
        self.pk = sk.public_key().public_bytes_raw()
        self.kid = kid_of(self.pk)
        self.revoked: set[bytes] = set()

    def trust(self) -> dict[bytes, TrustedIssuer]:
        """What a broker pins: public key (and, for macaroon mode only, the shared root key)."""
        return {self.kid: TrustedIssuer(self.pk, self._k_root)}

    def issue(self, agent, scope: list[dict], *, sub: str, aud: str, nbf: int, exp: int, dmax: int, task: str) -> list[dict]:
        check_scope(scope)
        g = {"v": 1, "gid": new_gid(), "kid": self.kid, "sub": sub, "agt": {"id": agent.id, "alg": agent.alg, "pk": agent.pk},
             "aud": aud, "nbf": nbf, "exp": exp, "scope": scope, "dmax": dmax, "par": None, "task": task}
        return MODES[agent.alg].mint_root(self._sk, self._k_root, g)

    def revoke(self, gid: bytes) -> None:
        self.revoked.add(gid)
