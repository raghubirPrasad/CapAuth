"""Command line entry point; `make` targets call these subcommands."""
import argparse

from . import keys
from .eval import gates


def main() -> None:
    p = argparse.ArgumentParser(prog="capauth")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the missing keys under secrets/")
    g = sub.add_parser("gate", help="check a stage gate and write gates/G<n>.ok")
    g.add_argument("n", type=int, choices=sorted(gates.CHECKS))
    a = p.parse_args()
    if a.cmd == "init":
        print("created:", ", ".join(keys.init_secrets()) or "nothing, all keys exist")
    elif a.cmd == "gate":
        gates.run(a.n)


if __name__ == "__main__":
    main()
