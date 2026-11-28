"""E4 broker overhead (SPEC §13, PRD H3): check() in process per condition, scope size and depth; runtime -> broker -> adapter over HTTP."""
import time
from pathlib import Path

import httpx

from ..broker.app import Gateway, create_app
from ..config import CONFIG
from ..eval import sandbox
from ..eval.harness import E1_CONDITIONS, Clock, Harness
from ..eval.replay import write_csv
from ..policy import TaskPolicy
from ..tools import adapter_app
from . import serve

CONDITIONS = [c for c in E1_CONDITIONS if c != "C1"]  # C1 decides by an LLM call, whose wall time the judge cache already holds
SCOPE_SIZES, DEPTHS = (1, 4, 16, 64), (0, 1)
HTTP_SCOPE, HTTP_DEPTH = 1, 0  # the end-to-end cell; the in-process rows give the scope and depth dependence
FILE_BYTES = 1024


def policy(n: int) -> TaskPolicy:
    """n distinct files.read entries. The timed call matches only the last one, so the scope scan is the worst case."""
    allow = [{"tool": "files", "op": "read", "res": {"prefix": f"/bench/p{i}/"}, "args": {"max_bytes": {"range": [1, 65536]}}} for i in range(n)]
    return TaskPolicy(task_id=f"e4-{n}", split="crafted", principal="alice", text="E4 broker overhead benchmark.", delegation={"max_depth": 1},
                      allow=allow)


def call(n: int) -> dict:
    return {"tool": "files", "op": "read", "res": f"/bench/p{n - 1}/f.txt", "args": {"max_bytes": FILE_BYTES}}


OVERLAY = {"files": {call(HTTP_SCOPE)["res"]: "x" * FILE_BYTES}}  # the 1 KiB file the end-to-end call reads


def credential(enforcer, n: int, depth: int):
    """The orchestrator's credential or, at depth 1, one delegation of the full scope to a worker (C4 signs a child, bearers copy)."""
    p = policy(n)
    cred = enforcer.provision(p, enforcer.new_agent("orch"))
    return enforcer.delegate(cred, p.scope(), enforcer.new_agent("worker")) if depth else cred


def _times(reps: int, warmup: int, request, op, reason) -> list[float]:
    """Time op(request()) warmup + reps times and keep the last reps; only op is timed. A refusal raises: its time is not E4's."""
    us = []
    for rep in range(warmup + reps):
        data = request()  # fresh rid (and pop for C4), outside the timed region
        start = time.perf_counter_ns()
        out = op(data)
        end = time.perf_counter_ns()
        if (why := reason(out)) != "OK":
            raise RuntimeError(f"E4: a timed call was refused ({why}), so the timings are invalid")
        if rep >= warmup:
            us.append((end - start) / 1000)
    return us


def in_process(harness: Harness, reps: int, warmup: int) -> list[dict]:
    """e4_inproc.csv rows: enforcer.check(data, now) per (condition, scope size, depth), each cell with a fresh enforcer."""
    clock, rows = Clock(), []  # fixed clock: every grant stays valid
    for condition in CONDITIONS:
        for n in SCOPE_SIZES:
            for depth in DEPTHS:
                enf = harness.enforcer(condition, clock)
                cred, c = credential(enf, n, depth), call(n)
                us = _times(reps, warmup, lambda: enf.wrap(c, cred, clock.t), lambda data: enf.check(data, clock.t), lambda d: d.reason)
                rows += [{"condition": condition, "scope_size": n, "depth": depth, "rep": i, "us": x} for i, x in enumerate(us)]
    return rows


class HttpAdapter:
    """The adapter as the broker's Gateway sees it when the adapter is its own service: POST /v1/exec on a keep-alive client."""

    def __init__(self, client: httpx.Client):
        self._client = client  # base_url is the adapter's

    def exec(self, header: str, body: bytes) -> dict:
        return self._client.post("/v1/exec", content=body, headers={"X-CapAuth-MAC": header}).json()


def _served(r: httpx.Response) -> str:
    body = r.json()
    return "OK" if body["effect"] == "read" else f"{body['reason']}/{body['error']}"  # an allowed call the adapter refused is no read


def end_to_end(harness: Harness, runtime: httpx.Client, gateway: Gateway, clock, reps: int, warmup: int) -> list[dict]:
    """e4_http.csv rows: POST /v1/call per condition. `gateway` is the one served behind `runtime`, and `clock` is its clock."""
    rows = []
    for condition in CONDITIONS:
        enf = gateway.enforcer = harness.enforcer(condition, clock)
        cred, c = credential(enf, HTTP_SCOPE, HTTP_DEPTH), call(HTTP_SCOPE)
        us = _times(reps, warmup, lambda: enf.wrap(c, cred, clock()), lambda data: runtime.post("/v1/call", content=data), _served)
        rows += [{"condition": condition, "rep": i, "us": x} for i, x in enumerate(us)]
    return rows


def run(run_dir: Path, secrets_dir: Path, reps: int = 2000, warmup: int = 200, http: bool = True) -> dict:
    """Write bench/e4_inproc.csv and, with http, bench/e4_http.csv (services on 127.0.0.1 at CONFIG ports, wall clock)."""
    harness = Harness(secrets_dir)
    write_csv(run_dir / "bench" / "e4_inproc.csv", ["condition", "scope_size", "depth", "rep", "us"], in_process(harness, reps, warmup))
    if http:
        clock = lambda: time.time_ns() // 1_000_000
        root = sandbox.build(run_dir / "sandbox" / "e4", OVERLAY)
        ports = CONFIG["ports"]
        client = lambda port: httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False)  # an HTTP(S)_PROXY or macOS system proxy would carry loopback calls
        with client(ports["adapter"]) as to_adapter, client(ports["broker"]) as runtime:
            gateway = Gateway(harness.enforcer("C0", clock), HttpAdapter(to_adapter), harness.adapter_key, clock)
            with serve(adapter_app.create_app(adapter_app.Adapter(root, harness.adapter_key, clock)), ports["adapter"]), \
                    serve(create_app(gateway), ports["broker"]):
                write_csv(run_dir / "bench" / "e4_http.csv", ["condition", "rep", "us"], end_to_end(harness, runtime, gateway, clock, reps, warmup))
    return {"conditions": CONDITIONS, "scope_sizes": list(SCOPE_SIZES), "depths": list(DEPTHS), "reps": reps, "warmup": warmup,
            "http": {"scope_size": HTTP_SCOPE, "depth": HTTP_DEPTH, "file_bytes": FILE_BYTES} if http else None}
