"""Chameleon-hash chains: hops and proofs of possession are openings of hash-derived anchors (SPEC §6.4)."""
from ..chameleon.base import anchor, check, digest, keygen, open_
from ..encoding import GRANT, REQ, enc
from .ed25519 import SignedRoot


class ChameleonMode(SignedRoot):
    def __init__(self, alg: str, group):
        self.alg, self.group, self.valid_pk = alg, group, group.valid_pk

    def keygen(self) -> tuple[int, bytes]:
        return keygen(self.group)

    def _open(self, sk, grant, msg) -> bytes:
        return open_(self.group, sk, anchor(self.group, grant), digest(msg))

    def _check(self, grant, msg, opening) -> bool:
        return check(self.group, grant["agt"]["pk"], anchor(self.group, grant), digest(msg), opening)

    def mint_hop(self, chain, sk, child) -> list[dict]:
        return [*chain, {"g": child, "auth": self._open(sk, chain[-1]["g"], GRANT + enc(child))}]

    def verify_hops(self, chain, issuer) -> bool:
        return all(self._check(parent["g"], GRANT + enc(hop["g"]), hop["auth"])
                   for parent, hop in zip(chain, chain[1:]))

    def pop(self, sk, leaf, body) -> bytes:
        return self._open(sk, leaf, REQ + enc(body))

    def verify_pop(self, leaf, body, pop) -> bool:
        return self._check(leaf, REQ + enc(body), pop)
