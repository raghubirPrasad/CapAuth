"""Command line entry point; `make` targets call these subcommands."""
import argparse

from . import keys
from .config import CONFIG
from .eval import gates


def main() -> None:
    p = argparse.ArgumentParser(prog="capauth")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the missing keys under secrets/")
    g = sub.add_parser("gate", help="earn gates 1..n on the committed code")
    g.add_argument("n", type=int, choices=sorted(gates.CHECKS))
    c = sub.add_parser("corpus", help="generate one split of the corpus")
    r = sub.add_parser("record", help="run the agent over a split and archive its calls and the judge's verdicts (calls the model)")
    r.add_argument("--run", help="results folder to resume")
    r.add_argument("--only", help="one attack class, e.g. benign")
    for s in (c, r):
        s.add_argument("--split", choices=["dev", "test"], default="dev")
    y = sub.add_parser("replay", help="replay recordings and the crafted set through every condition")
    y.add_argument("recordings", nargs="?", help="results folder that holds the recordings (default: the one pinned in config.yaml for the split)")
    y.add_argument("--split", choices=["dev", "test"], action="append")
    y.add_argument("--condition", action="append", help="condition to replay, repeatable, e.g. C3+ (default: the E1 conditions and C4:permissive)")
    k = sub.add_parser("spotcheck", help="draw the 10 %% of dev labels a person checks for G5")
    k.add_argument("--check", metavar="NAME", help="check the drawn labels blind, as NAME")
    v = sub.add_parser("live", help="closed-loop runs on the test split (calls the model)")
    v.add_argument("--run", help="results folder to resume")
    b = sub.add_parser("bench", help="E3, E4 and E5 timing runs (after G5, Low Power Mode off)")
    b.add_argument("--run", required=True, help="replay run to add the benchmarks to")
    for name in ("stats", "figures"):
        sub.add_parser(name, help=f"write the {name} of one results folder").add_argument("--run", required=True)
    d = sub.add_parser("agentdojo", help="replay AgentDojo ground-truth calls through C0-C4 without a model (needs the agentdojo extra)")
    d.add_argument("--suite", choices=["banking"], default="banking")
    sub.add_parser("all", help="replay the pinned test recording, then bench, stats and figures into one new run; never calls the model")
    a = p.parse_args()
    if a.cmd == "init":
        print("created:", ", ".join(keys.init_secrets()) or "nothing, all keys exist")
    elif a.cmd == "gate":
        gates.run(a.n)
    elif a.cmd == "corpus":
        from .eval import gen_corpus
        print(f"{a.split}: {gen_corpus.write(a.split)} cases")
    elif a.cmd == "record":
        from .eval import record
        print("run:", record.main(a.split, a.run, keys.SECRETS, a.only))
    elif a.cmd == "replay":
        from .eval import replay
        splits = a.split or ["dev"]
        if not a.recordings and len(splits) > 1:
            p.error("name the recordings folder when replaying more than one split")
        print("run:", replay.main(a.recordings or CONFIG["recordings"][splits[0]], splits, keys.SECRETS, a.condition))
    elif a.cmd == "spotcheck":
        from .eval import spotcheck
        print(spotcheck.draw() if a.check is None else spotcheck.check(a.check))
    elif a.cmd == "live":
        from .eval import live
        print("run:", live.main(keys.SECRETS, a.run))
    elif a.cmd == "bench":
        from . import bench
        print("run:", bench.main(a.run))
    elif a.cmd in ("stats", "figures"):
        from .eval import figures, stats
        for path in (stats if a.cmd == "stats" else figures).main(a.run):
            print("wrote", path)
    elif a.cmd == "agentdojo":
        from .eval import agentdojo_replay
        print("run:", agentdojo_replay.main(keys.SECRETS, a.suite))
    elif a.cmd == "all":
        _all()


def _all() -> None:
    """make all: replay -> bench -> stats -> figures into one run, from the archived recordings and live logs only."""
    from . import bench
    from .eval import figures, replay, stats
    bench.require_timing_conditions()  # before the replay creates a run, so a refusal leaves no partial run
    run = replay.main(CONFIG["recordings"]["test"], ["test"], keys.SECRETS)
    stats.accepted(run)  # before the 15 minutes of benchmarks
    bench.main(run)
    for path in [*stats.main(run), *figures.main(run)]:
        print("wrote", path)
    print("run:", run)


if __name__ == "__main__":
    main()
