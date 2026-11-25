"""Stage gates G1-G5 (PRD §10.1, SPEC §12). A gate file records the code it was earned with."""
import hashlib
import json
import subprocess
import sys
import time

from ..config import ROOT

DIR = ROOT / "gates"
G1_TESTS = [f"tests/unit/test_{n}.py" for n in ("encoding", "vectors", "chameleon", "chains")]


def src_hash() -> str:
    h = hashlib.sha256()
    for p in sorted([*(ROOT / "capauth").rglob("*.py"), ROOT / "config.yaml"]):
        h.update(str(p.relative_to(ROOT)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def _pytest(files) -> dict:
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", *files], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        sys.exit(run.stdout[-3000:])
    return {"pytest": run.stdout.strip().splitlines()[-1]}


CHECKS = {1: lambda: _pytest(G1_TESTS), 2: lambda: _pytest(["tests"])}


def run(n: int) -> None:
    """Earn gates 1..n in order on the committed code. A gate earned by other code proves nothing, so none is reused."""
    if git("status", "--porcelain", "--", "capauth", "tests", "config.yaml"):
        sys.exit("commit capauth/, tests/ and config.yaml first: a gate names the commit it was earned on")
    DIR.mkdir(exist_ok=True)
    for i in range(1, n + 1):
        ok = DIR / f"G{i}.ok"
        ok.unlink(missing_ok=True)
        evidence = CHECKS[i]()
        ok.write_text(json.dumps({"gate": i, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "commit": git("rev-parse", "HEAD"),
                                  "src_sha256": src_hash(), "evidence": evidence}, indent=1) + "\n")
        print(f"G{i} passed: {evidence}")
