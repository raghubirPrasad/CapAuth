import copy

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capauth.chains import MODES
from capauth.delegate import DelegationError, chain_error, delegate
from capauth.grant import TrustedIssuer
from capauth.issuer import Issuer
from capauth.keys import AgentKeys, init_secrets, load_issuer_key, load_secret

SCOPE = [{"tool": "files", "op": "read", "res": {"prefix": "/docs/project-a/"}, "args": {"max_bytes": {"range": [1, 100]}}}]
HOLDER_BOUND = ["ed25519", "ch-ec", "ch-dl"]


def agent(alg, name="a"):
    sk, pk = MODES[alg].keygen()
    return AgentKeys(name, alg, pk, sk)


def build(alg, hops=2):
    issuer = Issuer(Ed25519PrivateKey.generate(), b"k" * 32)
    agents = [agent(alg, f"a{i}") for i in range(hops + 1)]
    chain = issuer.issue(agents[0], SCOPE, sub="alice", aud="b", nbf=0, exp=100, dmax=hops, task="T")
    for parent, child in zip(agents, agents[1:]):
        chain = delegate(chain, parent.sk, SCOPE, child)
    return issuer, agents, chain


def valid(alg, issuer, chain):
    trusted = issuer.trust()[issuer.kid]
    return MODES[alg].verify_root(chain, trusted) and MODES[alg].verify_hops(chain, trusted)


@pytest.mark.parametrize("alg", sorted(MODES))
def test_valid_chain(alg):
    issuer, agents, chain = build(alg)
    assert valid(alg, issuer, chain) and chain_error([link["g"] for link in chain]) is None
    assert not valid(alg, Issuer(Ed25519PrivateKey.generate(), b"z" * 32), chain)
    body = {"x": 1}
    pop = MODES[alg].pop(agents[-1].sk, chain[-1]["g"], body)
    assert MODES[alg].verify_pop(chain[-1]["g"], body, pop)


@pytest.mark.parametrize("alg", sorted(MODES))
@pytest.mark.parametrize("i", [0, 1, 2])
def test_any_edited_grant_is_rejected(alg, i):
    issuer, _, chain = build(alg)
    bad = copy.deepcopy(chain)
    bad[i]["g"]["task"] = "T2"
    assert not valid(alg, issuer, bad)


@pytest.mark.parametrize("alg", sorted(MODES))
@pytest.mark.parametrize("i", [0, 1, 2])
@pytest.mark.parametrize("auth", [b"", b"\0" * 64, b"\xff" * 512, b"x"])
def test_replaced_auth_is_rejected(alg, i, auth):
    issuer, _, chain = build(alg)
    if chain[i]["auth"] == auth:
        pytest.skip("macaroon links before the leaf carry an empty auth")
    chain[i] = chain[i] | {"auth": auth}
    assert valid(alg, issuer, chain) is False


@pytest.mark.parametrize("alg", sorted(MODES))
def test_child_signed_by_non_holder(alg):
    issuer, agents, chain = build(alg, hops=1)
    intruder = agent(alg, "intruder")
    if alg == "macaroon":
        forged = MODES[alg].mint_hop([chain[0] | {"auth": b"r" * 32}], None, chain[1]["g"])
    else:
        forged = MODES[alg].mint_hop(chain[:1], intruder.sk, chain[1]["g"])
    assert valid(alg, issuer, chain) and not valid(alg, issuer, forged)


@pytest.mark.parametrize("alg", sorted(MODES))
def test_swapped_parent_and_truncated_chain(alg):
    issuer, agents, chain = build(alg)
    other = build(alg)[2]
    assert not valid(alg, issuer, [other[0], *chain[1:]])
    assert chain_error([other[0]["g"], *(link["g"] for link in chain[1:])]) == "E_CHAIN_LINK"
    # dropping the leaf must not restore the parent's authority to the leaf holder
    shorter = chain[:-1]
    if alg == "macaroon":
        assert not valid(alg, issuer, shorter)
    else:
        assert not MODES[alg].verify_pop(shorter[-1]["g"], {}, MODES[alg].pop(agents[-1].sk, shorter[-1]["g"], {}))


