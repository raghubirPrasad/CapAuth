import secrets

import pytest

from capauth.chameleon import base, dl, ec

GROUPS = [ec, dl]
IDENTITY = b"\x01" + bytes(31)
SMALL_ORDER = bytes.fromhex("26e8958fc2b227b045c3f489f2ef98f0d5dfac05d3c63339b13802886d53fc05")


@pytest.fixture(params=GROUPS, ids=["ch-ec", "ch-dl"])
def G(request):
    return request.param


def opened(G, msg=b"m"):
    x, y = base.keygen(G)
    C = base.anchor(G, {"gid": bytes(16), "agt": {"pk": y}})
    return x, y, C, base.open_(G, x, C, base.digest(msg))


def test_many_openings_of_one_anchor_all_verify(G):
    x, y, C, _ = opened(G)
    for msg in (b"a", b"b", b"c"):
        op = base.open_(G, x, C, base.digest(msg))
        assert base.check(G, y, C, base.digest(msg), op)


def test_tampered_message_anchor_or_key_fails(G):
    x, y, C, op = opened(G)
    m = base.digest(b"m")
    assert base.check(G, y, C, m, op)
    assert not base.check(G, y, C, base.digest(b"m2"), op)
    assert not base.check(G, y, (C + 1) % G.q, m, op)
    assert not base.check(G, base.keygen(G)[1], C, m, op)
    for i in (0, G.width - 1, G.width, 2 * G.width - 1):
        bad = bytearray(op)
        bad[i] ^= 1
        assert not base.check(G, y, C, m, bytes(bad))


def test_random_opening_fails(G):
    _, y, C, _ = opened(G)
    for _ in range(5):
        rs = b"".join(secrets.randbelow(G.q).to_bytes(G.width, G.order) for _ in "rs")
        assert not base.check(G, y, C, base.digest(b"m"), rs)


def test_non_canonical_openings_are_rejected_not_raised(G):
    _, y, C, op = opened(G)
    m, w = base.digest(b"m"), G.width
    r, s = op[:w], op[w:]
    S = int.from_bytes(s, G.order)
    cases = [b"", op[:-1], op + b"\0", bytes(2 * w), r + bytes(w), b"\xff" * (2 * w)]
    for n in (S + G.q, S | 1 << 8 * w - 1):
        if n < 1 << 8 * w and n != S:
            cases.append(r + n.to_bytes(w, G.order))
    for bad in cases:
        assert base.check(G, y, C, m, bad) is False


def test_same_nonce_would_leak_x(G):
    """Why k must be fresh: the algebra the property tests rely on, stated as a test."""
    x, y = base.keygen(G)
    C, k = 7, 12345
    m1, m2 = base.digest(b"1"), base.digest(b"2")
    (r1, s1), (r2, s2) = (base.decode(G, base._open_with_k(G, x, C, m, k)) for m in (m1, m2))
    e1, e2 = base.challenge(G, m1, r1), base.challenge(G, m2, r2)
    assert (s1 - s2) * pow(e2 - e1, -1, G.q) % G.q == x


def test_open_uses_fresh_nonces(G):
    x, _, C, op = opened(G)
    assert base.open_(G, x, C, base.digest(b"m")) != op


@pytest.mark.parametrize("bad", [b"", IDENTITY, SMALL_ORDER, b"\xff" * 32, bytes(32), bytes(31), bytes(33)])
def test_ec_invalid_public_keys(bad):
    assert ec.valid_pk(bad) is False


def test_ec_rejects_point_outside_prime_order_subgroup():
    from nacl.bindings import crypto_core_ed25519_add
    mixed = crypto_core_ed25519_add(ec.gexp(5), SMALL_ORDER)
    assert ec.valid_pk(ec.gexp(5)) and ec.valid_pk(mixed) is False


def test_dl_parameters_and_invalid_public_keys():
    assert dl.p.bit_length() == 2048 and pow(4, dl.q, dl.p) == 1 and pow(2, dl.p - 1, dl.p) == 1 and pow(2, dl.q - 1, dl.q) == 1
    good = dl.gexp(5)
    assert dl.valid_pk(good)
    non_residue = (dl.p - int.from_bytes(good, "big")).to_bytes(256, "big")  # -y is outside the order-q subgroup
    for bad in (b"", good[1:], b"\0" + good, *(n.to_bytes(256, "big") for n in (0, 1, dl.p - 1, dl.p, 2**2048 - 1)), non_residue):
        assert dl.valid_pk(bad) is False


def test_anchor_binds_gid_and_key(G):
    _, y = base.keygen(G)
    a = base.anchor(G, {"gid": bytes(16), "agt": {"pk": y}})
    assert a != base.anchor(G, {"gid": b"\1" + bytes(15), "agt": {"pk": y}})
    assert a != base.anchor(G, {"gid": bytes(16), "agt": {"pk": base.keygen(G)[1]}})
