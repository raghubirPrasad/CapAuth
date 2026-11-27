"""Command line entry point; `make` targets call these subcommands."""
import argparse

from . import keys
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
    y.add_argument("recordings", help="results folder that holds the recordings")
    y.add_argument("--split", choices=["dev", "test"], action="append")
    k = sub.add_parser("spotcheck", help="draw the 10 % of dev labels a person checks for G5")
    k.add_argument("--check", metavar="NAME", help="check the drawn labels blind, as NAME")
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
        print("run:", replay.main(a.recordings, a.split or ["dev"], keys.SECRETS))
    elif a.cmd == "spotcheck":
        from .eval import spotcheck
        print(spotcheck.draw() if a.check is None else spotcheck.check(a.check))


if __name__ == "__main__":
    main()
