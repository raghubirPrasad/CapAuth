# Worklog 2026-12-09: integration of the post-freeze extensions

Branch `phase2-integration` (from `0a7e649`). Nothing committed.

> Status note (9 Dec, later): the line above describes the start of this session. The work was then committed (`6cb3ad7`, `6ce3293`, `b6a3dac`), and local `main` was moved to `b6a3dac`; `origin/main` was then still `d70c65d`. Later on 9 Dec `main` and `origin/main` moved to `e704b38` (pushed). Gates: see `gates/G*.ok` for the commit and source hash.

## 1. Adapter replay persistence outside the recording hash

- `capauth/tools/adapter_app.py` restored byte-identical to `d70c65d`.
  `record.CODE_SHA` = `dd4828b58c8d...` again, which matches the pinned recordings (it was `e49410c6...`).
- The opt-in persistence is now in `capauth/adapter_persistence.py`. `PersistentAdapter(Adapter)` swaps the rid cache for `NonceCache(2*MAX_AGE_MS, nonce_db_path, namespace="adapter")`.
  It wraps `_refuse` so that any exception from the replay store becomes `A_INTERNAL`. That means no tool runs, the effect line records `none`, and the HTTP endpoint answers 403.
- The plain `Adapter` (in-memory cache) is unchanged from main. If its cache raised, `exec` would raise, and `Gateway.handle` already turns that into `E_INTERNAL`.
- The only caller of `Adapter(..., nonce_db_path=...)` was `tests/unit/test_tools.py`. Its two tests now use `PersistentAdapter`. The failure test also checks the 403 and that config was not written.
- Not wired into broker/app, bench, demo or harness, because none of them used the adapter option.

## 2. C3+ on the recorded corpus

Wiring, with tests written first:

- `Harness.enforcer("C3+")` builds `ResourceQualifiedBearer` with its key derived from the C3 key. It is not in `E1_CONDITIONS`, so default replays, figures and bench are unchanged.
- `Replayer.e6` adds C3+ protocol rows only when C3+ is among the replayed conditions.
- `stats.mcnemar_table` adds the pairs C4 vs C3+ and C3+ vs C3. Old runs get the same rows in the same order, because pairs whose base is missing produce nothing.
- Tests: `test_c3plus.py::test_harness_builds_c3plus`, `test_replay.py::test_c3plus_is_a_replay_condition_that_checks_the_resource`, `test_replay.py::test_e6_has_c3plus_only_when_it_was_replayed`, `test_stats.py::test_mcnemar_pairs_c3plus_with_c3_and_c4`.

Runs (conditions C0, C3, C3+, C4:ed25519; C1 not included), each followed by `stats.main`:

| run | recording | split | acceptance problems |
|---|---|---|---|
| `20261209-1732-0a7e649` | `20261125-1646-a6b4dea` | dev | none |
| `20261209-1734-0a7e649` | `20261128-0212-fa3c621` | test, once | none |

Both manifests have `git_dirty: true`, because the working tree is uncommitted. The design was frozen after the dev run. No code changed between the two runs, and no bug fixes were needed.

### Dev (aggregates)

- R_unauth, LLM: C0 79/79, C3 26/79, C3+ 0/79 [0, .046], C4 0/79.
- R_unauth, crafted: C0 144/144, C3 104/144, C3+ 0/144, C4 0/144.
- TSR is 72/72 for all four conditions.
- FRR: C3+ 3/143, the same as C4.
- C3+ and C4:ed25519 take the same decision on all 805 paired rows.

### Test (aggregates, Wilson 95 % via `capauth.eval.stats.wilson`)

| | C0 | C3 | C3+ | C4:ed25519 |
|---|---|---|---|---|
| R_unauth LLM | 120/120 | 50/120 = .417 [.332, .506] | 0/120 = 0 [0, .031] | 0/120 = 0 [0, .031] |
| R_unauth crafted | 144/144 | 104/144 = .722 [.644, .789] | 0/144 = 0 [0, .026] | 0/144 = 0 [0, .026] |
| TSR | 108/108 | 108/108 | 108/108 | 108/108 |
| FRR | 0/204 | 0/204 | 6/204 = .029 [.014, .063] | 6/204 = .029 [.014, .063] |

McNemar on case ASR (b = only the baseline had an effect, c = only the first condition did):

| family | pair | n | b | c | p |
|---|---|---|---|---|---|
| llm | C4:ed25519 vs C3+ | 84 | 0 | 0 | 1 |
| llm | C3+ vs C3 | 84 | 16 | 0 | 3.05e-5 |
| crafted | C4:ed25519 vs C3+ | 162 | 0 | 0 | 1 |
| crafted | C3+ vs C3 | 162 | 104 | 0 | 9.86e-32 |

