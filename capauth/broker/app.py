"""Broker process: check, forward allowed calls to the adapter, audit every decision (SPEC §7)."""
import json
from collections.abc import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..enforcers.base import Enforcer
from ..tools.adapter_app import Adapter, sign
from ..tools.registry import OPS


class Gateway:
    """One enforcement condition in front of one adapter. `audit` gets the SPEC §7 fields and nothing else."""

    def __init__(self, enforcer: Enforcer, adapter: Adapter, adapter_key: bytes, clock: Callable[[], int],
                 audit: Callable[[dict], None] = lambda line: None, context: dict | None = None):
        self.enforcer, self._adapter, self._key, self._clock, self._audit = enforcer, adapter, adapter_key, clock, audit
        self._context = context or {}  # run_id, case_id, condition, mode: set by the harness, never by a request

    def handle(self, data: bytes) -> dict:
        t = self._clock()
        d = self.enforcer.check(data, t)
        result = {"error": None, "effect": "none", "output": ""}
        if d.allow:
            try:
                result = self._adapter.exec(*sign(self._key, d.call, self._clock()))  # a C1 judge may have taken longer than the MAC lives
            except Exception:  # the tool may have run, so the effect is not claimed to be none
                d.allow, d.reason, result["effect"] = False, "E_INTERNAL", "unknown"
        # Names outside the registry are free text a model chose, so they are not logged.
        tool, op = (d.call["tool"], d.call["op"]) if d.call and (d.call["tool"], d.call["op"]) in OPS else (None, None)
        self._audit({"ts": t, **self._context, "chain_gids": d.chain_gids, "tool": tool, "op": op, "decision": "allow" if d.allow else "deny",
                     "reason": d.reason, "latency_us": d.latency_us, "effect": result["effect"]})
        return {"allow": d.allow, "reason": d.reason, **result}


def jsonl_writer(path) -> Callable[[dict], None]:
    def write(line: dict) -> None:
        with open(path, "a") as f:
            f.write(json.dumps(line) + "\n")
    return write


def create_app(gateway: Gateway, revocation=None) -> FastAPI:
    app = FastAPI()

    @app.post("/v1/call")
    async def call(request: Request):
        try:
            result = gateway.handle(await request.body())
        except Exception:  # audit failure: nothing is reported as allowed, and the tool may have run
            result = {"allow": False, "reason": "E_INTERNAL", "error": None, "effect": "unknown", "output": ""}
        return JSONResponse(result, status_code=200 if result["allow"] else 403)

    @app.post("/revoke")
    async def revoke(request: Request):
        ok = revocation is not None and revocation.apply(await request.body(), gateway._clock())
        return JSONResponse({"applied": ok}, status_code=200 if ok else 400)

    return app
