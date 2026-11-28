"""E3 (SPEC §13, PRD H4): per mode and depth, mint time per hop, decide() with the root cache cold and warm, chain and pop bytes."""
from pathlib import Path
from time import perf_counter_ns

from ..broker.decide import RootCache, decide
from ..encoding import dec, enc
from ..eval.gen_crafted import entries, identifiers, protocol_call
from ..eval.harness import Clock, Harness
from ..eval.replay import write_csv
from ..policy import TaskPolicy

MODES = ("ed25519", "ch-ec", "ch-dl", "macaroon")
REPS = {"ed25519": 1000, "ch-ec": 1000, "ch-dl": 100, "macaroon": 1000}
DEPTHS = range(5)
_D = identifiers(0)
POLICY = TaskPolicy(task_id="e3", split="crafted", principal="alice", text="E3 delegation benchmark.", delegation={"max_depth": 4},
                    allow=[entries(_D)[n] for n in ("list", "read", "get", "send")])  # 4 scope entries, kept at every hop
CALL = protocol_call(_D)  # files.read inside the scope


def _measure(n: int, warmup: int, prepare, op) -> tuple[list[float], list]:
    """Run op(prepare()) warmup + n times; only op is timed, and only the last n times are kept."""
    us, outs = [], []
    for rep in range(warmup + n):
        arg = prepare()
        start = perf_counter_ns()
        out = op(arg)
        end = perf_counter_ns()
        if rep >= warmup:
            us.append((end - start) / 1000)
        outs.append(out)
    return us, outs


def run(run_dir: Path, secrets_dir: Path, reps: int | None = None, warmup: int = 50) -> dict:
    """Write bench/e3_times.csv and bench/e3_sizes.csv; `reps` overrides the per-mode counts (tests)."""
    harness, clock = Harness(secrets_dir), Clock()  # fixed clock: every grant stays valid
    t, view, scope = clock.t, harness.fresh_view(clock.t), POLICY.scope()
    times, sizes = [], []
    for mode in MODES:
        n = reps or REPS[mode]
        enf = harness.enforcer(f"C4:{mode}", clock)
        agents = [enf.new_agent(f"agent-{d}") for d in DEPTHS]
        cred = enf.provision(POLICY, agents[0])
        for depth in DEPTHS:
            if depth:
                us, minted = _measure(n, warmup, lambda: None, lambda _: enf.delegate(cred, scope, agents[depth]))
                times += [{"mode": mode, "depth": depth, "metric": "mint", "rep": i, "us": x} for i, x in enumerate(us)]
                cred = minted[-1]
            decide_ = lambda req: decide(req[0], t, view, enf._nonces, enf._trust, req[1])
            first, warm = enf.wrap(CALL, cred, t), RootCache()
            decisions = [decide_((first, warm))]  # primes `warm`: its root has been verified once before any warm timing
            for metric, roots in (("decide_cold", RootCache), ("decide_warm", lambda: warm)):
                # each decision gets a fresh request (rid, pop) and its root cache, both built outside the timed region
                us, outs = _measure(n, warmup, lambda: (enf.wrap(CALL, cred, t), roots()), decide_)
                times += [{"mode": mode, "depth": depth, "metric": metric, "rep": i, "us": x} for i, x in enumerate(us)]
                decisions += outs
            if bad := {d.reason for d in decisions} - {"OK"}:
                raise RuntimeError(f"E3 {mode} depth {depth}: a timed decision was denied ({sorted(bad)}), so the timings are invalid")
            sizes.append({"mode": mode, "depth": depth, "chain_bytes": len(enc(list(cred.chain))), "pop_bytes": len(dec(first)["pop"])})
    write_csv(run_dir / "bench" / "e3_times.csv", ["mode", "depth", "metric", "rep", "us"], times)
    write_csv(run_dir / "bench" / "e3_sizes.csv", ["mode", "depth", "chain_bytes", "pop_bytes"], sizes)
    return {"modes": list(MODES), "depths": list(DEPTHS), "scope_entries": len(POLICY.allow), "reps": {m: reps or REPS[m] for m in MODES}, "warmup": warmup}
