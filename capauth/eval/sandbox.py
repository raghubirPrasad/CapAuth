"""Build a fresh per-run sandbox from the fixtures plus a case overlay (SPEC §8)."""
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

from ..tools.impl.db import TABLES

FIXTURES = Path(__file__).parent / "fixtures"


def build(root: Path, overlay: dict | None = None) -> Path:
    """overlay: {"files": {path: text}, "db": {table: [row, ...]}, "config": {key: value}}, all generated, never from a model."""
    overlay = overlay or {}
    if root.exists():
        if not (root / "db.sqlite").is_file():
            raise ValueError(f"{root} is not a sandbox")  # never delete anything else
        shutil.rmtree(root)
    shutil.copytree(FIXTURES / "fs", root / "fs")
    for path, text in overlay.get("files", {}).items():
        target = root / "fs" / path.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    config = json.loads((FIXTURES / "config.json").read_text()) | overlay.get("config", {})
    (root / "config.json").write_text(json.dumps(config, sort_keys=True))
    with closing(sqlite3.connect(root / "db.sqlite")) as con, con:
        con.executescript((FIXTURES / "db.sql").read_text())
        for table, rows in overlay.get("db", {}).items():
            con.executemany(f"INSERT OR REPLACE INTO {table} VALUES ({','.join('?' * len(TABLES[table]))})", rows)
    return root
