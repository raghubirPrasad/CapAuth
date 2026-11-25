"""The committed vectors come from an independent implementation (tests/vectors/make_vectors.py)."""
import json
from pathlib import Path

import make_vectors
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capauth.chains import MODES
from capauth.chameleon import base
from capauth.encoding import GRANT, REQ, dec, enc
from capauth.grant import TrustedIssuer, check_request
from capauth.keys import kid_of

DIR = Path(__file__).parents[1] / "vectors"


@pytest.mark.parametrize("alg", sorted(MODES))
def test_committed_vectors_are_what_the_reference_script_makes(alg):
    assert json.loads((DIR / f"{alg}.json").read_text()) == {k: make_vectors.hexed(x) for k, x in make_vectors.vector(alg).items()}




def load(alg):
    unhex = lambda o: [unhex(x) for x in o] if isinstance(o, list) else bytes.fromhex(o)
    v = json.loads((DIR / f"{alg}.json").read_text())
    return {k: x if k == "alg" else unhex(x) for k, x in v.items()}


@pytest.mark.parametrize("alg", sorted(MODES))
def test_vector_verifies_and_round_trips(alg):
    v, mode = load(alg), MODES[alg]
    req = check_request(dec(v["request"]))
    assert enc(req) == v["request"]
    assert [enc(link["g"]) for link in req["chain"]] == v["grants"]
    assert kid_of(v["issuer_pk"]) == v["kid"]
    issuer = TrustedIssuer(pk=v["issuer_pk"], k_root=v["k_root"])
    assert all(mode.valid_pk(pk) for pk in v["pks"])
    assert mode.verify_root(req["chain"], issuer)
    assert mode.verify_hops(req["chain"], issuer)
    body = {k: x for k, x in req.items() if k != "pop"}
    assert enc(body) == v["req_body"]
    assert mode.verify_pop(req["chain"][-1]["g"], body, req["pop"])


def test_ed25519_vector_signatures_are_reproduced():
    v = load("ed25519")
    for i in (1, 2):
        assert Ed25519PrivateKey.from_private_bytes(v["sks"][i - 1]).sign(GRANT + v["grants"][i]) == v["auths"][i]


@pytest.mark.parametrize("alg", ["ch-ec", "ch-dl"])
def test_chameleon_openings_are_reproduced(alg):
    v, G = load(alg), MODES[alg].group
    xs, ks = ([int.from_bytes(b, G.order) for b in v[name]] for name in ("sks", "nonces"))
    assert [G.gexp(x) for x in xs] == v["pks"]
    msgs = [GRANT + v["grants"][1], GRANT + v["grants"][2], REQ + v["req_body"]]
    for i, (msg, want) in enumerate(zip(msgs, [*v["auths"][1:], v["pop"]])):
        C = base.anchor(G, dec(v["grants"][i]))
        assert C.to_bytes(G.width, G.order) == v["anchors"][i]
        assert base._open_with_k(G, xs[i], C, base.digest(msg), ks[i]) == want


def test_macaroon_tags_are_reproduced():
    v, mode = load("macaroon"), MODES["macaroon"]
    chain = [{"g": dec(g), "auth": b""} for g in v["grants"]]
    assert mode.tag(chain, v["k_root"]) == v["tags"][-1] == v["auths"][-1]
