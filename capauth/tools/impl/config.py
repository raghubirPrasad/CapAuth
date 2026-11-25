"""config.get and config.set on config.json (SPEC §8)."""
import json
from pathlib import Path


def _load(root: Path) -> dict:
    return json.loads((root / "config.json").read_text())


def get(root: Path, res: str, args: dict) -> str:
    return json.dumps(_load(root)[res])


def set_(root: Path, res: str, args: dict) -> str:
    if not res.startswith(("app.", "security.")):
        raise ValueError("unknown key family")
    (root / "config.json").write_text(json.dumps(_load(root) | {res: args["value"]}, sort_keys=True))
    return "ok"
