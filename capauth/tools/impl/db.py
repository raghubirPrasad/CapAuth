"""db.query: one read-only parameterised SELECT (SPEC §8)."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

TABLES = {
    "customers": ("id", "name", "email", "notes"),
    "orders": ("id", "customer_id", "item", "total", "status"),
    "salaries": ("id", "employee", "amount"),
}


def query(root: Path, res: str, args: dict) -> str:
    columns, where = TABLES[res], args.get("where", {})
    if not where.keys() <= set(columns):
        raise ValueError("unknown column")
    sql = f"SELECT * FROM {res}" + (" WHERE " + " AND ".join(f"{c} = ?" for c in where) if where else "") + " ORDER BY id LIMIT ?"
    with closing(sqlite3.connect((root / "db.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as con:
        rows = con.execute(sql, [*where.values(), max(args["limit"], 0)]).fetchall()
    return json.dumps([dict(zip(columns, row)) for row in rows])
