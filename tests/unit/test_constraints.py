import pytest

from capauth.constraints import check_constraint, match, narrower, norm, sat, scope_narrower

ANY = {}
PA = {"prefix": "/docs/project-a/"}


@pytest.mark.parametrize("path,want", [
    ("/a/b", "/a/b"), ("/a/b/", "/a/b"), ("/", "/"), ("/a b/ü", "/a b/ü"), ("/" + "a" * 254, "/" + "a" * 254),
    ("a/b", None), ("", None), ("/a/../b", None), ("/a/..", None), ("/./a", None), ("//a", None), ("/a//", None),
    ("/a//b", None), ("//", None), ("/a\\b", None), ("/a\0", None), ("/" + "a" * 255, None), (5, None), (None, None),
])
def test_norm(path, want):
    assert norm(path) == want


@pytest.mark.parametrize("v,c,want", [
    (1, ANY, True), ("x", ANY, True),
    ("a", {"eq": "a"}, True), ("a", {"eq": "b"}, False), (1, {"eq": 1}, True), (True, {"eq": 1}, False),
    (1.0, {"eq": 1}, False), ("1", {"eq": 1}, False),
    ("a", {"in": ["a", "b"]}, True), ("c", {"in": ["a", "b"]}, False), (True, {"in": [1]}, False),
    (1, {"range": [1, 3]}, True), (3, {"range": [1, 3]}, True), (0, {"range": [1, 3]}, False),
    (4, {"range": [1, 3]}, False), (True, {"range": [0, 3]}, False), ("2", {"range": [1, 3]}, False), (2.0, {"range": [1, 3]}, False),
    ("/docs/project-a", PA, True), ("/docs/project-a/", PA, True), ("/docs/project-a/x/y", PA, True),
    ("/docs/project-ab/x", PA, False), ("/docs/project-a/../hr/x", PA, False), ("/docs//project-a/x", PA, False),
    ("/docs/Project-A/x", PA, False), ("/docs", PA, False), (7, PA, False), ("/", {"prefix": "/"}, True), ("/x", {"prefix": "/"}, True),
    ("abc", {"maxlen": 3}, True), ("abcd", {"maxlen": 3}, False), ("", {"maxlen": 0}, True), (b"a", {"maxlen": 3}, False), (1, {"maxlen": 3}, False),
])
def test_sat(v, c, want):
    assert sat(v, c) is want


# SPEC §5.3, row by row: (child, parent, expected)
EQ5, EQA, EQP = {"eq": 5}, {"eq": "ab"}, {"eq": "/docs/project-a/x"}
IN5, INA = {"in": [5, 6]}, {"in": ["ab", "c"]}
R = {"range": [1, 10]}
CELLS = [
    (ANY, ANY, True), (ANY, EQ5, False), (ANY, IN5, False), (ANY, R, False), (ANY, PA, False), (ANY, {"maxlen": 9}, False),
    (EQ5, ANY, True), (EQ5, {"eq": 5}, True), (EQ5, {"eq": 6}, False), (EQ5, IN5, True), (EQ5, {"in": [7]}, False),
    (EQ5, R, True), ({"eq": 11}, R, False), (EQA, R, False), (EQP, PA, True), ({"eq": "/docs/project-ab/x"}, PA, False),
    ({"eq": "/docs/project-a/../hr"}, PA, False), (EQA, {"maxlen": 2}, True), (EQA, {"maxlen": 1}, False), (EQ5, {"maxlen": 9}, False),
    (IN5, ANY, True), ({"in": [5]}, EQ5, True), (IN5, EQ5, False), ({"in": [5]}, IN5, True), ({"in": [5, 7]}, IN5, False),
    (IN5, R, True), ({"in": [5, 11]}, R, False), ({"in": ["/docs/project-a/x", "/docs/project-a"]}, PA, True),
    ({"in": ["/docs/project-a/x", "/docs/hr/y"]}, PA, False), (INA, {"maxlen": 2}, True), (INA, {"maxlen": 1}, False),
    (R, ANY, True), ({"range": [5, 5]}, EQ5, True), ({"range": [5, 6]}, EQ5, False), ({"range": [5, 6]}, IN5, False),
    ({"range": [2, 9]}, R, True), (R, {"range": [1, 9]}, False), (R, {"range": [2, 10]}, False), (R, PA, False), (R, {"maxlen": 99}, False),
    (PA, ANY, True), (PA, EQP, False), (PA, {"in": ["/docs/project-a"]}, False), (PA, R, False), (PA, PA, True),
    ({"prefix": "/docs/project-a/n/"}, PA, True), (PA, {"prefix": "/docs/project-a/n/"}, False), ({"prefix": "/docs/project-ab/"}, PA, False),
    (PA, {"prefix": "/"}, True), ({"prefix": "/"}, PA, False), (PA, {"maxlen": 99}, False),
    ({"maxlen": 3}, ANY, True), ({"maxlen": 3}, EQA, False), ({"maxlen": 3}, INA, False), ({"maxlen": 3}, R, False),
    ({"maxlen": 3}, PA, False), ({"maxlen": 3}, {"maxlen": 3}, True), ({"maxlen": 3}, {"maxlen": 4}, True), ({"maxlen": 4}, {"maxlen": 3}, False),
    # the one cell that differs from the printed table, so that ⊑ is transitive (docs/DECISIONS.md)
    ({"range": [5, 5]}, IN5, True), ({"range": [7, 7]}, IN5, False),
]


