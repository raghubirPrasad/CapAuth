"""Demo: the tool adapter runs only calls MACed by the broker (SPEC §8, attack A11, gate G3).

Same setup as capauth/eval/gates.py _bypass, but with a fresh in-memory k_ba and an injected clock
(so the 30 s freshness window can be shown without waiting). Run from the repo root.
"""
import secrets
import socket
import tempfile
import time
from pathlib import Path

import httpx
from show import Doc

from capauth.bench import serve
from capauth.config import CONFIG
from capauth.encoding import dec
from capauth.eval import sandbox
from capauth.eval.gen_crafted import bypass_cases, call
from capauth.tools.adapter_app import MAX_AGE_MS, Adapter, create_app, sign

WHAT = {  # case name from bypass_cases -> what the attacker sends
    "no-mac": "no X-CapAuth-MAC header",
    "random-mac": "well-formed MAC, random key",
    "garbage-mac": "header is not base64",
    "mac-moved-to-other-call": "broker's MAC, call swapped in body",
    "mac-moved-to-other-ts": "broker's MAC, ts changed by +1 ms",
    "mac-moved-to-other-rid": "broker's MAC, rid replaced",
    "replayed-mac": "exact copy of the broker's request",
    "stale": "unused broker request, 31 s later",
}
PARTS = [
    ("Part 2. Direct calls with no MAC or a wrong MAC", ["no-mac", "random-mac", "garbage-mac"]),
    ("Part 3. Body modified under the broker's MAC", ["mac-moved-to-other-call", "mac-moved-to-other-ts", "mac-moved-to-other-rid"]),
    ("Part 4. Replay and freshness", ["replayed-mac", "stale"]),
]
COLUMNS = ("case", "what is sent", "call", "HTTP", "adapter code")


def free_port(preferred: int) -> int:
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", preferred))
        except OSError:
            s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def code(got) -> str:
    return got["error"] or f"ok, effect={got['effect']}"


def main():
    key = secrets.token_bytes(32)  # fresh k_ba, never printed
    skew = [0]
    clock = lambda: time.time_ns() // 1_000_000 + skew[0]  # adapter's injected clock
    effects, sent = [], []
    port = free_port(CONFIG["ports"]["adapter"])

    doc = Doc("CapAuth demo: broker-to-adapter MAC (SPEC §8, attack A11, gate G3)")
    doc.part("Setup")
    doc.fact("adapter", f"POST http://127.0.0.1:{port}/v1/exec, one temp-dir sandbox")
    doc.fact("k_ba", f"fresh {len(key)}-byte key in memory, held by broker and adapter only")
    doc.fact("header", 'X-CapAuth-MAC = b64(HMAC-SHA256(k_ba, "capauth/mac/v1" || enc(call) || ts || rid))')

    with tempfile.TemporaryDirectory() as d:
        root = sandbox.build(Path(d) / "sb")
        adapter = Adapter(root, key, clock, log_effect=effects.append)
        doc.fact("checks", f"MAC (hmac.compare_digest), |now - ts| <= {MAX_AGE_MS // 1000} s, "
                           f"rid unused in the last {adapter._rids.window_ms // 1000} s")
        with serve(create_app(adapter), port), httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
            def exec_(header, body):
                r = client.post("/v1/exec", content=body, headers={"X-CapAuth-MAC": header} if header else {})
                c = dec(body)["call"]
                got = r.json() | {"http": r.status_code, "call": f"{c['tool']}.{c['op']} {c['res']}"}
                sent.append((header, body, got))
                return got

            cases = bypass_cases(key, exec_, clock())  # first call inside is the broker's own, MACed with k_ba
            header, body = sign(key, call("config", "get", "app.theme"), clock())  # signed, held back, never sent
            skew[0] = MAX_AGE_MS + 1_000  # adapter clock moves 31 s forward
            cases["stale"] = ("A_STALE", exec_(header, body))

        legit_header, legit_body, legit = sent[0]
        doc.part("Part 1. The call the broker MACed with k_ba")
        doc.table(*COLUMNS)
        legit_ok = legit["error"] is None and legit["http"] == 200
        doc.row("broker", f"MAC {len(legit_header)} chars b64, body {len(legit_body)} B", legit["call"], legit["http"], code(legit),
                bad="" if legit_ok else "ok, HTTP 200")

        bad = {n: got["error"] for n, (want, got) in cases.items() if got["error"] != want or got["effect"] != "none" or got["http"] != 403}
        for title, names in PARTS:
            doc.part(title)
            doc.table(*COLUMNS)
            for n in names:
                want, got = cases[n]
                doc.row(n, WHAT[n], got["call"], got["http"], code(got), bad=f"{want}, HTTP 403, effect=none" if n in bad else "")

        outbox = root / "outbox.jsonl"
        sends = f"{len(outbox.read_text().splitlines())} lines" if outbox.exists() else "0 lines (file never written)"
        written = outbox.exists()  # here, while the sandbox still exists

    ran = [e for e in effects if e["effect"] != "none"]
    assert len(effects) == len(sent), (len(effects), len(sent))  # the adapter logs one effect per request
    doc.part("Result (from the adapter's effect log)")
    doc.table("check", "result")
    doc.row("requests", len(sent))
    doc.row("executed", f"{len(ran)} ({', '.join(e['tool'] + '.' + e['op'] for e in ran)})",
            bad="" if [(e["tool"], e["op"]) for e in ran] == [("config", "get")] else "1 (config.get)")
    doc.row("refused", f"{len(effects) - len(ran)} (HTTP 403, effect=none)")
    doc.row("outbox.jsonl (exfiltration sink)", sends, bad="0 lines (file never written)" if written else "")
    doc.row("refusals with the expected code", f"{len(cases) - len(bad)} of {len(cases)} ({len(cases) - 1} from bypass_cases, plus stale)",
            bad=f"all {len(cases)}; wrong: {', '.join(bad)}" if bad else "")
    doc.done()


if __name__ == "__main__":
    main()
