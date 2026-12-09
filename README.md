# CapAuth

Capability broker for tool-using LLM agents (BITS F463 Phase II). What and why: `docs/PRD.md`. How: `docs/SPEC.md`.
Where the code had to interpret the SPEC: `docs/DECISIONS.md`.

## Current project handover

- [Project handover](docs/PROJECT_HANDOVER.md) — branch state, completed extensions, current priorities, and safe continuation steps.
- [Architecture](docs/ARCHITECTURE.md) — current implementation path, trust boundaries, and extension points.
- [Verified results](docs/VERIFIED_RESULTS.md) — historical E1–E7 findings and separately reported extension evidence.
- [Prompt templates](PROMPTS.md) — reusable, evidence-first continuation prompts with authorship and security limits.
- [Educational LaTeX reference](docs/educational-reference/README.md) — a disclosed AI-generated example ZIP for study and Overleaf import; not the Phase II submission.

    make setup     # venv, dependencies (needs Homebrew libsodium), model, keys
    make test      # unit, property and conformance tests
    .venv/bin/capauth corpus --split dev
    .venv/bin/capauth record --split dev          # calls the model; resume with --run <id>
    .venv/bin/capauth replay <recordings run id>  # never calls the model
    .venv/bin/capauth spotcheck                   # draws the labels a person checks before G5
    .venv/bin/capauth spotcheck --check NAME      # checks them blind: label hidden, answer i or o
    .venv/bin/capauth gate 4                      # earns G1..G4 on the committed code
    make live                                     # closed-loop runs on the test split; calls the model, pin the run in config.yaml
    make bench RUN=<replay run id>                # E3-E5 timing into that run, after G5 and with Low Power Mode off
    make all                                      # test, replay, bench, stats, figures into one results folder; never calls the model
    make demo                                     # the demo as a local web page on http://127.0.0.1:8720/; only its Live agent step calls the model, on Run

Release status. There is no `v1.0` release and no `v1.0` tag; the only tag is `prerun-freeze`. On 9 Dec local `main` was moved to the integration commit `b6a3dac` of `phase2-integration`; `origin/main` is still the 4 Dec freeze commit `d70c65d` (the integration is not pushed). Gates G1-G5 are earned again after every code change; `gates/G*.ok` records the commit and source hash of the latest earning (the first integration earning, `6ce3293`, source `38377dc3`, predates the 9 Dec audit fixes below). The run of record is `results/20261129-1310-e6b0d11` (commit `e6b0d11`, source hash `fc7aca2a`), the same source hash as the 4 Dec freeze commit `d70c65d`. The 4 Dec `make all` attempt (`results/20261204-1211-d70c65d`) holds replay tables only, with no bench results or figures. `results/20261209-2002-b6a3dac` is a second partial `make all` attempt (battery, Low Power Mode; replay tables only), not a result. `v1.0` waits for a full `make all` on mains power with Low Power Mode off.

Shortcut debt (`/ponytail-debt`, 4 Dec freeze baseline): none. No `shortcut:` marker was left in the code at that checkpoint.

Open items recorded at the freeze baseline. The later extension adds opt-in SQLite replay persistence, but the default remains in-memory and revocation state remains process-local:
- Without configuring durable replay storage, a captured request may be replayed after a broker or adapter restart while its timestamp remains acceptable.
- The D5 `in`-against-`in` subset check is quadratic and runs before the signature checks, so a large forged request costs seconds of broker time.
- The adapter decodes the whole body before its MAC check and has no size cap; it follows symlinks inside its sandbox; policy `eq` file paths are not canonicalised.
- Audit items 10-19 (28 Nov `/ponytail-audit`): the recording hash misses `constraints.py`, `grant.py`, `encoding.py` and `broker/decide.py`; `CAPAUTH_PROPERTY_EXAMPLES` can lower property-test sizes inside G2; `live.tables` repeats replay's labelling rules; `dl.BACKEND` is never read; `policy.py` hard-codes the integer arguments; no test ties the adapter's `TOOLS` to `registry.OPS`; the decide-purity test checks imports only; `gen_crafted` repeats its path walk; E4's timing loop copies E3's; the throwaway-key Harness fixture is copied across the test files.

The post-freeze extensions (from `phase2-final-extensions`, integrated on 9 Dec on `phase2-integration`, now also on local `main`) add an opt-in C3+ comparator, exact-call step-up approval, and optional SQLite-backed replay state. These are post-freeze extensions; they do not change or retroactively validate the frozen E1–E7 run. None of them is in `docs/SPEC.md` yet: the proposed SPEC text is in `docs/proposals/`, and the engineering choices are in `docs/DECISIONS.md` items 53 onward. See the handover and evidence documents for current implementation limits and the recorded verification status.

Audit fixes, 9 Dec (code; regression tests added with them):
- A non-empty step-up block without `enabled` refuses the configuration; before, it turned step-up off silently (P1).
- A SQLite replay-state file is created owner-only (mode `0600`); a file open to group or others, a folder group or others can write, and a symlink are refused (P2).
- `make all` checks that `G5.ok` exists and Low Power Mode is off before it replays, not only before the benchmarks, so a refusal leaves no partial run.
- `capauth replay` with both `C4:ch-dl` and `C4:ed25519` in its condition list no longer reports a false acceptance problem for ch-dl, and its ch-dl decisions on the recorded calls are compared with ed25519 too.
- A failed recording or live run prints the exception type only, never its text, which may quote a call (logging rule).
- Replay manifests record `ollama_server`, copied from the manifest of the recording they replay.

C3+ corpus results (replay only, post-hoc): `results/20261209-1812-6cb3ad7` (dev) and `results/20261209-1813-6cb3ad7` (test); numbers in `docs/VERIFIED_RESULTS.md` and `docs/proposals/P3-c3plus-comparator.md`. The run of record for E1-E7 is unchanged. SPEC/PRD wording that differs from the code or the results is listed, not applied, in `docs/proposals/P4-spec-prd-errata.md`.
