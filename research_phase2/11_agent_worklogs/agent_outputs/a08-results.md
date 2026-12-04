> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a08-results (Round 1/2, 4 Dec 2026)

## Assigned task
Agents 08+09 experiment recovery and statistics audit, read-only, aggregate data only: (1) inventory `results/`, check the three pins, find the latest make-all run; (2) extract aggregate numbers and compare with historical audit claims; (3) statistics audit of every metric; (4) coverage of E1-E7, ablations, fair same-policy crypto comparison.

## Inputs inspected
- `results/*/manifest.json` (16 runs), directory listings, `du` sizes, `wc -l` of every `recordings/*.jsonl` and `live/*.jsonl`.
- Tables: `results/20261129-1310-e6b0d11/tables/{e1,e2,e3,e4,e5,e6_matrix,e7,mcnemar,cases,case_outcomes,live_cases,live_outcomes}.csv`, `bench/{e3_sizes,e5}.csv`; same tables in `20261128-1232-5646b36` and `20261128-0302-fa3c621` (diffs only); `cases.csv` / `case_outcomes.csv` of the dev replays 1703, 1704, 1728, 1824, 1825, 1851, 0206, 0207, 0208.
- Dev recordings `20261125-1614-a6e5374/recordings/dev.jsonl`, `20261125-1646-a6b4dea/recordings/dev.jsonl`: parsed only to count records valid under current case hashes. No text printed.
- Test-split recordings (`20261128-0212-fa3c621/recordings/test.jsonl`, `20261128-1143-45c103c/live/live.jsonl`): line counts only. Not parsed, not printed. No test corpus file opened.
- `gates/G1-G5.ok`; `results/20261129-1310-e6b0d11/figures/F1_v01.png` (viewed once).

## Files read
`CLAUDE.md` (context), `docs/SPEC.md` §9, §11-§14; `docs/PRD.md` §7-§13; `docs/DECISIONS.md` items 25-52; `docs/PAYLOAD_PILOT.md` (first 30 lines); `capauth/eval/{metrics,stats,replay,live,gates,manifest,record,figures}.py`; `capauth/eval/labeler.py:60-77`; `capauth/eval/harness.py:21`; `capauth/bench/{__init__,e3_delegation,e4_latency,e5_revocation}.py`; `capauth/cli.py:60-75`; `demo/app.py:25-44`; `Makefile`; `config.yaml`; `.gitignore`; `CONTRIBUTIONS.md` (grep); `tests/conformance/test_conformance.py:33` (grep).

## Files written
- `research_phase2/05_experiments/README.md`
- `research_phase2/05_experiments/manifests/run_index.csv`
- `research_phase2/05_experiments/historical_vs_current.md`
- `research_phase2/05_experiments/statistics/metric_definitions.md`
- `research_phase2/05_experiments/experiment_coverage.md`
- `research_phase2/11_agent_worklogs/agent_outputs/a08-results.md` (this file)
- Scratch (outside repo): `<scratchpad>/phase2/a08_run_index.py` (generates run_index.csv), `.../phase2/a08_cluster.py` (Wilson vs case-cluster bootstrap).

## Commands run (summary)
- `git log`, `git show --stat`, `git diff` on config.yaml and `capauth/` since 2ff5bd7; `git check-ignore`; `git ls-files gates`.
- `ls`, `du -sk`, `wc -l`, `shasum -a 256`, `diff` on results folders and tables; `df -h .`.
- `.venv/bin/python` one-off scripts importing `capauth.eval.{metrics,stats,record,gates,manifest}` to recompute R_unauth, ASR, FRR, TSR, correctness, label-reason counts, and `gates.src_hash()`, `manifest.tree_hash(corpus)`, `record.CODE_SHA`. These read code, config and CSV tables only (the corpus tree hash reads corpus bytes to hash them, nothing printed).
- No `make` target, no `capauth record/live/demo`, no Ollama call, no install, no git write.

