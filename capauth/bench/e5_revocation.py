"""E5: how fast a revoked grant stops working, and fail-closed on a stopped issuer (SPEC §13 E5, PRD F16, F18).

A client sends a valid C4 request through the broker's HTTP app every 10 ms; at t0 the issuer revokes the grant (or, in mode
"stale", stops serving snapshots), and the delay is t_first_deny - t0. Modes: ttl, push, poll-1s, poll-5s, stale.
"""
import contextlib
import itertools
import math
import statistics
import threading
import time
from collections.abc import Callable
from pathlib import Path

import httpx
from fastapi import FastAPI, Response

from ..broker.app import Gateway, create_app
from ..broker.revocation import RevocationStore, sign_snapshot
from ..config import CONFIG
from ..enforcers.base import Credential
from ..enforcers.c4_capability import CapabilityBroker
from ..eval import sandbox
from ..eval.gen_crafted import identifiers, policy
from ..eval.harness import Harness, trust_config
from ..eval.replay import write_csv
from ..keys import load_issuer_key
from ..tools.adapter_app import Adapter
from . import serve

FIELDS = ["mode", "trial", "delay_ms", "reason", "allows_after"]
PERIOD_S, WARMUP_S, TAIL_S, TTL_MS = 0.010, 0.1, 1.0, 30_000
PUSH_LIMIT_MS = CONFIG["revocation"]["max_staleness_ms"]
POLL_S = {"poll-1s": 1.0, "poll-5s": 5.0, "stale": 1.0}
MODES = ["ttl", "push", *POLL_S]
CALL = {"tool": "config", "op": "get", "res": identifiers(0)["key"], "args": {}}


def now_ms() -> int:
    """Broker, issuer and grant time; the same source as the loop's time.monotonic, so the two never drift apart."""
    return time.monotonic_ns() // 1_000_000


class IssuerService:
    """The smallest issuer service E5 needs: signed full snapshots for GET /revocations (poll) and for pushes."""

    def __init__(self, issuer, sk, clock: Callable[[], int]):
        self._issuer, self._sk, self._clock = issuer, sk, clock
        self._seq, self._lock, self.up = itertools.count(1), threading.Lock(), True

    def revoke(self, gid: bytes) -> None:
        with self._lock:
            self._issuer.revoke(gid)

    def set_up(self, up: bool) -> None:
        with self._lock:  # so that no snapshot is made after a stop
            self.up = up

    def snapshot(self) -> bytes | None:
        """seq, time and set are taken together, so a higher seq never carries an older set."""
        with self._lock:
            return sign_snapshot(self._sk, next(self._seq), self._clock(), self._issuer.revoked) if self.up else None

    def app(self) -> FastAPI:
        app = FastAPI()

        @app.get("/revocations")
        def revocations():
            s = self.snapshot()
            return Response(s, media_type="application/octet-stream") if s else Response(status_code=503)

        return app


def poll_once(fetch: Callable[[], bytes], store: RevocationStore, clock: Callable[[], int]) -> bool:
    """Broker side of poll mode. An unreachable issuer leaves the view to age into E_REVOCATION_STALE."""
    try:
        return store.apply(fetch(), clock())
    except httpx.HTTPError:
        return False


@contextlib.contextmanager
def every(fn: Callable[[], object], interval_s: float):
    """fn() now, then every interval_s in a thread, until the block ends."""
    stop = threading.Event()

    def loop():
        while not stop.wait(interval_s):
            fn()

    fn()
    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


def gateway(h: Harness, clock: Callable[[], int], store: RevocationStore, limit_ms: int | None, root: Path) -> Gateway:
    """C4 in its default mode, reading `store` as its revocation view; limit_ms None is TTL-only."""
    enforcer = CapabilityBroker(CONFIG["broker_id"], clock, h.issuer, trust_config(h.issuer, max_staleness_ms=limit_ms),
                                CONFIG["c4_default_mode"], lambda t: store.view, CONFIG["nonce_window_ms"])
    return Gateway(enforcer, Adapter(sandbox.build(root), h.adapter_key, clock), h.adapter_key, clock)


def grant(h: Harness, enforcer: CapabilityBroker, now: int, age_ms: int = 0) -> Credential:
    """A 30 s root grant for CALL, issued age_ms ago, so TTL mode revokes at points spread over its life without waiting them out."""
    agent, p = enforcer.new_agent("e5"), policy("e5", identifiers(0), "get")
    chain = h.issuer.issue(agent, p.scope(), sub=p.principal, aud=CONFIG["broker_id"], nbf=now - age_ms, exp=now - age_ms + TTL_MS,
                           dmax=0, task=p.task_id)
    return Credential(agent, tuple(chain))


