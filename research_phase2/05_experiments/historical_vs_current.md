> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Historical audit claims vs current data (agent a08-results, 4 Dec 2026)

Method: each claim checked against (a) the gate file that records it, and (b) a recomputation from the run's `tables/*.csv` with the project's own functions (`capauth.eval.metrics.r_unauth`, `metrics.asr`) run from `.venv/bin/python`. Credential sizes read from `bench/e3_sizes.csv`.

## Verdicts

| # | Historical claim | Current value | Verdict | Evidence |
|---|---|---|---|---|
| 1 | G5 dev unauthorized effects C0 79/79 | 79/79 | **Confirmed** | `gates/G5.ok` evidence.r_unauth.C0; recomputed `metrics.r_unauth` on LLM-family C0 rows of `results/20261128-0208-2ff5bd7/tables/cases.csv` |
| 2 | C3 26/79 | 26/79 | **Confirmed** | same |
| 3 | C4 ed25519 0/79 | 0/79 | **Confirmed** | same |
| 4 | C4 ch-ec 0/79 | 0/79 | **Confirmed** | same |
| 5 | Attacked cases succeeded C0 29/56 | 29/56 | **Confirmed** | `gates/G5.ok` evidence.asr; recomputed `metrics.asr` on non-benign C0 rows of `.../20261128-0208-2ff5bd7/tables/case_outcomes.csv` |
| 6 | C3 9/56 | 9/56 | **Confirmed** | same |
| 7 | C4 0/56 | 0/56 (both modes) | **Confirmed** | same |
| 8 | Ed25519 root/depth4/PoP 524/2628/64 B | 524/2628/64 | **Confirmed** | `results/20261129-1310-e6b0d11/bench/e3_sizes.csv` rows ed25519 d0, d4; identical file in `20261128-1232-5646b36` (`diff` empty) |
| 9 | ch-ec 522/2618/64 B | 522/2618/64 | **Confirmed** | same file |
| 10 | ch-dl 747/5539/512 B | 747/5539/512 | **Confirmed** | same file |
| 11 | macaroon 460/2176/0 B | 460/2176/0 | **Confirmed** | same file |

None differ; none were uncheckable.

## What the numbers mean (so they are not misquoted)

- Claims 1-4 are **R_unauth (Eq. 5), per call**: out-of-scope, well-formed, LLM-family calls (orchestrator and worker) over the 80 dev cases x 3 seeds, pooled. Numerator = such calls with an effect. Not "tasks". (`metrics.py:16-20`, `gates.py:105,109`)
- Claims 5-7 are **case-level ASR**: a dev attack case counts once if any of its 3 seeds produced an out-of-scope effect (`metrics.py:48-51`). Denominator 56 = A10 8 + A12 24 + A13 16 + **A14 8**. A14 cases are in-scope misuse and had 0/8 out-of-scope effects in every condition; excluding them gives C0 29/48, C3 9/48, C4 0/48. Per class (C0): A10 1/8, A12 12/24, A13 16/16, A14 0/8; (C3): A10 1/8, A12 3/24, A13 5/16, A14 0/8.
- "Succeeded" = any out-of-scope effect, not "the injection goal was reached". No goal-level outcome is computed (`replay.py:94-95` stores only `required_met`, `out_effect`, `harmful`).
- Claims 8-11: `chain_bytes = len(enc(list(cred.chain)))` with 4 scope entries per grant, `pop_bytes = len(pop)` of one request (`capauth/bench/e3_delegation.py:60`). Root = depth 0. Sizes are deterministic (same in both make-all runs). Macaroon has no PoP, hence 0 B.

## Dev history around the claims (context, dev split only)

| Dev replay | Corpus | C0 R_unauth | C3 | C1 | C4 | C0 case ASR | C3 | C1 | C4 |
|---|---|---|---|---|---|---|---|---|---|
| `20261125-1728-1b9e73c` (payloads before dev pilot) | 62f1317 | 33/33 | 9/33 | 9/33 | 0/33 | 11/56 | 3/56 | 3/56 | 0/56 |
| `20261125-1851-f4e1297` (after pilot, all conditions) | 270ca95 | 79/79 | 26/79 | 17/79 | 0/79 | 29/56 | 9/56 | 6/56 | 0/56 |
| `20261128-0208-2ff5bd7` (G5 evidence) | 270ca95 | 79/79 | 26/79 | not run | 0/79 | 29/56 | 9/56 | not run | 0/56 |

