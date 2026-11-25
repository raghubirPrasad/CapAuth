"""ch-ec: prime-order subgroup of edwards25519 through libsodium (SPEC §6.4.1)."""
from nacl.bindings import (
    crypto_core_ed25519_add,
    crypto_core_ed25519_is_valid_point,
    crypto_scalarmult_ed25519_base_noclamp,
    crypto_scalarmult_ed25519_noclamp,
)

from ..encoding import F as F_TAG
from ..encoding import hash_q

q = 2**252 + 27742317777372353535851937790883648493
width, order = 32, "little"


def _b(n: int) -> bytes:
    return n.to_bytes(32, "little")


def gexp(k: int) -> bytes:
    return crypto_scalarmult_ed25519_base_noclamp(_b(k))


def commit(y: bytes, e: int, s: int) -> bytes:
    return crypto_core_ed25519_add(crypto_scalarmult_ed25519_noclamp(_b(e), y), gexp(s))


def F(point: bytes) -> int:
    return hash_q(q, F_TAG, point)


def valid_pk(y: bytes) -> bool:
    """Canonical, on the curve, in the prime-order subgroup and not of small order (so not the identity)."""
    return len(y) == 32 and crypto_core_ed25519_is_valid_point(y)


# Older libsodium builds accept points of order 2q, which makes y^e depend on the parity of e.
if valid_pk(crypto_core_ed25519_add(gexp(1), b"\xec" + b"\xff" * 30 + b"\x7f")):
    raise ImportError("libsodium accepts points outside the prime-order subgroup; 1.0.22 or later is needed")
