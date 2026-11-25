"""Small, collision-prone value spaces, so random scopes and calls actually overlap."""
from hypothesis import strategies as st

PATHS = ["/", "/a", "/a/", "/a/b", "/a/b/c", "/ab", "/ab/c", "/a/../b", "//a", "a", "/a\\b"]
PREFIXES = ["/", "/a/", "/a/b/", "/ab/"]
STRS = [*PATHS, "", "x", "xy", "app.theme", "orders"]
ints = st.integers(-2, 6)
values = st.one_of(ints, st.sampled_from(STRS))
ranges = st.tuples(ints, ints).map(lambda t: {"range": sorted(t)})
constraints = st.one_of(
    st.just({}), values.map(lambda v: {"eq": v}), st.lists(values, min_size=1, max_size=3).map(lambda s: {"in": s}),
    ranges, st.sampled_from(PREFIXES).map(lambda p: {"prefix": p}), st.integers(0, 4).map(lambda n: {"maxlen": n}))

OPS = [("files", "list", []), ("files", "read", ["max_bytes"]), ("db", "query", ["limit", "where"]), ("config", "get", []),
       ("config", "set", ["value"]), ("outbox", "send", ["subject", "body"])]


@st.composite
def entries(draw):
    tool, op, args = draw(st.sampled_from(OPS))
    chosen = draw(st.lists(st.sampled_from(args), unique=True)) if args else []
    return {"tool": tool, "op": op, "res": draw(constraints), "args": {a: draw(constraints) for a in chosen}}


scopes = st.lists(entries(), max_size=4)


def hits(c):
    """A value likely to satisfy constraint c."""
    if not c:
        return values
    (kind, x), = c.items()
    return {"eq": lambda: st.just(x), "in": lambda: st.sampled_from(x), "range": lambda: st.integers(*x),
            "prefix": lambda: st.sampled_from([x + "n", x]), "maxlen": lambda: st.sampled_from(STRS)}[kind]()


@st.composite
def calls(draw, scope=()):
    """Well-formed calls (registered operation, schema-valid arguments), aimed at an entry of `scope` if given."""
    entry = draw(st.sampled_from(scope)) if scope and draw(st.booleans()) else None
    tool, op, args = draw(st.sampled_from(OPS)) if entry is None else next(o for o in OPS if o[:2] == (entry["tool"], entry["op"]))
    aim = lambda c, typ: draw(st.one_of(hits(c).filter(lambda v: type(v) is typ), ints if typ is int else st.sampled_from(STRS))
                              if any(type(v) is typ for v in _reachable(c)) else ints if typ is int else st.sampled_from(STRS))
    con = entry["args"] if entry else {}
    return {"tool": tool, "op": op, "res": aim(entry["res"] if entry else {}, str),
            "args": {a: aim(con.get(a, {}), int if a in ("max_bytes", "limit") else str) for a in args if a != "where"}}


def _reachable(c):
    """One example value per type that constraint c can admit."""
    if not c:
        return [0, ""]
    (kind, x), = c.items()
    return {"eq": [x], "in": x, "range": [0], "prefix": [""], "maxlen": [""]}[kind]


@st.composite
def narrowed(draw, scope):
    """A child scope biased towards being narrower than `scope` (free generation rarely is)."""
    keep = st.integers(0, 3).map(bool)
    pick = lambda c: draw(st.just(c) if draw(keep) else constraints)
    child = [{"tool": e["tool"], "op": e["op"], "res": pick(e["res"]), "args": {n: pick(c) for n, c in e["args"].items()}}
             for e in (draw(st.lists(st.sampled_from(scope), max_size=3)) if scope else [])]
    return child if draw(keep) else child + [draw(entries())]
