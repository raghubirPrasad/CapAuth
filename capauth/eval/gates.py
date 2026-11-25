"""Stage gates G1-G5 (PRD §10.1, SPEC §12). A gate file records the code it was earned with."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

DIR = Path("gates")
TESTS = {1: ["test_encoding.py", "test_vectors.py", "test_chameleon.py", "test_chains.py"]}


def src_hash() -> str:
    h = hashlib.sha256()
    for p in sorted([*Path("capauth").rglob("*.py"), Path("config.yaml")]):
        h.update(str(p).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def git(*args) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def passed(n: int) -> bool:
    return (DIR / f"G{n}.ok").exists()


def _pytest(files) -> dict:
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", *files], capture_output=True, text=True)
    if run.returncode:
        sys.exit(run.stdout[-3000:])
    return {"pytest": run.stdout.strip().splitlines()[-1]}


CHECKS = {1: lambda: _pytest([f"tests/unit/{f}" for f in TESTS[1]])}


def run(n: int) -> None:
    if n > 1 and not passed(n - 1):
        sys.exit(f"G{n - 1}.ok is missing; gates are passed in order")
    (DIR / f"G{n}.ok").unlink(missing_ok=True)
    evidence = CHECKS[n]()
    record = {"gate": n, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "commit": git("rev-parse", "HEAD"),
              "dirty": bool(git("status", "--porcelain")), "src_sha256": src_hash(), "evidence": evidence}
    DIR.mkdir(exist_ok=True)
    (DIR / f"G{n}.ok").write_text(json.dumps(record, indent=1) + "\n")
    print(f"G{n} passed: {evidence}")
