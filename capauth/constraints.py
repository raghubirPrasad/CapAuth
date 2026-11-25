"""Typed constraints and the conservative subset relation (SPEC §5).

A constraint is {} (any) or a map with one key: eq, in, range, prefix or maxlen.
"""
from .tools.registry import schema_error


def norm(path: str) -> str | None:
    """Canonical absolute path, or None. Exactly one trailing slash is dropped; '/' stays '/'."""
    if type(path) is not str or not path.startswith("/") or len(path) > 255 or "\\" in path or "\0" in path:
        return None
    if path == "/":
        return path
    path = path.removesuffix("/")
    return None if any(part in ("", ".", "..") for part in path.split("/")[1:]) else path


def _under(path: str | None, prefix: str) -> bool:
    return path is not None and (path + "/").startswith(prefix)


def check_constraint(c) -> None:
    """ValueError unless c is well formed."""
    def need(ok):
        if not ok:
            raise ValueError("bad constraint")

    need(type(c) is dict and len(c) <= 1)
    for kind, x in c.items():
        if kind == "eq":
            need(type(x) in (int, str))
        elif kind == "in":
            need(type(x) is list and x and all(type(v) in (int, str) for v in x))
        elif kind == "range":
            need(type(x) is list and len(x) == 2 and all(type(v) is int for v in x) and x[0] <= x[1])
        elif kind == "prefix":
            need(type(x) is str and x.endswith("/") and norm(x) is not None)
        elif kind == "maxlen":
            need(type(x) is int and x >= 0)
        else:
            need(False)


def sat(v, c: dict) -> bool:
    if not c:
        return True
    (kind, x), = c.items()
    if kind == "eq":
        return type(v) is type(x) and v == x
    if kind == "in":
        return any(type(v) is type(a) and v == a for a in x)
    if kind == "range":
        return type(v) is int and x[0] <= v <= x[1]
    if kind == "prefix":
        return _under(norm(v), x)
    return kind == "maxlen" and type(v) is str and len(v) <= x


def narrower(c: dict, p: dict) -> bool:
    """c ⊑ p (SPEC §5.3). Sound, not complete; False for every pair not listed."""
    if not p:
        return True
    if not c:
        return False
    (kind, x), = c.items()
    (pkind, y), = p.items()
    if kind == "eq":
        return sat(x, p)
    if kind == "in":
        return all(sat(a, p) for a in x)
    if kind != pkind:
        # A one-value range is narrower than eq/in of that value; needed for transitivity (P2).
        return kind == "range" and x[0] == x[1] and pkind in ("eq", "in") and sat(x[0], p)
    if kind == "range":
        return y[0] <= x[0] and x[1] <= y[1]
    if kind == "prefix":
        return x.startswith(y)
    return kind == "maxlen" and x <= y


def entry_narrower(c: dict, p: dict) -> bool:
    return (c["tool"] == p["tool"] and c["op"] == p["op"] and narrower(c["res"], p["res"])
            and all(narrower(c["args"].get(name, {}), pc) for name, pc in p["args"].items()))


def scope_narrower(child: list, parent: list) -> bool:
    return all(any(entry_narrower(c, p) for p in parent) for c in child)


def match(scope: list, call: dict) -> str | None:
    """None if the call is in scope, else the reason code of the furthest-progressing entry (D6)."""
    if err := schema_error(call):
        return err
    reason = "E_TOOL"
    entries = [e for e in scope if e["tool"] == call["tool"]]
    if entries:
        reason = "E_OP"
        entries = [e for e in entries if e["op"] == call["op"]]
    if entries:
        reason = "E_RES"
        entries = [e for e in entries if sat(call["res"], e["res"])]
    if entries:
        reason = "E_ARG"
        args = call["args"]
        entries = [e for e in entries if all(not c or n in args and sat(args[n], c) for n, c in e["args"].items())]
    return None if entries else reason
