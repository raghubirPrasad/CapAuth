"""ch-dl: order-q subgroup of the RFC 3526 2048-bit MODP group 14, g = 4 (SPEC §6.4.2)."""
import os

if os.environ.get("CAPAUTH_GMPY2") == "1":
    from gmpy2 import powmod

    BACKEND = "gmpy2"
else:
    powmod, BACKEND = pow, "python"

p = int(
    "FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74"
    "020BBEA63B139B22514A08798E3404DDEF9519B3CD3A431B302B0A6DF25F1437"
    "4FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
    "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF05"
    "98DA48361C55D39A69163FA8FD24CF5F83655D23DCA3AD961C62F356208552BB"
    "9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
    "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF695581718"
    "3995497CEA956AE515D2261898FA051015728E5A8AACAA68FFFFFFFFFFFFFFFF",
    16,
)
q = (p - 1) // 2
width, order = 256, "big"
if pow(4, q, p) != 1:
    raise ImportError("wrong group parameters")


def gexp(k: int) -> bytes:
    return int(powmod(4, k, p)).to_bytes(256, "big")


def commit(y: bytes, e: int, s: int) -> bytes:
    return int(powmod(int.from_bytes(y, "big"), e, p) * powmod(4, s, p) % p).to_bytes(256, "big")


def F(element: bytes) -> int:
    return int.from_bytes(element, "big") % q


def valid_pk(y: bytes) -> bool:
    n = int.from_bytes(y, "big")
    return len(y) == 256 and 1 < n < p - 1 and powmod(n, q, p) == 1