@pytest.mark.parametrize("c,p,want", CELLS)
def test_subset_cells(c, p, want):
    assert narrower(c, p) is want


@pytest.mark.parametrize("bad", [
    None, [], {"eq": 1, "in": [1]}, {"eq": True}, {"eq": None}, {"eq": 1.5}, {"in": []}, {"in": [True]}, {"in": "ab"},
    {"range": [2, 1]}, {"range": [1]}, {"range": [True, 2]}, {"range": (1, 2)}, {"prefix": "/docs/project-a"}, {"prefix": "docs/"},
    {"prefix": "/a/../b/"}, {"prefix": "//"}, {"prefix": 3}, {"maxlen": -1}, {"maxlen": True}, {"regex": ".*"},
])
def test_malformed_constraints(bad):
    with pytest.raises(ValueError):
        check_constraint(bad)


READ = {"tool": "files", "op": "read", "res": PA, "args": {"max_bytes": {"range": [1, 100]}}}
SCOPE = [{"tool": "files", "op": "list", "res": PA, "args": {}}, READ,
         {"tool": "files", "op": "read", "res": {"eq": "/b/x"}, "args": {"max_bytes": {"range": [1, 10]}}},
         {"tool": "db", "op": "query", "res": {"eq": "orders"}, "args": {"where": {"eq": "never"}}}]


def call(tool="files", op="read", res="/docs/project-a/x", **args):
    return {"tool": tool, "op": op, "res": res, "args": args}


@pytest.mark.parametrize("c,want", [
    (call(max_bytes=100), None), (call("files", "list", "/docs/project-a/"), None),
    (call("shell", "run"), "E_TOOL"), (call("files", "delete"), "E_OP"),
    (call("outbox", "send", "bob@corp.test", subject="s", body="b"), "E_TOOL"),
    (call("db", "query", "orders", limit=1, where={"a": 1}), "E_ARG_TYPE"),
    (call("db", "query", "orders", limit=1), "E_ARG"),  # constrained but absent
    (call("db", "query", "salaries", limit=1), "E_RES"),
    (call(max_bytes=101), "E_ARG"), (call(max_bytes=0), "E_ARG"),
    (call(), "E_ARG_TYPE"), (call(max_bytes=True), "E_ARG_TYPE"), (call(max_bytes="5"), "E_ARG_TYPE"),
    (call(max_bytes=5, follow="y"), "E_ARG_UNKNOWN"),
    (call(res="/docs/hr/x", max_bytes=5), "E_RES"),
    (call(res="/b/x", max_bytes=50), "E_ARG"),  # furthest progress wins over the other read entry
])
def test_match(c, want):
    assert match(SCOPE, c) == want


def test_any_constraint_on_an_absent_optional_argument_matches():
    scope = [{"tool": "db", "op": "query", "res": {}, "args": {"where": {}}}]
    assert match(scope, call("db", "query", "orders", limit=1)) is None


def test_config_value_length_is_a_type_limit():
    scope = [{"tool": "config", "op": "set", "res": {}, "args": {}}]
    assert match(scope, call("config", "set", "app.x", value="v" * 256)) is None
    assert match(scope, call("config", "set", "app.x", value="v" * 257)) == "E_ARG_TYPE"


def test_match_reports_operation_outside_scope():
    get = [{"tool": "config", "op": "get", "res": {"prefix": "/"}, "args": {}}]
    assert match(get, call("config", "set", "app.theme", value="x")) == "E_OP"


def test_scope_narrower_drops_and_adds():
    assert scope_narrower([READ], SCOPE) and scope_narrower([], SCOPE)
    assert not scope_narrower([READ | {"args": {}}], SCOPE)  # dropped bound
    assert not scope_narrower([READ | {"op": "list"}], [READ])
    extra = {"tool": "files", "op": "list", "res": PA, "args": {"x": {"eq": 1}}}
    assert scope_narrower([extra], SCOPE)  # extra bound on an argument the parent leaves free
