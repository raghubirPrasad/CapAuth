> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p01-number-sheet (plan row R3-05; DECISIONS D14), 4 Dec 2026

## Files written

- `research_phase2/05_experiments/scripts/number_sheet.py`: the script (about 320 lines). It reads only `results/20261129-1310-e6b0d11/tables/*.csv` and `bench/*.csv` and reuses `capauth.eval.metrics` and `capauth.eval.stats`. It exits 1 on any mismatch with the run's own tables.
- `research_phase2/05_experiments/number_sheet.csv`: 348 rows, with columns claim_id, description, value, numerator, denominator, ci_low, ci_high, method, file, row_key, filter.
- `research_phase2/05_experiments/statistics/statistics_report.md`: the rules used, the overlap check, a cross-check against D14 / PROJECT_STATUS / a08, the clustering table, one table per metric, and the reproduction note.
- Scratch only (not kept): `render_tables.py`, `head.md`, `tail.md`, `clu.md`, `tables.md`, `run1.csv`, `run2.csv` in the scratch folder `phase2/r3/p01-number-sheet/`.

## What I did

1. Read `PROJECT_STATUS.md`, `DECISIONS.md` (D14), `05_experiments/statistics/metric_definitions.md`, `capauth/eval/{metrics,stats}.py`, PRD §8, the SPEC §4.5 reason-code table and the §12 metric lines, and `git show fa3c621:capauth/eval/gates.py` l.80-104 (the G4 rule is at l.102).
2. Checked that importing `capauth.eval.stats` does not read corpus files at import time. Module-level reads: `record.CODE_SHA` (agent/tools/policy/fixtures), the `judge` prompt and `config.yaml`. None is under `capauth/eval/corpus/`.
3. Wrote the script. Contents:
   - R_unauth per source × family × condition.
   - E2 TSR and FRR; TSR_case (`metrics.tsr`, the G4 formula); a worker share of FRR denials.
   - McNemar (`stats.mcnemar_table`).
   - Case ASR for LLM with and without A14, and for crafted.
   - Utility under attack and the `E_NO_CRED` in-scope count.
   - E7.
   - The C3-allow/C4-deny gap on paired (case_id, seed, step) LLM calls, by label, reason and agent; live C4 out-of-scope denials by reason.
   - E3: medians (all modes), decide p95 (ed25519, ch-ec), ratios, and the min/max ratio per metric.
   - E4: C4 in-process p95 at all 16 cells.
   - E6: allowed variants per condition, from the recomputed matrix.
   - H1-H4 verdict rows.
   - Case-cluster bootstrap for R_unauth and FRR of C4, C3 and C1.
   - CHECK rows for e1, e2, mcnemar, e7, e6_matrix, e3 and e4.
4. Ran the script twice. The output was byte-identical: sha256 `423ac5e6bf2ec2ee79de19c29b223abcd39880b1cf3ccf50efb9d268cf4404f7`, 10.90 s and 10.85 s wall, 0 mismatches.
5. Ran an independent closed-form Wilson for two rows (normal quantile, no `binomtest`). It equals the sheet to 12 decimals.

## Commands run (repo root, `.venv/bin/python`, `PYTHONDONTWRITEBYTECODE=1`)

- `ls`/`cat`/`head`/`wc` on `results/20261129-1310-e6b0d11/{tables,bench}/` and `manifest.json`.
- One aggregate pass over `cases.csv`, `live_cases.csv`, `case_outcomes.csv` and `live_outcomes.csv` with `collections.Counter`.
  - Counted columns: source, family, attack_class, condition, kind, label, label_reason, agent, decision, reason, effect, seed, required_met, out_effect, harmful, expected, expected_reason, write_diverged and truncated, plus the number of distinct case_id.
  - Only counts were printed. This went past the column list in the task (it also covered family, attack_class, effect, seed, expected*, write_diverged and truncated). No call text, argument value or case_id was printed.
- One prototype pass using the same aggregates (counts only), then `stats.bootstrap` timing on two bench groups.
- `git show fa3c621:capauth/eval/gates.py | sed -n 80,130p`; `grep` on `docs/PRD.md` and `docs/SPEC.md` (H1-H4, metrics, reason codes); `grep -rn --exclude-dir=corpus` over `capauth/` for helper names.
- `.venv/bin/python research_phase2/05_experiments/scripts/number_sheet.py`, run 4 times in total (2 during development, 2 for the reproduction check), with `shasum -a 256` and `cmp`.
- The scratch renderer for the report tables.

Not done: no LLM call, no `make` target, no install, no network, no test-split corpus file, and no raw file of runs 0212 or 1143. No write outside `research_phase2/` and the scratch folder; no git write.

## Issues

- **Mismatches with the run's tables:** none (0 of 1839 compared fields). The recomputation uses the same `capauth.eval` helpers, so the check ties each table to its per-call input, not to an independent implementation. The independent parts are the Wilson closed form for 2 rows, the gap and utility code, and the cluster bootstrap. The cluster bootstrap reproduces a08's S1/S2 values to the printed decimals.
- **Rules chosen by this sheet, not pre-registered.** The team should accept or change them:
  - H1 "≈" read as overlapping Wilson CIs;
  - H3: 1 ms tested at every E4 cell; linearity R² ≥ 0.95;
  - H4 ch-ec within [0.9, 1.1];
  - the "material change" rule (a bound shift of at least 0.02, or a width ratio outside [0.8, 1.25]).
- **H1 per-family sensitivity is "not met" on the crafted family** because C1 = C4 = 0/144 there, so R(C4) < R(C1) fails as a strict inequality. The pooled primary row is "met". This is a verdict under the stated rule; the reading is a team decision (D14).
- **Clustering:** under the stated rule, every non-degenerate C3 and C1 interval changes materially, and so does C4 FRR. Every C4 R_unauth row is degenerate (k = 0), so the bootstrap gives no interval for the headline zero. See the report table.
- **E3 and E4 bootstrap CIs are within one session** and do not cover between-run variation (a08 L1). This is restated in the table note, not fixed.

## UNVERIFIED

- That `src_sha256` at HEAD is still `fc7aca2a…`. Not recomputed this session: `gates.src_hash()` reads every `capauth/**/*.py`, which would include any `.py` under the corpus folder. The value is taken from `PROJECT_STATUS.md` §1.
- That the team accepts the operationalisations in the "Rules used by this sheet" table of the report.
- E5 and credential sizes (other than macaroon PoP bytes) are not in the sheet; the task did not ask for them.
