"""Delegation: Eq. 4′ (SPEC §7), shared by the broker's D5 and by the runtime library that mints children."""
from .chains import MODES
from .constraints import scope_narrower
from .grant import check_scope, new_gid


class DelegationError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def attenuates(child: dict, parent: dict) -> bool:
    return (scope_narrower(child["scope"], parent["scope"]) and child["nbf"] >= parent["nbf"] and child["exp"] <= parent["exp"]
            and child["dmax"] <= parent["dmax"] - 1 and child["sub"] == parent["sub"] and child["aud"] == parent["aud"]
            and child["par"] == parent["gid"])


def chain_error(grants: list[dict]) -> str | None:
    """D5 in three passes, so each defect has one reason code."""
    hops = list(zip(grants, grants[1:]))
    if any(c["par"] != p["gid"] for p, c in hops):
        return "E_CHAIN_LINK"
    if len(hops) > grants[0]["dmax"]:
        return "E_DEPTH"
    if not all(attenuates(c, p) for p, c in hops):
        return "E_WIDEN"
    return None


def delegate(chain: list[dict], holder_sk, scope: list[dict], child) -> list[dict]:
    """Extend a chain for `child` (AgentKeys); DelegationError rather than minting a widening."""
    try:
        check_scope(scope)
    except ValueError:
        raise DelegationError("E_PARSE") from None
    parent = chain[-1]["g"]
    if child.alg != parent["agt"]["alg"]:
        raise DelegationError("E_ALG")
    g = {k: v for k, v in parent.items() if k != "kid"} | {
        "gid": new_gid(), "agt": {"id": child.id, "alg": child.alg, "pk": child.pk}, "scope": scope,
        "dmax": max(parent["dmax"] - 1, 0), "par": parent["gid"]}
    if code := chain_error([*(link["g"] for link in chain), g]):
        raise DelegationError(code)
    return MODES[child.alg].mint_hop(chain, holder_sk, g)