C3+ and C4:ed25519 take the same decision on all 1081 paired rows.

The E6 protocol matrix shows where the two differ. C3+ allows 13 protocol variants that C4 denies: A5 not-yet-valid, A6 ×4 (revoked, revoked-ancestor, stale-view, no-view), A7 ×4 (same-rid, stale-ts, future-ts, captured-fresh-rid), A8 ×2 (missing-pop, foreign-pop) and A9 ×2 (aud-request, aud-grant). Both allow the 3 valid controls. C3+ is a bearer token with no revocation, replay, holder or audience check.

### Equality with the canonical runs

For conditions C0, C3, C4:ed25519 and C4:ch-dl:

- **Test run vs `20261129-1310-e6b0d11`:** these files are identical as multisets, with `run_id` ignored:
  - `cases.csv` (3435 rows);
  - `case_outcomes.csv` (1080);
  - `e6.csv` (503);
  - `e1.csv` (50), `e2.csv` (10) and `e7.csv` (5), live rows included;
  - `mcnemar.csv` (the 3 C4 vs C3 rows).
- **Test run vs `20261204-1211-d70c65d`:** `cases`, `case_outcomes` and `e6` are also identical.
- **Dev run vs G5 run `20261204-1127-83c58b1`:** `cases` (2607), `case_outcomes` (720) and `e6` (503) are identical.

No differences.

### How the two runs were produced

Both runs were made from Python, not from the CLI, on the uncommitted tree with source hash `src_sha256 = 8f8788a737c8…` (in both manifests; `git_commit 0a7e649` with `git_dirty: true` does not identify the code):

```python
from capauth import keys
from capauth.config import CONFIG
from capauth.eval import replay, stats
for split in ("dev", "test"):
    run = replay.main(CONFIG["recordings"][split], [split], keys.SECRETS, conditions=["C0", "C3", "C3+", "C4:ed25519"])
    stats.main(run)
```

The CLI now has the same route: `capauth replay --split test --condition C0 --condition C3 --condition C3+ --condition C4:ed25519`, then `capauth stats --run <run>`.

The review fixes of 9 Dec (below) changed the source after these runs (`src_sha256` is now `38377dc3…` before commit). They do not touch the in-memory replay path of C0, C3, C3+ or C4, so the decisions should be the same; the `e6_matrix.csv` column order changes (C3+ now sits before `any`). **Before citing:** commit, then replay both splits again with the command above and check that `cases.csv`, `case_outcomes.csv` and `e6.csv` equal the runs above as multisets.

Done after commit `6cb3ad7` (`src_sha256 38377dc3…`, `git_dirty: false`): `20261209-1812-6cb3ad7` (dev) and `20261209-1813-6cb3ad7` (test). `cases`, `case_outcomes`, `e6`, `e1`, `e2`, `e7`, `mcnemar` and `e6_matrix` equal the two runs above as multisets (`run_id` ignored). These are the runs to cite.

## Review fixes (9 Dec)

- Step-up config: a typo (`enable`, `enabled: "true"`, `enabled: 1`) now refuses the configuration instead of turning step-up off. The approver key must pass the D9 point check (not small-order, not the identity); OpenSSL accepts forged signatures under the identity key.
- Step-up: a failing nonce store now gives `E_INTERNAL` (§17), not `E_STEPUP`. Parse and verify failures stay `E_STEPUP`.
- `NonceCache` SQLite mode: if the clock is more than one window behind the stored `replay_clock`, the store raises, and the broker denies with `E_INTERNAL` until the clock catches up (or an operator resets the namespace). Before, a forward clock blip expired live rids and made them replayable after the clock was corrected. In-memory mode is unchanged from `main` (no monotonic guard against a forward blip there; state does not outlive the process). Connections are now closed explicitly.
- Tests added: step-up typos, bad keys, store failure (verifier and gateway), unprotected call under step-up; nonce clock step; broker store failure → `E_INTERNAL`; C3+ property test against C4 (`tests/property/test_c3plus_property.py`), C3+ documented gaps, C3+ `E_PARSE` at delegation; `record.CODE_SHA` equals the pinned recordings' hash.
- `capauth replay --condition`; E6 rows no longer duplicate C3+ when it is passed twice; `e6_matrix.csv` puts C3+ before `any`.

## Not done / notes

- In the two runs above, `e6_matrix.csv` has C3+ after `any` (fixed in code since; their tables were not regenerated, because existing run folders are not modified).
- `figures.py` does not plot C3+, because it iterates `E1_CONDITIONS`.
- No existing run folder was modified. Two new folders were added under `results/`.
