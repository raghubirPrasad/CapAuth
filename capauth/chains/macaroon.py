"""HMAC caveat chains (SPEC §6.5): E3 and E6 only, no holder binding.

Only the leaf tag travels. If parent tags travelled too, a holder could drop its own link and
regain the parent's full scope, which would remove attenuation and not just holder binding.
"""
import hmac

from ..encoding import MAC_HOP, MAC_ROOT, enc


class MacaroonMode:
    alg = "macaroon"

    def keygen(self) -> tuple[None, bytes]:
        return None, b""

    def valid_pk(self, pk: bytes) -> bool:
        return pk == b""

    def tag(self, chain, k_root: bytes) -> bytes:
        tag = hmac.digest(k_root, MAC_ROOT + enc(chain[0]["g"]), "sha256")
        for hop in chain[1:]:
            tag = hmac.digest(tag, MAC_HOP + enc(hop["g"]), "sha256")
        return tag

    def mint_root(self, issuer_sk, k_root: bytes, g: dict) -> list[dict]:
        return [{"g": g, "auth": self.tag([{"g": g}], k_root)}]

    def mint_hop(self, chain, sk, child) -> list[dict]:
        tag = hmac.digest(chain[-1]["auth"], MAC_HOP + enc(child), "sha256")
        return [*({"g": link["g"], "auth": b""} for link in chain), {"g": child, "auth": tag}]

    def _tags_valid(self, chain, issuer) -> bool:
        return bool(issuer.k_root) and all(link["auth"] == b"" for link in chain[:-1]) and hmac.compare_digest(
            chain[-1]["auth"], self.tag(chain, issuer.k_root))

    def verify_root(self, chain, issuer) -> bool:
        """A root can only be told apart from its hops when it is the leaf."""
        return len(chain) > 1 or self._tags_valid(chain, issuer)

    def verify_hops(self, chain, issuer) -> bool:
        return self._tags_valid(chain, issuer)

    def pop(self, sk, leaf, body) -> bytes:
        return b""

    def verify_pop(self, leaf, body, pop) -> bool:
        return True  # the mode has no holder key, so whatever a caller sends here proves nothing
