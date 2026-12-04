> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p02-spec-patch (plan R3-02; DECISIONS D08), 4 Dec 2026

Output: `research_phase2/07_proposals/spec_prd_patch.md` (folder created).
Scratch: `<scratchpad>/phase2/r3/p02-spec-patch/`, containing `current_lines.txt`, `check_current.py`, `check_current.out` and `docs_sha_before.txt`.

## What I did

1. Read `PROJECT_STATUS.md` and `DECISIONS.md` (D02, D03, D04, D08, D14, D18, D19).
2. Read the named inputs: `04_testing/test_plan.md` §6-§7; `04_testing/security_review/crypto_findings.md` F1, F2, F5, F6, F7, F17-F19; `03_mathematics/mathematical_formulation.md` (CON-4/5, BRK-1..5, MAC, AD, metrics, mismatch register M1-M30); `00_context/contradictions.md` C01-C03 and C15-C29. Also read `04_testing/security_review/round1_findings.md` F1, F2, F6, F7, F9 and the paper notes for AgentCap, Progent and AAT.
3. Read `docs/SPEC.md`, `docs/PRD.md` and `docs/DECISIONS.md` in full, read-only.
4. Opened every code and test pointer used in Part A:
   - broker: `decide.py`, `nonce_cache.py`, `revocation.py`, `app.py`;
   - chains: `macaroon.py`, `ed25519.py`; chameleon: `base.py`, `ec.py`;
   - `constraints.py`, `grant.py`, `encoding.py`, `tools/registry.py`, `tools/adapter_app.py`;
   - enforcers: `base.py`, `c3_scoped.py`, `c4_capability.py`;
   - eval: `harness.py`, `replay.py` (clock lines), `gen_crafted.py` (protocol list and helpers), `metrics.py`, `stats.py` (e2), `gates.py`, `record.py` (`_recording_code`, `questions`), `live.py` (load, tables), `spotcheck.py` (grep), `labeler.py` (l.70-92);
   - `cli.py`, `bench/__init__.py`, `bench/e5_revocation.py` (seq, modes);
   - `policy.py` l.80-95, `Makefile`, `README.md` (grep);
   - `gen_corpus.py` payload style labels only (l.228-239);
   - tests: `test_conformance.py` l.1-60, `test_constraints.py` l.45-60 and l.96-104, `test_broker.py` l.96-118, l.180-190, l.258-280, `test_encoding.py` l.17-20, `test_grant.py` l.26-37.
5. Read from run `20261129-1310-e6b0d11`: `manifest.json`; `tables/e1.csv`, `e2.csv`, `e3.csv`, `e4.csv`, `e5.csv`, `e6_matrix.csv`, `e7.csv`, `mcnemar.csv`. Aggregated `cases.csv` and `live_cases.csv` for malformed calls, grouped only by condition, decision and reason over rows with `kind = call` and `label_reason = malformed`. No call text or argument values were printed.
6. Wrote the patch:
   - Part A: 36 CURRENT/PROPOSED hunks covering D08 rows 1-12 (row 12 BLOCKED on D01), plus AX1-AX4 for C17, C20, M13 and docs/DECISIONS 19;
   - Part B: three CONDITIONAL designs (B1 step-up, B2 C3+, B3 restart rules);
   - Part C: 11-row PRD-vs-results table;
   - Part D: how it was checked.
7. Checked every CURRENT block against the docs by script (36/36 match), and confirmed the docs' sha256 is unchanged.

## Commands run (all read-only outside research_phase2/ and scratch)

- `cat`, `sed -n`, `awk` and `grep` on the files above. Every grep left out `capauth/eval/corpus`.
- `git rev-parse --short HEAD` → `83c58b1`; `git rev-parse --short prerun-freeze^{commit}` → `fa3c621`; `git show fa3c621:capauth/eval/gates.py` (l.95-106); `git status --short`.
- `shasum -a 256 docs/SPEC.md docs/PRD.md docs/DECISIONS.md`, before and after: equal.
- `.venv/bin/python` (`PYTHONDONTWRITEBYTECODE=1`): E1 per-family sums from `e1.csv`; E3 ch-dl/ed25519 and ch-ec/ed25519 median ratios; manifest keys; malformed-call counts; `check_current.py` (with `-I`).
- No pytest run (not needed). No LLM call, no network, no install. Nothing written to `capauth/`, `docs/`, `tests/`, `demo/`, `results/`, `gates/`, `config.yaml` or `.git`.

## Findings worth the team's attention

- **D04 wording is inaccurate.** Replay does not "inject recorded times". It uses `Clock()` from `EPOCH_MS` = 1 Jan 2026 UTC plus 1000 ms per step (`harness.py:20`, `replay.py:60,70`). The risk D04 names is still real:
  - a wall-clock boot epoch would deny every replayed C4 request;
  - an injected-clock boot epoch with the exact rule would deny the first 29 steps of every run;
  - the one-clock rule would change crafted `not-yet-valid` from `E_TIME` to `E_SKEW`.

  Hence `boot_ms` must default to None outside HTTP processes. See patch B3.
- The macaroon "two vs three" contradiction also touches SPEC §2.1 l.70 (A7 replay row). That line is not listed in D08 row 1; it is added as hunk A1b.
- E5 runs only `c4_default_mode` (ed25519; `bench/e5_revocation.py:104-105`). That contradicts PRD l.71 ("`ch-ec` runs in every experiment that Ed25519 runs in"). Minor; Part C row C7.
- H4 "one to two orders" is contradicted: ch-dl/ed25519 is 295-458× by e3.csv medians. H3 fails at scope 64 in both modes; ch-ec depth 0 p95 is 1008.6 µs.
- No test pins the TTL-only skip of D4's revoked-set check (`decide.py:89`). `test_broker.py:262-267` only pins the mode → limit mapping.

## UNVERIFIED

- The 144 malformed rows all have `effect = none` (a10's claim; the effect column was outside my allowed columns).
- The C3 50/50 A2 split (r05's count; not re-aggregated, because pairing needs case keys).
- libsodium `is_valid_point` semantics: text follows the code docstring and a03 F6e.
- Paper facts in A11a-A11c: from the a02a/a02b notes; papers not re-read.
- Whether any policy uses a `res` constraint kind that C3+ cannot render (corpus not opened).
- Steps per recorded run (recordings not opened).
- Every "expected unchanged" statement in Part B, and the E4/E5 impact of B3. These need a `make all` on a branch.
- That cbor2's canonical mode is length-first: from `encoding.py:19`, `test_encoding.py:17-20` and docs/DECISIONS 1. The coincidence with §4.2.1 for text keys is my own reasoning; cbor2 internals were not read.
