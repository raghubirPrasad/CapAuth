# Target: tests/unit/test_encoding_extra.py (new file; DECISIONS D05). Alternative: append the strings below to the
# list of test_dec_rejects in tests/unit/test_encoding.py and put test_int64_bounds_are_accepted next to test_round_trip.
import pytest

from capauth.encoding import dec, enc


@pytest.mark.parametrize("hexa", [
    "3b8000000000000000",  # -2**63 - 1: int below 64-bit signed
    "c34101", "c249010000000000000000",  # tag 3 (negative bignum); 2**64 as a tag-2 bignum
    "c601", "d903e801",  # tags 6 and 1000, which are not in the override list
    "a16161f5", "81f93c00",  # bool inside a map, float inside an array
    "780161",  # non-minimal length prefix
])
def test_dec_rejects_more(hexa):
    with pytest.raises(ValueError):
        dec(bytes.fromhex(hexa))


def test_int64_bounds_are_accepted():
    assert dec(enc([-(2**63), 2**63 - 1])) == [-(2**63), 2**63 - 1]
