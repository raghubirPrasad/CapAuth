"""Benchmarks E3-E5 (SPEC §13). Timing runs only after gate G5, with Low Power Mode off."""
import contextlib
import subprocess
import threading
import time

import uvicorn

from ..eval import gates


def power() -> dict:
    """The macOS power settings that change timings; recorded in the manifest of every timing run."""
    settings = subprocess.run(["pmset", "-g"], capture_output=True, text=True).stdout.split("\n")
    battery = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    mode = next((line.split()[1] for line in settings if line.split()[:1] in (["powermode"], ["lowpowermode"])), None)
    return {"mode": {"0": "automatic", "1": "low power", "2": "high power"}.get(mode, mode), "low_power": mode == "1",
            "source": "AC" if "AC Power" in battery else "battery" if "Battery Power" in battery else "unknown"}


def require_timing_conditions() -> dict:
    """Refuses to time anything before G5 or in Low Power Mode, which slows every measurement."""
    if not (gates.DIR / "G5.ok").exists():
        raise SystemExit("timing runs only after gate G5 (SPEC §12)")
    if (p := power())["low_power"]:
        raise SystemExit("Low Power Mode is on: turn it off before timing runs (SPEC §13)")
    return p


def main(run_id: str | None = None) -> str:
    """E3, E4 and E5 into results/<run_id>/bench/, a new run unless one is named."""
    from ..eval import manifest
    from ..keys import SECRETS
    from . import e3_delegation, e4_latency, e5_revocation
    settings = require_timing_conditions()
    if run_id is None:
        run_id = manifest.new_run()
        manifest.write(run_id, kind="bench")  # before the first timing, so a failed run still says what it is
    elif not (manifest.RESULTS / run_id / "manifest.json").is_file():
        raise SystemExit(f"results/{run_id} has no manifest")
    run = manifest.RESULTS / run_id
    summary = {"e3": e3_delegation.run(run, secrets_dir=SECRETS), "e4": e4_latency.run(run, secrets_dir=SECRETS),
               "e5": e5_revocation.run(run, secrets_dir=SECRETS)}
    # under its own key: the commit and power settings of the timing, next to those of the replay in the same run
    manifest.add(run_id, bench={"power": settings, "git_commit": gates.git("rev-parse", "HEAD"), "git_dirty": bool(gates.git("status", "--porcelain")), **summary})
    return run_id


@contextlib.contextmanager
def serve(app, port: int):
    """Run an ASGI app on 127.0.0.1:port in a thread for the duration of the block."""
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise SystemExit(f"could not start a server on 127.0.0.1:{port}")
            time.sleep(0.01)
        yield server
    finally:
        server.should_exit = True
        thread.join()
