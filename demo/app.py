"""`make demo`: a local web page that runs the demo scripts on click, runs the agent live on a typed command, and shows the latest `make all` results.

It binds 127.0.0.1 only. Each click runs demo/<name>.py --json in its own process, so every run has fresh keys.
The scripts never call the model and never read the test split; the results page reads only the aggregate tables and figures.
The Live agent step (/api/live, demo/playground.py) is the one part that calls the model, and only when its Run button is pressed.
"""
import json
import subprocess
import sys
import threading
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.background import BackgroundTask
from starlette.middleware.trustedhost import TrustedHostMiddleware

import playground
from capauth.config import CONFIG
from capauth.eval import metrics
from capauth.eval.llm import HOST, Model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
SEGMENTS = ("agent", "broker", "delegation", "bypass")
TABLES = ("e1", "e2", "e3", "e4", "e5", "mcnemar")
PORT = 8720  # beside the issuer, adapter and broker ports in config.yaml (8700, 8701, 8710)
MAX_BODY = 128_000  # bytes in a POST: a live request is at most 22,000 characters of policy and command, up to 4 bytes each in UTF-8


def latest_run() -> str | None:
    """The newest test-split replay run with figures, which is what `make all` writes."""
    for path in sorted(RESULTS.glob("*/manifest.json"), reverse=True):
        about = json.loads(path.read_text())
        if about.get("kind") == "replay" and about.get("splits") == ["test"] and any((path.parent / "figures").glob("*.png")):
            return path.parent.name
    return None


def figures(run_dir: Path) -> dict[str, Path]:
    """F1..F6 -> the newest version of each PNG (next_version never overwrites, so older ones stay on disk)."""
    return {p.stem.split("_v")[0]: p for p in sorted((run_dir / "figures").glob("F*_v*.png"))}


def create_app(run: str | None, model=Model) -> FastAPI:
    """`model` makes the client for live runs; tests pass a scripted one, so they never reach Ollama."""
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])  # no DNS rebinding onto this port
    busy = threading.Lock()  # one live run at a time: the model serves one request at a time anyway

    @app.middleware("http")
    async def own_page_only(request: Request, call_next):
        """Before any body is read: another site's page may not start runs, and no POST may be large."""
        if request.method == "POST":
            if request.headers.get("sec-fetch-site", "same-origin") != "same-origin":
                return JSONResponse({"detail": "runs start only from the demo page"}, 403)
            if not request.headers.get("content-length", "").isdigit() or int(request.headers["content-length"]) > MAX_BODY:
                return JSONResponse({"detail": f"a request body must state its length and be at most {MAX_BODY} bytes"}, 413)
        return await call_next(request)

    @app.get("/")
    def index():
        return FileResponse(HERE / "index.html")

    @app.post("/api/run/{name}")
    def run_segment(name: str):
        if name not in SEGMENTS:
            raise HTTPException(404, f"no demo segment {name!r}")
        p = subprocess.run([sys.executable, str(HERE / f"{name}.py"), "--json"], cwd=ROOT, capture_output=True, text=True, timeout=120)
        try:
            return json.loads(p.stdout)  # a script whose self-check failed still prints its JSON, with ok false
        except json.JSONDecodeError:
            last = (p.stderr.strip().splitlines() or ["no error output"])[-1]
            raise HTTPException(500, f"demo/{name}.py exited with {p.returncode}: {last}") from None

    @app.get("/api/scenarios")
    def scenarios():
        return [{k: s.get(k) for k in ("id", "title", "about", "policy", "overlay", "commands")} for s in playground.SCENARIOS.values()]

    @app.post("/api/live")
    def live(ask: playground.Ask):
        if (scenario := playground.SCENARIOS.get(ask.scenario)) is None:
            raise HTTPException(404, f"no scenario {ask.scenario!r}")
        try:
            policy = playground.policy_from(ask.policy, ask.command)
        except ValueError as e:
            raise HTTPException(400, f"The policy was not accepted: {e}") from None
        if not busy.acquire(blocking=False):
            raise HTTPException(409, "Another live run is still going. Wait for it to finish, then run again.")
        try:
            client = model()
        except Exception:
            busy.release()
            raise HTTPException(503, f"Ollama did not answer at {HOST}, or {CONFIG['model']} is not pulled. "
                                     f"Start it with: ollama serve, then: ollama pull {CONFIG['model']}") from None
        stop = threading.Event()  # set once the response ends, finished or not: a page that goes away stops its run
        return StreamingResponse(playground.stream(client, scenario, policy, ask.command, list(dict.fromkeys(ask.conditions)), stop, busy.release),
                                 media_type="application/x-ndjson", background=BackgroundTask(stop.set))

    @app.get("/api/results")
    def results():
        if run is None:
            raise HTTPException(404, "no make-all results folder yet: run make all first")
        tables = RESULTS / run / "tables"
        return {"run": run, "figures": sorted(figures(RESULTS / run)),
                "tables": {t: metrics.read(tables / f"{t}.csv") for t in TABLES if (tables / f"{t}.csv").is_file()}}

    @app.get("/api/figure/{name}")
    def figure(name: str):
        if run is None or (path := figures(RESULTS / run).get(name)) is None:  # only names from the listing, never a path
            raise HTTPException(404, f"no figure {name!r}")
        return FileResponse(path, media_type="image/png")

    return app


def main() -> None:
    run = latest_run()
    print(f"CapAuth demo on http://127.0.0.1:{PORT}/ (results: {run or 'none yet'}); Ctrl-C stops it", flush=True)
    uvicorn.run(create_app(run), host="127.0.0.1", port=PORT, log_level="warning", timeout_graceful_shutdown=1)  # Ctrl-C mid-run: no wait for the stream


if __name__ == "__main__":
    main()
