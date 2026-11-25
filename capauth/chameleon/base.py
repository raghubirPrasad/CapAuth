"""Ateniese-de Medeiros chameleon hash with hash-derived anchors (SPEC §6.4).

A group module provides: q, width, order (scalar byte order), gexp(k), commit(y, e, s), F(element), valid_pk(y).
"""
import hashlib
import hmac
import secrets

from ..encoding import ANCHOR, E, hash_q


def digest(msg: bytes) -> bytes:
    return hashlib.sha512(msg).digest()


def keygen(G) -> tuple[int, bytes]:
    x = 1 + secrets.randbelow(G.q - 1)
    return x, G.gexp(x)


def anchor(G, grant: dict) -> int:
    return hash_q(G.q, ANCHOR, grant["gid"], grant["agt"]["pk"])


def challenge(G, m: bytes, r: int) -> int:
    return hash_q(G.q, E, m, r)


def decode(G, opening: bytes) -> tuple[int, int] | None:
    """(r, s) in the single canonical form; s = 0 and unreduced scalars are malleable or unusable."""
    if len(opening) != 2 * G.width:
        return None
    r, s = (int.from_bytes(b, G.order) for b in (opening[:G.width], opening[G.width:]))
    return (r, s) if r < G.q and 0 < s < G.q else None


def _open_with_k(G, x: int, C: int, m: bytes, k: int) -> bytes:
    """Two openings with the same k reveal x: only open_ and the fixed test vectors may call this."""
    r = (C + G.F(G.gexp(k))) % G.q
    s = (k - challenge(G, m, r) * x) % G.q
    return r.to_bytes(G.width, G.order) + s.to_bytes(G.width, G.order)


def open_(G, x: int, C: int, m: bytes) -> bytes:
    return _open_with_k(G, x, C, m, 1 + secrets.randbelow(G.q - 1))


def check(G, y: bytes, C: int, m: bytes, opening: bytes) -> bool:
    """CH_y(m, r, s) = C. y must already have passed G.valid_pk."""
    rs = decode(G, opening)
    if rs is None:
        return False
    r, s = rs
    try:
        got = (r - G.F(G.commit(y, challenge(G, m, r), s))) % G.q
    except RuntimeError:  # libsodium refuses a zero scalar and a multiple that is the identity
        return False
    return hmac.compare_digest(got.to_bytes(G.width, G.order), C.to_bytes(G.width, G.order))
