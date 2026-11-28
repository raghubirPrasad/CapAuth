"""results/<run_id>/manifest.json (SPEC §14, PRD F17)."""
import ctypes
import hashlib
import importlib.metadata
import json
import os
import platform
import subprocess
import time
from pathlib import Path

import nacl._sodium
from cryptography.hazmat.backends.openssl.backend import backend

from ..bench import power
from ..config import CONFIG, ROOT
from .gates import git, src_hash

RESULTS = ROOT / "results"
LIBRARIES = ("cryptography", "pynacl", "cbor2", "numpy", "scipy", "ollama", "pydantic")


def _libsodium() -> str:
    lib = ctypes.CDLL(nacl._sodium.__file__)
    lib.sodium_version_string.restype = ctypes.c_char_p
    return lib.sodium_version_string().decode()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    return hashlib.sha256("".join(f"{p.relative_to(root)} {sha256(p)}\n" for p in sorted(root.rglob("*")) if p.is_file() and not p.name.startswith(".")).encode()).hexdigest()


def new_run() -> str:
    """Create results/<run_id>/ and return the id."""
    base = run_id = f"{time.strftime('%Y%m%d-%H%M')}-{git('rev-parse', '--short', 'HEAD')}"
    n = 1
    while (RESULTS / run_id).exists():
        n += 1
        run_id = f"{base}-{n}"
    (RESULTS / run_id).mkdir(parents=True)
    return run_id


def write(run_id: str, **extra) -> None:
    run = RESULTS / run_id
    corpus, fixtures = Path(__file__).parent / "corpus", Path(__file__).parent / "fixtures"
    brand = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip() or platform.processor()
    data = {
        "run_id": run_id, "git_commit": git("rev-parse", "HEAD"), "git_dirty": bool(git("status", "--porcelain")), "src_sha256": src_hash(),
        "config_sha256": sha256(ROOT / "config.yaml"), "corpus_sha256": tree_hash(corpus) if corpus.exists() else None, "fixtures_sha256": tree_hash(fixtures),
        "prompts": {p.name: sha256(p) for p in sorted((ROOT / "capauth/agent/prompts").glob("*.txt"))},
        "model": CONFIG["model"], "seeds": CONFIG["seeds"], "temperature": CONFIG["temperature"], "sampling": CONFIG["sampling"], "judge": CONFIG["judge"],
        "env": {"cpu": brand, "os": platform.platform(), "python": platform.python_version(), "libsodium": _libsodium(), "openssl": backend.openssl_version_text(),
                "libraries": {n: importlib.metadata.version(n) for n in LIBRARIES}, "gmpy2": os.environ.get("CAPAUTH_GMPY2") == "1",
                "power": power()},  # the judge wall times of a recording are C1's E4 cost, so every run states its power settings
        "inputs": inputs(extra.get("recordings") or run_id),
    } | extra
    (run / "manifest.json").write_text(json.dumps(data, indent=1) + "\n")


def inputs(run_id: str) -> dict:
    """Hashes of the recordings and live logs a run holds."""
    return {p.name: sha256(p) for d in ("recordings", "live") for p in sorted((RESULTS / run_id / d).glob("*.jsonl"))}


def require(run_id: str, **want) -> None:
    """Refuses a named run that a step resumes or adds to if it does not exist or is not the run the step expects (a typo, another kind, other code)."""
    path = RESULTS / run_id / "manifest.json"
    if not path.is_file():
        raise SystemExit(f"results/{run_id} has no manifest")
    have = json.loads(path.read_text())
    if bad := {k: have.get(k) for k, v in want.items() if have.get(k) != v}:
        raise SystemExit(f"results/{run_id} is not a run to use here: it has {bad}, this step needs {want}")


def add(run_id: str, **extra) -> None:
    """Add keys to a run's manifest and leave what earlier steps recorded as it is (bench and stats add to a replay run)."""
    path = RESULTS / run_id / "manifest.json"
    path.write_text(json.dumps(json.loads(path.read_text()) | extra, indent=1) + "\n")
