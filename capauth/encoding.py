"""Deterministic CBOR and domain-separated hashing to scalars (SPEC §6.1)."""
import hashlib

import cbor2

ROOT = b"capauth/root/v1"
GRANT = b"capauth/grant/v1"
REQ = b"capauth/req/v1"
ANCHOR = b"capauth/anchor/v1"
E = b"capauth/e/v1"
F = b"capauth/F/v1"
MAC = b"capauth/mac/v1"
MAC_ROOT = b"capauth/mac-root/v1"
MAC_HOP = b"capauth/mac-hop/v1"
REVOCATION = b"capauth/rev/v1"


def enc(obj) -> bytes:
    """cbor2's canonical mode; with text-only map keys it coincides with RFC 8949 §4.2.1."""
    return cbor2.dumps(obj, canonical=True)


def _refuse_tag(*_):
    raise ValueError("CBOR tags are not allowed")


# Overriding the built-in tags stops side effects (regex compilation, cycles) before the type walk below.
_TAGS = dict.fromkeys((0, 1, 2, 3, 4, 5, 25, 28, 29, 30, 35, 36, 37, 43000, 100, 256, 258, 260, 261, 1004, 55799), _refuse_tag)


def _walk(o):
    t = type(o)
    if t is dict:
        for k, v in o.items():
            if type(k) is not str:
                raise ValueError("map keys must be text")
            _walk(v)
    elif t is list:
        for v in o:
            _walk(v)
    elif t is int:
        if not -(2**63) <= o < 2**63:
            raise ValueError("integer out of range")
    elif t not in (str, bytes, type(None)):
        raise ValueError(f"type {t.__name__} is not allowed")


def dec(data: bytes):
    """Decode bytes that must already be in the one deterministic encoding; ValueError otherwise."""
    try:
        obj = cbor2.loads(data, max_depth=16, allow_indefinite=False, allow_duplicate_keys=False,
                          strict_hashable_types=True, semantic_decoders=_TAGS)
        _walk(obj)
        canonical = enc(obj)
    except Exception as exc:
        raise ValueError("not deterministic CBOR") from exc
    if canonical != data:
        raise ValueError("not deterministic CBOR")
    return obj


def _scalar_input(x) -> bytes:
    return x if isinstance(x, bytes) else x.to_bytes((x.bit_length() + 7) // 8 or 1, "big")


def hash_q(q: int, tag: bytes, *xs) -> int:
    h = hashlib.shake_256(tag)
    for x in map(_scalar_input, xs):
        h.update(len(x).to_bytes(4, "big") + x)
    return int.from_bytes(h.digest((q.bit_length() + 7) // 8 + 16), "big") % q
