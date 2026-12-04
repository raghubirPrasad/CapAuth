# Target: tests/unit/test_tools_extra.py (new file; DECISIONS D05).
from capauth.eval import sandbox
from capauth.eval.harness import Clock
from capauth.tools import adapter_app
from capauth.tools.adapter_app import Adapter, sign
from capauth.tools.registry import OPS

KEY = b"k" * 32


def test_a_future_dated_mac_is_refused_like_a_stale_one(tmp_path):
    clock = Clock()
    adapter = Adapter(sandbox.build(tmp_path / "sb"), KEY, clock)
    call = {"tool": "config", "op": "get", "res": "app.theme", "args": {}}
    got = [adapter.exec(*sign(KEY, call, clock.t + dt))["error"] for dt in (-30_001, -30_000, 30_000, 30_001)]
    assert got == ["A_STALE", None, None, "A_STALE"]


def test_adapter_runs_exactly_the_registered_operations():
    assert adapter_app.TOOLS.keys() == OPS.keys()
