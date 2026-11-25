"""Ed25519 signature chains (SPEC §6.2, §6.3)."""
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from ..chameleon import ec
from ..encoding import GRANT, REQ, ROOT, enc


def verify(pk: bytes, sig: bytes, msg: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(pk).verify(sig, msg)
        return True
    except (InvalidSignature, ValueError):
        return False


class SignedRoot:
    """Root grants are issuer-signed with Ed25519 in every mode except macaroon."""

    def mint_root(self, issuer_sk: Ed25519PrivateKey, k_root: bytes, g: dict) -> list[dict]:
        return [{"g": g, "auth": issuer_sk.sign(ROOT + enc(g))}]

    def verify_root(self, chain, issuer) -> bool:
        return verify(issuer.pk, chain[0]["auth"], ROOT + enc(chain[0]["g"]))


class Ed25519Mode(SignedRoot):
    alg = "ed25519"
    # The cryptography library loads off-curve and small-order keys, and an identity key verifies a
    # fixed string for every message, so keys get the same point check as ch-ec.
    valid_pk = staticmethod(ec.valid_pk)

    def keygen(self) -> tuple[Ed25519PrivateKey, bytes]:
        sk = Ed25519PrivateKey.generate()
        return sk, sk.public_key().public_bytes_raw()

    def mint_hop(self, chain, sk, child) -> list[dict]:
        return [*chain, {"g": child, "auth": sk.sign(GRANT + enc(child))}]

    def verify_hops(self, chain, issuer) -> bool:
        return all(verify(parent["g"]["agt"]["pk"], hop["auth"], GRANT + enc(hop["g"]))
                   for parent, hop in zip(chain, chain[1:]))

    def pop(self, sk, leaf, body) -> bytes:
        return sk.sign(REQ + enc(body))

    def verify_pop(self, leaf, body, pop) -> bool:
        return verify(leaf["agt"]["pk"], pop, REQ + enc(body))