@pytest.mark.parametrize("alg", HOLDER_BOUND)
def test_pop_is_bound_to_key_and_body(alg):
    _, agents, chain = build(alg, hops=0)
    g = chain[0]["g"]
    pop = MODES[alg].pop(agents[0].sk, g, {"x": 1})
    assert not MODES[alg].verify_pop(g, {"x": 2}, pop)
    assert not MODES[alg].verify_pop(g, {"x": 1}, MODES[alg].pop(agent(alg).sk, g, {"x": 1}))
    assert not MODES[alg].verify_pop(g, {"x": 1}, b"")


@pytest.mark.parametrize("alg", HOLDER_BOUND)
def test_hop_and_request_domains_are_separate(alg):
    issuer, agents, chain = build(alg, hops=1)
    pop_over_grant = MODES[alg].pop(agents[0].sk, chain[0]["g"], chain[1]["g"])
    assert not valid(alg, issuer, [chain[0], chain[1] | {"auth": pop_over_grant}])


def test_all_modes_reject_the_same_weak_keys():
    weak = [b"", bytes(32), b"\x01" + bytes(31), b"\xff" * 32, bytes(256), b"\xff" * 256,
            bytes.fromhex("26e8958fc2b227b045c3f489f2ef98f0d5dfac05d3c63339b13802886d53fc05")]  # the last one has order 8
    for alg in HOLDER_BOUND:
        assert not any(MODES[alg].valid_pk(pk) for pk in weak)


@pytest.mark.parametrize("change,code", [
    (dict(dmax=0), "E_DEPTH"),
    (dict(scope=[]), "E_WIDEN"),
])
def test_delegate_refuses(change, code):
    issuer = Issuer(Ed25519PrivateKey.generate())
    a, b = agent("ed25519"), agent("ed25519", "b")
    chain = issuer.issue(a, change.get("scope", SCOPE), sub="s", aud="b", nbf=0, exp=9, dmax=change.get("dmax", 1), task="T")
    with pytest.raises(DelegationError) as e:
        delegate(chain, a.sk, SCOPE, b)
    assert e.value.code == code


def test_delegate_refuses_a_mixed_mode_child():
    _, agents, chain = build("ed25519", hops=1)
    with pytest.raises(DelegationError, match="E_ALG"):
        delegate(chain[:1], agents[0].sk, SCOPE, agent("ch-ec"))


def test_chain_error_codes():
    def edit(i, **kw):
        _, _, chain = build("ed25519")
        grants = [link["g"] for link in chain]
        grants[i] = grants[i] | kw
        return chain_error(grants)

    assert edit(1, par=b"0" * 16) == "E_CHAIN_LINK"
    assert edit(0, dmax=1) == "E_DEPTH" and edit(1, dmax=0) == "E_WIDEN"
    for kw in (dict(exp=101), dict(sub="mallory"), dict(aud="other"), dict(dmax=2), dict(scope=[SCOPE[0] | {"args": {}}])):
        assert edit(1, **kw) == "E_WIDEN"
    _, _, chain = build("ed25519")
    g = [link["g"] | {"nbf": 5} for link in chain]
    g[1]["nbf"] = 4
    assert chain_error(g) == "E_WIDEN"


def test_macaroon_mode_refuses_an_empty_root_key():
    chain = MODES["macaroon"].mint_root(None, b"", build("macaroon")[2][0]["g"])
    assert not MODES["macaroon"].verify_root(chain, TrustedIssuer(pk=b""))


def test_secrets_are_private_and_never_overwritten(tmp_path):
    d = tmp_path / "secrets"
    assert len(init_secrets(d)) == 5 and init_secrets(d) == []
    assert all(p.stat().st_mode & 0o777 == 0o600 for p in d.iterdir())
    assert len(list(d.iterdir())) == 5  # no temporary file left behind
    (d / "ba.key").unlink()
    assert init_secrets(d) == ["ba.key"]
    assert load_issuer_key(d).private_bytes_raw() == load_secret("issuer.key", d)
    assert "sk=" not in repr(agent("ed25519"))