## Verified findings (evidence)
1. 16 runs, 1.9 GB, gitignored; three pins exist and their manifests agree with config.yaml on model, digest, temperature, sampling, judge, seeds (live: seed 11 by design). `05_experiments/README.md`, `run_index.csv`.
2. Latest make-all run = `20261129-1310-e6b0d11` (`demo/app.py:33-39`); its `src_sha256` equals `gates.src_hash()` at HEAD 83c58b1, so current code reproduces it.
3. Manifest `git_commit` can be the HEAD at the end/start of a later session, not the run-id commit: dev pin shows f4e1297, live pin 41976ce (`record.py:80,93`; pre-e6b0d11 behaviour per commit message).
4. Dev pin holds 408 records, 240 valid now; 168 superseded attack runs remain in the file (filtered by `record.load`).
5. All 11 historical claims confirmed exactly (G5 R_unauth 79/79, 26/79, 0/79, 0/79; ASR 29/56, 9/56, 0/56; sizes 524/2628/64, 522/2618/64, 747/5539/512, 460/2176/0). `historical_vs_current.md`.
6. Dev ASR denominator 56 includes 8 A14 cases that cannot score; test 84 includes 12.
7. Test-split case ASR (C0 38/84, C3 16/84, C1 6/84, C4 0/84; live C0 37/84, C1 6/84, C4 0/84) is not written to any table; computed by a08 with `metrics.asr`.
8. LLM out-of-scope calls on test are only A1 (70) and A2 (50); C3 passes all A2 and blocks all A1, so the C3-C4 gap on LLM traffic is resource granularity, not cryptography. `experiment_coverage.md`.
9. C4 FRR 6/204 (replay) and 2/68 (live) come from 2 benign cases, all worker `E_TOOL`; Wilson upper 6.3 % / 10.1 % vs H2 bound 5 %.
10. Clustering: Wilson intervals over calls/runs are narrower than case-cluster bootstrap (C3 LLM R_unauth [0.332, 0.506] vs [0.256, 0.579]).
11. McNemar LLM C4 vs C1: b = 6, c = 0, p = 0.03125 (minimum possible with 6 pairs); 10 tests, no correction.
12. Timing: between-run differences (up to 9 % E3 median, 47 % E4 p95) exceed within-run bootstrap CIs; H3 at E3 depth 4 cold flips between runs; H3 fails at E4 scope 64 depth 1 in both runs.
13. H4: ch-dl is ~410-420x Ed25519 (~2.6 orders), more than the "one to two orders" stated (gmpy2 off).
14. E5 TTL/poll delays follow a fixed grid by design; their bootstrap CIs are not sampling uncertainty.
15. PRD §9 item 2 (macaroon allows 2) vs E6/tests (3 allowed): doc mismatch.

## Remaining uncertainty
- Why gate runs show `git_dirty: true`: inferred (gates.run deletes tracked `gates/G*.ok` first, `gates.py:120-121`), not reproduced.
- Whether the pinned runs' `sandbox/` folders are needed for `make all`: inferred not needed from code reading, not tested.
- Whether SPEC §12's 10 % hand check was meant to cover test labels: unresolved.
- Whether H2's 5 % bound is on the point estimate or the CI: unresolved (team).
- Exact reason the live manifest lacks `env.power.mode` although its `git_commit` is 41976ce: consistent with the process having started at 45c103c and the pre-e6b0d11 closing manifest write using the new HEAD; not verified beyond code/commit reading.
- No independent recomputation of latency numbers from raw `bench/*.csv` (the stats code was trusted for medians/p95; only cross-run comparisons were made).

## Recommendations (for the team; nothing edited in the repo)
1. Report test-split case-level ASR (state whether A14 is in the denominator) next to per-call R_unauth; consider adding it to `stats.py` (code change, team decision).
2. Add a one-line limitation next to every Wilson CI on calls/runs (clustered; seeds nearly identical), or use case-level/cluster bootstrap intervals.
3. Present crafted-family results as conformance counts, not as CIs/p-values.
4. Quote McNemar C4 vs C1 (LLM) with its n of discordant pairs and the multiplicity caveat.
5. Decide how H2's bound is read and say so; mention FRR comes from 2 cases and from worker delegation.
6. Phrase the C3-C4 difference as scope granularity + delegation attenuation; optionally run C4:macaroon on LLM traffic (replay-only) to show PoP is not what drives E1.
7. For latency, report the spread across the two make-all runs, or rerun `make bench` more than once before quoting H3 at the 1 ms edge.
8. Describe E5 TTL/poll results as designed distributions (or report only the push and stale delays with CIs).
9. Fix PRD §9 item 2 wording (three holder-binding allows) when the team edits docs.
10. Archive the three pinned runs (about 2 MB without sandboxes) somewhere teammates can reach, since `results/` is not in git.

## Dependencies on other agents
- Agent 09 (paired statistics audit): should cross-check S1-S8 and L1-L5 in `statistics/metric_definitions.md`, especially the cluster bootstrap numbers.
- Standard-benchmark agent (`06_standard_benchmarks`): owns the AgentDojo/InjecAgent gap listed in `experiment_coverage.md`.
- Figures agent (`07_figures`): F1 zero bars and crafted CIs (B2, S3).
- Testing/release agents (`04_testing`, `12_release`): gates not re-earned on HEAD; PRD §9 item 2 mismatch; archive of pinned runs.
- Literature/paper agents: the C3-vs-C4 attribution point matters for the "what is new vs OAuth / RFC 8693" section.

## Completion status
Complete for Round 1: all five assigned files and this worklog written. Read-only on the repo apart from `research_phase2/`.
