"""Grant and request formats (SPEC §4.3, §4.4): strict shape checks."""
import secrets
from dataclasses import dataclass

from .constraints import check_constraint

MAX_REQUEST = 64 * 1024
MAX_CHAIN = 5


@dataclass(frozen=True)
class TrustedIssuer:
    pk: bytes
    k_root: bytes = b""  # macaroon mode only


def new_gid() -> bytes:
    return secrets.token_bytes(16)


def _need(ok) -> None:
    if not ok:
        raise ValueError("malformed request")


def _keys(o, *names) -> None:
    _need(type(o) is dict and o.keys() == set(names))


def _uint(*xs) -> None:
    _need(all(type(x) is int and x >= 0 for x in xs))


def _text(*xs) -> None:
    _need(all(type(x) is str for x in xs))


def _bytes(x, n=None) -> None:
    _need(type(x) is bytes and n in (None, len(x)))


def _no_null(o) -> bool:
    """null is legal only as a root's par."""
    return o is not None and all(map(_no_null, o.values() if type(o) is dict else o if type(o) is list else ()))


def check_call(call) -> None:
    _keys(call, "tool", "op", "res", "args")
    _text(call["tool"], call["op"], call["res"])
    _need(type(call["args"]) is dict and _no_null(call["args"]))


def check_scope(scope) -> None:
    _need(type(scope) is list)
    for e in scope:
        _keys(e, "tool", "op", "res", "args")
        _text(e["tool"], e["op"])
        _need(type(e["args"]) is dict)
        for c in (e["res"], *e["args"].values()):
            check_constraint(c)


def check_grant(g, root: bool) -> None:
    """Key lengths and algorithm names are judged at D8-D9, so here pk is any bytes and alg any text."""
    _keys(g, "v", "gid", "sub", "agt", "aud", "nbf", "exp", "scope", "dmax", "par", "task", *(["kid"] if root else []))
    _need(type(g["v"]) is int and g["v"] == 1)
    _bytes(g["gid"], 16)
    _text(g["sub"], g["aud"], g["task"])
    _keys(g["agt"], "id", "alg", "pk")
    _text(g["agt"]["id"], g["agt"]["alg"])
    _bytes(g["agt"]["pk"])
    _uint(g["nbf"], g["exp"], g["dmax"])
    check_scope(g["scope"])
    if root:
        _bytes(g["kid"], 8)
        _need(g["par"] is None)
    else:
        _bytes(g["par"], 16)


def check_request(req) -> dict:
    """Return req if it has exactly the SPEC §4.4 shape, else ValueError. Chain length is D1's E_SIZE check.

    `bearer` is the one optional field: the C2/C3 credential, so that every condition parses the same map.
    """
    _keys(req, "v", "rid", "ts", "aud", "call", "chain", "pop", *(["bearer"] if type(req) is dict and "bearer" in req else []))
    _bytes(req.get("bearer", b""))
    _need(type(req["v"]) is int and req["v"] == 1)
    _bytes(req["rid"], 16)
    _uint(req["ts"])
    _text(req["aud"])
    check_call(req["call"])
    _need(type(req["chain"]) is list)
    for i, link in enumerate(req["chain"]):
        _keys(link, "g", "auth")
        check_grant(link["g"], root=i == 0)
        _bytes(link["auth"])
    _bytes(req["pop"])
    return req