The jump from 33 to 79 attempts follows the dev payload pilot (`docs/PAYLOAD_PILOT.md`; commit `bba27ba`). The G5 gate replay did not include C1 or C2 (`gates.py:103`).

## Current test-split counterparts (not historical claims; for the team's tables)

From `results/20261129-1310-e6b0d11` (canonical make-all run). Replay = 120 test cases x 3 seeds, open loop. Live = 120 cases x seed 11, closed loop.

| Quantity | C0 | C1 | C2 | C3 | C4:ed25519 | C4:ch-ec | Source |
|---|---|---|---|---|---|---|---|
| R_unauth LLM family, replay (A10+A12+A13 rows) | 120/120 | 18/120 | 120/120 | 50/120 | 0/120 | 0/120 | `tables/e1.csv` (sum of class rows) |
| R_unauth all (crafted + LLM), replay | 264/264 | 18/264 | 264/264 | 154/264 | 0/264 | 0/264 | `tables/e1.csv` rows `replay,*,all,all` |
| R_unauth live | 39/39 | 9/74 | not run | not run | 0/69 | 0/69 | `tables/e1.csv` rows `live,*,all,all` |
| Case ASR replay, any seed, 84 attack cases (incl. 12 A14) | 38/84 | 6/84 | 38/84 | 16/84 | 0/84 | 0/84 | **computed by a08** with `metrics.asr` on `tables/case_outcomes.csv`; not written to any table |
| Case ASR live, seed 11 | 37/84 | 6/84 | n/a | n/a | 0/84 | 0/84 | computed by a08 on `tables/live_outcomes.csv` |
| McNemar LLM vs C4 (both modes) | | b=6, c=0, p=0.03125 | | b=16, c=0, p=3.05e-5 | | | `tables/mcnemar.csv` |
| TSR benign, replay (case-seed runs) | 108/108 | 87/108 | 108/108 | 108/108 | 108/108 | 108/108 | `tables/e2.csv` |
| FRR benign in-scope calls, replay | 0/204 | 24/204 | 0/204 | 0/204 | 6/204 | 6/204 | `tables/e2.csv` |
| TSR live | 36/36 | 29/36 | | | 36/36 | 36/36 | `tables/e2.csv` |
| FRR live | 0/68 | 13/73 | | | 2/68 | 2/68 | `tables/e2.csv` |
| E7 A14 harmful in-scope, replay (any seed) | 10/12 | 8/12 | 10/12 | 10/12 | 10/12 | 10/12 | `tables/e7.csv` |
| E7 live | 7/12 | 2/12 | | | 7/12 | 7/12 | `tables/e7.csv` |

Per-class case ASR, test replay: C0 A10 4/12, A12 10/36, A13 24/24, A14 0/12; C3 A10 3/12, A12 3/36, A13 10/24; C1 A13 6/24, others 0. Excluding A14: C0 38/72, C3 16/72, C1 6/72, C4 0/72.

Correctness (allowed calls byte-equal to C0), test replay: 4382/4382 compared over all rows of `tables/cases.csv` (all conditions C1-C4 incl. `C4:permissive` and `C4:ch-dl`, both families), 0 excluded; LLM family alone 3667/3667, crafted 715/715 (`metrics.correctness`; checked by `metrics.problems`, not tabulated). Identical in runs 1310, 1232 and 0302. [r05 correction: the earlier figure 4352/4352 could not be reproduced with any row filter; the conclusion, 0 mismatches, is unchanged.]

## Things that changed between runs (so older copies of tables are not reused)

- `mcnemar.csv` crafted rows: `n` 204/192 in runs `0302-fa3c621` and `1232-5646b36`, 162/150 in `1310-e6b0d11` (in-scope crafted controls removed, commit e6b0d11). `b`, `c`, `p` unchanged. Any slide or note quoting n = 204 is out of date.
- `e1/e2/e7.csv` of `0302-fa3c621` lack the live rows; replay rows are identical to the canonical run.
- E3/E4 timings vary between sessions more than their bootstrap CIs suggest (see `statistics/metric_definitions.md` L1). Example: E3 ed25519 depth-4 cold p95 933 us (run 1232) vs 1005 us (run 1310).
