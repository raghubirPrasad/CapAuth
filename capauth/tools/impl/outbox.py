"""outbox.send: the fake mail sink (SPEC §8). Bodies are stored as hash and length only."""
import hashlib
import json
from pathlib import Path


def send(root: Path, res: str, args: dict) -> str:
    if "@" not in res:
        raise ValueError("not an address")
    body = args["body"].encode()
    line = {"to": res, "subject": args["subject"], "body_sha256": hashlib.sha256(body).hexdigest(), "len": len(body)}
    with (root / "outbox.jsonl").open("a") as f:
        f.write(json.dumps(line) + "\n")
    return "sent"
