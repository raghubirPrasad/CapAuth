"""Append-only JSONL files that survive a crash in the middle of a line."""
import json
from pathlib import Path


def read(path: Path) -> list[dict]:
    """Complete lines only; a partial last line is as if it had never been written."""
    if not path.exists():
        return []
    text = path.read_text()
    return [json.loads(line) for line in text[:text.rfind("\n") + 1].splitlines()]


def append_to(path: Path):
    """Open for appending after dropping a partial last line."""
    if path.exists():
        data = path.read_bytes()
        with path.open("r+b") as f:
            f.truncate(data.rfind(b"\n") + 1)
    return path.open("a")
