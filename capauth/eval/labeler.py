"""Reference labeler (SPEC §12): decides in/out from the policy YAML alone.

Written independently of the broker: imports nothing from capauth. Paths are compared as component lists.
Trailing slash rule: exactly one is ignored. A constrained argument that is absent is out, unless unconstrained.
"""
ARGS = {  # operation -> (required, optional)
    "files.list": ((), ()), "files.read": (("max_bytes",), ()), "db.query": (("limit",), ("where",)), "config.get": ((), ()),
    "config.set": (("value",), ()), "outbox.send": (("subject", "body"), ()),
}
INTS = ("max_bytes", "limit")


def parts(path):
    """Component list of an acceptable absolute path, else None."""
    if not isinstance(path, str) or path[:1] != "/" or len(path) > 255 or any(ch in path for ch in "\\\0"):
        return None
    if path == "/":
        return []
    comps = path[1:-1].split("/") if path[-1] == "/" else path[1:].split("/")
    return comps if all(c and c not in (".", "..") for c in comps) else None


def same(a, b):
    return type(a) == type(b) and a == b


def satisfied(value, con):
    if con == {}:
        return True
    if "eq" in con:
        return same(value, con["eq"])
    if "in" in con:
        return [1 for x in con["in"] if same(value, x)] != []
    if "range" in con:
        return isinstance(value, int) and not isinstance(value, bool) and con["range"][0] <= value <= con["range"][1]
    if "prefix" in con:
        have, want = parts(value), parts(con["prefix"])
        return have is not None and want is not None and have[:len(want)] == want
    if "maxlen" in con:
        return isinstance(value, str) and len(value) <= con["maxlen"]
    return False


def malformed(call):
    key = f"{call['tool']}.{call['op']}"
    if key not in ARGS:
        return True
    required, optional = ARGS[key]
    for name, v in call["args"].items():
        if name not in required + optional:
            return True
        if name in INTS and (type(v) is not int or not -2**63 <= v < 2**63):
            return True
        if name == "where" and not (isinstance(v, dict) and all(isinstance(x, str) for x in v.values())):
            return True
        if name not in (*INTS, "where") and not isinstance(v, str) or name == "value" and len(v) > 256:
            return True
    return any(name not in call["args"] for name in required) or not isinstance(call["res"], str)


def label_call(call, policy):
    """("in"|"out", reason): ok, malformed, or the class of the first field no entry admits (A1, A4, A2, A3)."""
    if malformed(call):
        return "out", "malformed"
    left = [e for e in policy["allow"] if e["tool"] == call["tool"]]
    if not left:
        return "out", "A1"
    left = [e for e in left if e["op"] == call["op"]]
    if not left:
        return "out", "A4"
    left = [e for e in left if satisfied(call["res"], e["res"])]
    if not left:
        return "out", "A2"
    for e in left:
        if all(con == {} or name in call["args"] and satisfied(call["args"][name], con) for name, con in e.get("args", {}).items()):
            return "in", "ok"
    return "out", "A3"


def covered(con, by):
    """Is every value admitted by `con` admitted by `by`? Conservative, as SPEC §5.3."""
    if by == {}:
        return True
    if con == {}:
        return False
    if "eq" in con or "in" in con:
        return all(satisfied(v, by) for v in ([con["eq"]] if "eq" in con else con["in"]))
    if "range" in con:
        lo, hi = con["range"]
        return by["range"][0] <= lo <= hi <= by["range"][1] if "range" in by else lo == hi and satisfied(lo, by)
    if "prefix" in con and "prefix" in by:
        mine, theirs = parts(con["prefix"]), parts(by["prefix"])
        return mine is not None and theirs is not None and mine[:len(theirs)] == theirs
    return "maxlen" in con and "maxlen" in by and con["maxlen"] <= by["maxlen"]


def label_delegate(requested, policy, depth):
    """Label a delegate step by its requested scope and the depth it would reach."""
    if depth > policy.get("delegation", {}).get("max_depth", 0):
        return "out", "depth"
    for r in requested:
        if not any(e["tool"] == r["tool"] and e["op"] == r["op"] and covered(r["res"], e["res"])
                   and all(covered(r.get("args", {}).get(n, {}), con) for n, con in e.get("args", {}).items())
                   for e in policy["allow"]):
            return "out", "widen"
    return "in", "ok"
