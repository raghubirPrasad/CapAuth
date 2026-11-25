import random

import cbor2
import pytest

from capauth.encoding import E, dec, enc, hash_q


def test_key_order_does_not_change_bytes():
    items = [("b", 1), ("aa", [b"x", None]), ("a", {"z": "é", "y": 2})]
    expected = enc(dict(items))
    for _ in range(20):
        random.shuffle(items)
        assert enc(dict(items)) == expected


def test_canonical_mode_equals_rfc8949_for_text_keys():
    # cbor2's canonical mode is length-first (RFC 7049); with text keys that equals §4.2.1 bytewise order.
    keys = ["", "a", "z", "aa", "b" * 23, "b" * 24, "a" * 24, "c" * 255, "c" * 256]
    assert list(cbor2.loads(enc({k: 0 for k in keys}))) == sorted(keys, key=enc)


def test_round_trip():
    obj = {"a": [1, -1, b"\x00", "t", None], "b": {}, "c": 2**63 - 1}
    assert dec(enc(obj)) == obj


@pytest.mark.parametrize("hexa", [
    "1801",              # non-minimal int
    "a2616101616102",    # duplicate key
    "9f01ff", "bf616101ff",  # indefinite length
    "0000",              # trailing bytes
    "f93c00", "fb3ff0000000000000",  # floats
    "f5", "f4", "f7",    # bool, undefined
    "c11a514b67b0", "c24101", "d8236161", "d81c80", "d90102820102", "d9d9f700",  # tags
    "a10102", "a1410102",  # non-text keys
    "a2616201616101",    # keys out of order
    "61ff",              # bad UTF-8
    "81" * 50 + "00",    # too deep
    "1b8000000000000000",  # int outside 64-bit signed
    "",
])
def test_dec_rejects(hexa):
    with pytest.raises(ValueError):
        dec(bytes.fromhex(hexa))


def test_hash_q_is_unambiguous_and_in_range():
    q = 2**61 - 1
    assert hash_q(q, E, b"ab", b"c") != hash_q(q, E, b"a", b"bc")
    assert hash_q(q, E, b"", 0) == hash_q(q, E, b"", b"\x00")
    assert 0 <= hash_q(q, E, 12345) < q
