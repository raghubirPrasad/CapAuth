import pytest
from fastapi.testclient import TestClient

from capauth.bench import e4_latency as e4
from capauth.broker.app import Gateway, create_app
from capauth.encoding import dec
from capauth.eval import sandbox
from capauth.eval.harness import Clock, Harness
from capauth.eval.metrics import read
from capauth.keys import init_secrets
from capauth.tools.adapter_app import Adapter
from capauth.tools.adapter_app import create_app as adapter_app


@pytest.fixture(scope="module")
def secrets_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("k") / "secrets"
    init_secrets(d)
    return d


def test_in_process_times_every_cell_and_only_allowed_calls(tmp_path, secrets_dir, monkeypatch):
    timed, times = [], e4._times

    def spy(reps, warmup, request, op, reason):  # what a cell times: its grants' scope sizes and the call's resource
        req = dec(request())
        timed.append(([len(link["g"]["scope"]) for link in req["chain"]], req["call"]["res"]))
        return times(reps, warmup, request, op, reason)

    monkeypatch.setattr(e4, "_times", spy)
    summary = e4.run(tmp_path, secrets_dir, reps=2, warmup=1, http=False)
    rows = read(tmp_path / "bench" / "e4_inproc.csv")
    cells = [(c, n, d) for c in e4.CONDITIONS for n in e4.SCOPE_SIZES for d in e4.DEPTHS]
    assert e4.CONDITIONS == ["C0", "C2", "C3", "C4:ed25519", "C4:ch-ec"] and len(cells) == 40
    assert [(r["condition"], int(r["scope_size"]), int(r["depth"]), int(r["rep"])) for r in rows] == [(*cell, i) for cell in cells for i in range(2)]
    for (c, n, d), (scopes, res) in zip(cells, timed, strict=True):  # a row's label is what was timed; bearers carry no scope
        assert scopes == ([n] * (d + 1) if c.startswith("C4") else []) and res.startswith(f"/bench/p{n - 1}/")  # the last entry
    assert all(float(r["us"]) > 0 for r in rows) and summary["http"] is None
    assert not (tmp_path / "bench" / "e4_http.csv").exists() and not (tmp_path / "sandbox").exists()


def test_a_refused_timed_call_invalidates_the_run(tmp_path, secrets_dir, monkeypatch):
    monkeypatch.setattr(e4, "call", lambda n: {"tool": "files", "op": "read", "res": "/elsewhere/f.txt", "args": {"max_bytes": 1024}})
    with pytest.raises(RuntimeError, match="E_RES"):  # C0-C3 allow it; C4 does not
        e4.run(tmp_path, secrets_dir, reps=1, warmup=0, http=False)


def test_end_to_end_forwards_to_the_real_adapter_app_without_ports(tmp_path, secrets_dir):
    harness, clock = Harness(secrets_dir), Clock()
    root = sandbox.build(tmp_path / "sb", e4.OVERLAY)
    to_adapter = e4.HttpAdapter(TestClient(adapter_app(Adapter(root, harness.adapter_key, clock))))
    assert to_adapter.exec("AAAA", b"junk") == {"error": "A_MAC_BAD", "effect": "none", "output": ""}  # the adapter's 403 body comes back
    gateway = Gateway(harness.enforcer("C0", clock), to_adapter, harness.adapter_key, clock)
    rows = e4.end_to_end(harness, TestClient(create_app(gateway)), gateway, clock, 2, 1)
    assert [(r["condition"], r["rep"]) for r in rows] == [(c, i) for c in e4.CONDITIONS for i in range(2)] and all(r["us"] > 0 for r in rows)
    enf = gateway.enforcer
    assert enf.name == e4.CONDITIONS[-1]  # each condition was put in front of the served gateway, not only labelled
    out = gateway.handle(enf.wrap(e4.call(1), e4.credential(enf, 1, 0), clock.t))
    assert (out["allow"], out["effect"], len(out["output"])) == (True, "read", e4.FILE_BYTES)
    unserved = Gateway(harness.enforcer("C0", clock), to_adapter, b"not the adapter key", clock)  # allows, but the adapter refuses
    with pytest.raises(RuntimeError, match="A_MAC_BAD"):
        e4.end_to_end(harness, TestClient(create_app(unserved)), unserved, clock, 1, 0)
