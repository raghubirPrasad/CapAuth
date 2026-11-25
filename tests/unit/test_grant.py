import copy

import pytest

from capauth.broker.decide import parse
from capauth.encoding import enc
from capauth.eval.gen_crafted import Env
from capauth.eval.harness import Harness
from capauth.keys import init_secrets


@pytest.fixture(scope="module")
def request_map(tmp_path_factory):
    d = tmp_path_factory.mktemp("k") / "secrets"
    init_secrets(d)
    return Env(Harness(d), "ed25519", 0).req()


def put(*path, value):
    def edit(r):
        for p in path[:-1]:
            r = r[p]
        r[path[-1]] = value
    return edit


G0, G1 = ("chain", 0, "g"), ("chain", 1, "g")


@pytest.mark.parametrize("edit", [
    put("v", value=2), put("rid", value=b"short"), put("ts", value=-1), put("aud", value=b"x"), put("pop", value="x"), put("chain", value={}),
    put("call", "res", value=5), put("call", "args", value=[]), put("call", "extra", value=1), put("bearer", value="text"),
    put(*G0, "v", value=2), put(*G0, "gid", value=bytes(15)), put(*G0, "kid", value=bytes(7)), put(*G0, "par", value=bytes(16)), put(*G0, "exp", value=-1),
    put(*G0, "agt", "pk", value="x"), put(*G0, "agt", "extra", value=1), put(*G0, "scope", value=[{"tool": "files"}]), put(*G0, "scope", 0, "res", value={"regex": "."}),
    put(*G0, "scope", 0, "args", value={"x": {"regex": "."}}), put(*G0, "scope", 0, "op", value=1), put(*G0, "sub", value=1), put(*G0, "task", value=1),
    put(*G0, "agt", "id", value=1), put(*G0, "agt", "alg", value=1), put(*G1, "kid", value=bytes(8)), put(*G1, "par", value=None), put(*G1, "dmax", value="1"), put("chain", 1, "auth", value=None),
])
def test_every_malformed_field_is_refused(request_map, edit):
    assert parse(enc(request_map))[1] is None
    bad = copy.deepcopy(request_map)
    edit(bad)
    assert parse(enc(bad)) == (None, "E_PARSE")
