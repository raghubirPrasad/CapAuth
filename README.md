# CapAuth

Capability broker for tool-using LLM agents (BITS F463 Phase II). What and why: `docs/PRD.md`. How: `docs/SPEC.md`.
Where the code had to interpret the SPEC: `docs/DECISIONS.md`.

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

Shortcut debt (`/ponytail-debt`, 4 Dec, before the `v1.0` tag): none. No `shortcut:` marker is left in the code.

Known open items at `v1.0`. None changes an allow or deny decision in the experiments; each is fixed only on a later branch, test first:
- The replay caches and the revocation sequence live in process memory, so after a broker or adapter restart a captured request can be replayed within the clock skew.
- The D5 `in`-against-`in` subset check is quadratic and runs before the signature checks, so a large forged request costs seconds of broker time.
- The adapter decodes the whole body before its MAC check and has no size cap; it follows symlinks inside its sandbox; policy `eq` file paths are not canonicalised.
- Audit items 10-19 (28 Nov `/ponytail-audit`): the recording hash misses `constraints.py`, `grant.py`, `encoding.py` and `broker/decide.py`; `CAPAUTH_PROPERTY_EXAMPLES` can lower property-test sizes inside G2; `live.tables` repeats replay's labelling rules; `dl.BACKEND` is never read; `policy.py` hard-codes the integer arguments; no test ties the adapter's `TOOLS` to `registry.OPS`; the decide-purity test checks imports only; `gen_crafted` repeats its path walk; E4's timing loop copies E3's; the throwaway-key Harness fixture is copied across the test files.
