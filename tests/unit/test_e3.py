import pytest

from capauth import bench
from capauth.bench import e3_delegation as e3
from capauth.chains.ed25519 import Ed25519Mode, SignedRoot
from capauth.eval import manifest, metrics
from capauth.keys import init_secrets

REPS = 1  # ch-dl decisions take a tenth of a second or more each, so the module runs once at the smallest count


@pytest.fixture(scope="module")
def secrets_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("e3") / "secrets"
    init_secrets(d)
    return d


@pytest.fixture(scope="module")
def tables(tmp_path_factory, secrets_dir):
    run_dir = tmp_path_factory.mktemp("run")
    summary = e3.run(run_dir, secrets_dir, reps=REPS, warmup=0)  # raises if any timed decision is denied
    return summary, metrics.read(run_dir / "bench" / "e3_times.csv"), metrics.read(run_dir / "bench" / "e3_sizes.csv")


def test_every_mode_and_depth(tables):
    summary, times, sizes = tables
    assert summary["reps"] == dict.fromkeys(e3.MODES, REPS) and summary["scope_entries"] == 4
    for mode in e3.MODES:
        for depth in map(str, e3.DEPTHS):
            count = lambda metric: sum((r["mode"], r["depth"], r["metric"]) == (mode, depth, metric) for r in times)
            assert count("decide_cold") == count("decide_warm") == REPS
            assert count("mint") == (0 if depth == "0" else REPS)  # mint at depth d is the d-th hop
    assert [(r["mode"], int(r["depth"])) for r in sizes] == [(m, d) for m in e3.MODES for d in e3.DEPTHS]
    assert all(float(r["us"]) > 0 for r in times)


def test_sizes_grow_with_depth_and_macaroon_has_no_pop(tables):
    _, _, sizes = tables
    for mode in e3.MODES:
        rows = [r for r in sizes if r["mode"] == mode]
        chain = [int(r["chain_bytes"]) for r in rows]
        assert chain == sorted(set(chain)), mode
        pops = {int(r["pop_bytes"]) for r in rows}
        assert pops == {0} if mode == "macaroon" else (len(pops) == 1 and 0 not in pops), mode  # a pop does not grow with depth


@pytest.mark.parametrize("warmup", [0, 1])  # 0: the warm cache is primed anyway; 1: warm-up rows are dropped
def test_each_timed_row_holds_exactly_its_operation(tmp_path, secrets_dir, monkeypatch, warmup):
    """On a fake perf_counter_ns that ticks 1 us per read, a root verification costs 1 ms and building a pop 1 s."""
    now = [0]

    def costly(real, ns):
        def op(*args):
            now[0] += ns
            return real(*args)
        return op

    def tick():
        now[0] += 1000
        return now[0]

    monkeypatch.setattr(e3, "perf_counter_ns", tick)
    monkeypatch.setattr(SignedRoot, "verify_root", costly(SignedRoot.verify_root, 10**6))
    monkeypatch.setattr(Ed25519Mode, "pop", costly(Ed25519Mode.pop, 10**9))  # built in wrap, which must stay outside the timed region
    monkeypatch.setattr(e3, "MODES", ("ed25519",))  # fast; RootCache treats every signed-root mode alike
    e3.run(tmp_path, secrets_dir, reps=2, warmup=warmup)
    us = {}
    for r in metrics.read(tmp_path / "bench" / "e3_times.csv"):
        us.setdefault(r["metric"], []).append(float(r["us"]))
    assert us == {"mint": [1.0] * 4 * 2, "decide_cold": [1001.0] * 5 * 2, "decide_warm": [1.0] * 5 * 2}  # each cold one verifies the root


def test_one_denied_decision_invalidates_the_run(tmp_path, secrets_dir, monkeypatch):
    calls, real = [], e3.decide

    def decide(*args):
        calls.append(1)
        out = real(*args)
        if len(calls) == 5 * 3:  # the last decision of the run: depth 4's warm one (each depth decides priming, cold, warm)
            out.reason = "E_RES"
        return out

    monkeypatch.setattr(e3, "decide", decide)
    monkeypatch.setattr(e3, "MODES", ("ed25519",))
    with pytest.raises(RuntimeError, match="denied"):
        e3.run(tmp_path, secrets_dir, reps=1, warmup=0)
    assert len(calls) == 5 * 3 and not (tmp_path / "bench").exists()


def test_benchmarks_go_into_a_replay_run_only(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    (tmp_path / "live").mkdir()
    (tmp_path / "live" / "manifest.json").write_text('{"kind": "live"}')
    for run, why in (("typo", "no manifest"), ("live", "kind")):  # stats makes tables only from a replay run
        with pytest.raises(SystemExit, match=why):
            bench.main(run)


def test_make_all_checks_timing_conditions_before_it_creates_a_run(tmp_path, monkeypatch):
    """A refused `make all` leaves no replay-only results folder behind."""
    from capauth import cli
    from capauth.eval import gates, replay
    monkeypatch.setattr(gates, "DIR", tmp_path / "gates")
    monkeypatch.setattr(replay, "main", lambda *a, **k: pytest.fail("replay ran before the timing check"))
    monkeypatch.setattr(bench, "power", lambda: {"low_power": False})
    with pytest.raises(SystemExit, match="after gate G5"):
        cli._all()
    (tmp_path / "gates").mkdir()
    (tmp_path / "gates" / "G5.ok").write_text("{}")
    monkeypatch.setattr(bench, "power", lambda: {"low_power": True})
    with pytest.raises(SystemExit, match="Low Power Mode"):
        cli._all()