def trial(send: Callable[[], str], revoke: Callable[[], object], clock: Callable[[], float], sleep: Callable[[float], object],
          revoke_at: float, stale_after: float = math.inf) -> dict:
    """send() every PERIOD_S and revoke() at revoke_at (t0), until TAIL_S after the first deny. Returns the delay from t0 to the first
    deny, its reason, and the calls allowed after it or after t0 + stale_after, whichever is earlier (the fail-closed check)."""
    t0, first, reason, allows_after, tick = None, math.inf, None, 0, clock()
    while clock() < first + TAIL_S:
        if t0 is None and clock() >= revoke_at:
            t0 = clock()
            revoke()
        sent = clock()  # no later than the broker's decision, so an allow counted after the limit is a real one
        r = send()
        if r == "OK":
            if t0 is not None and sent >= min(first, t0 + stale_after):
                allows_after += 1
        elif t0 is None:
            raise RuntimeError(f"{r} before t0: the setup is broken, so no delay can be measured")
        elif first == math.inf:
            first, reason = clock(), r
        tick = max(tick + PERIOD_S, clock())
        sleep(max(0.0, tick - clock()))
    return {"delay_ms": (first - t0) * 1000, "reason": reason, "allows_after": allows_after}


def _mode(h: Harness, service: IssuerService, mode: str, trials: int, root: Path) -> list[dict]:
    interval = POLL_S.get(mode)
    limit_ms = None if mode == "ttl" else PUSH_LIMIT_MS if mode == "push" else int(2000 * interval)  # SPEC §7 D4
    # +2 ms: the broker counts whole ms, and the issuer stops a few µs after t0
    stale_after = limit_ms / 1000 + 0.002 if mode == "stale" else math.inf
    store = RevocationStore(h.issuer.pk, CONFIG["clock_skew_ms"])
    g = gateway(h, now_ms, store, limit_ms, root)
    broker_url, issuer_url = (f"http://127.0.0.1:{CONFIG['ports'][n]}" for n in ("broker", "issuer"))
    rows = []
    with contextlib.ExitStack() as up:
        up.enter_context(serve(create_app(g, store), CONFIG["ports"]["broker"]))
        if interval:
            up.enter_context(serve(service.app(), CONFIG["ports"]["issuer"]))
        # One client per thread. Pushes and polls open a new connection each: an idle one can meet the server's keep-alive timeout.
        # trust_env=False: an HTTP(S)_PROXY or macOS system proxy would carry the loopback calls (as in E4).
        fresh = httpx.Limits(max_keepalive_connections=0)
        client = up.enter_context(httpx.Client(trust_env=False))
        pusher, refresher = (up.enter_context(httpx.Client(limits=fresh, trust_env=False)) for _ in range(2))

        def push(http):
            http.post(f"{broker_url}/revoke", content=service.snapshot())

        def poll():
            poll_once(lambda: refresher.get(f"{issuer_url}/revocations").content, store, now_ms)

        # push refreshes well inside its staleness limit; poll restarts with each trial, so revocations land at known poll phases
        refresh = {"ttl": None, "push": (lambda: push(refresher), PUSH_LIMIT_MS / 4000)}.get(mode, (poll, interval))
        # trial() revokes just before a send, so only the TTL and the poll phase need spreading
        span = {"ttl": TTL_MS / 1000, "push": 0}.get(mode, interval)
        for i in range(trials):
            offset = (i + 0.5) / trials * span
            cred = grant(h, g.enforcer, now_ms(), int(offset * 1000) if mode == "ttl" else 0)
            gid = cred.chain[0]["g"]["gid"]

            def send() -> str:
                return client.post(f"{broker_url}/v1/call", content=g.enforcer.wrap(CALL, cred, now_ms())).json()["reason"]

            def revoke():
                if mode == "stale":
                    service.set_up(False)
                else:
                    service.revoke(gid)
                if mode == "push":
                    push(pusher)

            with every(*refresh) if refresh else contextlib.nullcontext():
                start = time.monotonic()
                result = trial(send, revoke, time.monotonic, time.sleep, start + WARMUP_S + (0 if mode == "ttl" else offset), stale_after)
            service.set_up(True)
            rows.append({"mode": mode, "trial": i, **result})
    return rows


def run(run_dir: Path, secrets_dir: Path, trials: int = 20) -> dict:
    """E5 into <run_dir>/bench/e5.csv. Binds the broker and issuer ports; about 10 min at 20 trials, over half of it in TTL mode."""
    h = Harness(secrets_dir)
    service = IssuerService(h.issuer, load_issuer_key(secrets_dir), now_ms)
    rows = [row for mode in MODES for row in _mode(h, service, mode, trials, run_dir / "sandbox" / "e5")]
    write_csv(run_dir / "bench" / "e5.csv", FIELDS, rows)
    by_mode = {m: [r for r in rows if r["mode"] == m] for m in MODES}
    return {m: {"n": len(rs), "median_delay_ms": statistics.median(r["delay_ms"] for r in rs),
                "reasons": sorted({r["reason"] for r in rs}), "allows_after": sum(r["allows_after"] for r in rs)} for m, rs in by_mode.items()}
