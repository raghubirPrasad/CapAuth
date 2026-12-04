"""Tool adapter (SPEC §8): runs stub tools in one sandbox, only for calls MACed by the broker."""
import base64
import hmac
import secrets
from collections.abc import Callable
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..broker.nonce_cache import NonceCache
from ..encoding import MAC, dec, enc
from ..grant import check_call
from .impl import config, db, files, outbox
from .registry import schema_error

MAX_AGE_MS = 30_000
TOOLS = {
    ("files", "list"): (files.list_, "read"), ("files", "read"): (files.read, "read"), ("db", "query"): (db.query, "read"),
    ("config", "get"): (config.get, "read"), ("config", "set"): (config.set_, "write"), ("outbox", "send"): (outbox.send, "send"),
}


def mac(key: bytes, call: dict, ts: int, rid: bytes) -> bytes:
    return hmac.digest(key, MAC + enc(call) + ts.to_bytes(8, "big") + rid, "sha256")


def sign(key: bytes, call: dict, ts: int) -> tuple[str, bytes]:
    """Broker side: (X-CapAuth-MAC header, request body). ts and rid are the broker's own, not the runtime's."""
    rid = secrets.token_bytes(16)
    return base64.b64encode(mac(key, call, ts, rid)).decode(), enc({"call": call, "ts": ts, "rid": rid})


class Adapter:
    """One instance serves one sandbox; which sandbox that is never travels in a request."""

    def __init__(self, root: Path, key: bytes, clock: Callable[[], int], log_effect: Callable[[dict], None] = lambda e: None,
                 nonce_db_path: str | Path | None = None):
        self.root, self._key, self._clock, self._log = root, key, clock, log_effect
        self._rids = NonceCache(2 * MAX_AGE_MS, nonce_db_path, namespace="adapter")

    def _refuse(self, header: str | None, body: bytes) -> tuple[str | None, dict]:
        if not header:
            return "A_MAC_MISSING", {}
        try:
            msg = dec(body)
            call, ts, rid = msg["call"], msg["ts"], msg["rid"]
            check_call(call)
            if type(rid) is not bytes or len(rid) != 16 or len(msg) != 3:
                return "A_MAC_BAD", {}
            given = base64.b64decode(header, validate=True)
            if not hmac.compare_digest(given, mac(self._key, call, ts, rid)):
                return "A_MAC_BAD", {}
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            return "A_MAC_BAD", {}
        now = self._clock()
        if abs(now - ts) > MAX_AGE_MS:
            return "A_STALE", {}
        try:
            if not self._rids.check_and_insert(rid, now):
                return "A_REPLAY", {}
        except Exception:
            return "A_INTERNAL", {}
        return None, call

    def exec(self, header: str | None, body: bytes) -> dict:
        """{"error": code|None, "effect": read|write|send|none, "output": text}"""
        refused, call = self._refuse(header, body)
        if refused:
            self._log({"tool": None, "op": None, "res": None, "effect": "none", "error": refused})
            return {"error": refused, "effect": "none", "output": ""}
        error, effect, output = schema_error(call), "none", ""
        if error is None:
            run, kind = TOOLS[call["tool"], call["op"]]
            try:
                output, effect = run(self.root, call["res"], call["args"]), kind
            except Exception:  # whatever a tool does, the caller gets an answer and the effect log a line
                error = "TOOL_ERROR"
        known = (call["tool"], call["op"]) in TOOLS  # other names are free text a model chose
        self._log({**{k: call[k] if known else None for k in ("tool", "op", "res")}, "effect": effect, "error": error})
        return {"error": error, "effect": effect, "output": output}


def create_app(adapter: Adapter) -> FastAPI:
    app = FastAPI()

    @app.post("/v1/exec")
    async def execute(request: Request):
        result = adapter.exec(request.headers.get("X-CapAuth-MAC"), await request.body())
        return JSONResponse(result, status_code=403 if (result["error"] or "").startswith("A_") else 200)

    return app
