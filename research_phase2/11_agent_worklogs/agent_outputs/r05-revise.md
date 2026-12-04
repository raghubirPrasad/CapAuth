> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: r05-revise (Round 2 review resolution), 4 Dec 2026

## Assigned task

Re-check each of the 24 issues the independent reviewer (r04) raised about the Round 2 files; correct the files where valid, explain where invalid; record each outcome in `11_agent_worklogs/review_rounds/round2_resolution.md`; update `PROJECT_STATUS.md` and `session_handover.md` where anything material changed. Write only under `research_phase2/` (not `01_literature/papers/`). No LLM, no installs, no test-split raw files.

## Inputs inspected

- Review: `11_agent_worklogs/review_rounds/round2_review.md`; `agent_outputs/r04-independent-review.md` (grep only).
- Files under review: `PROFESSOR_FEEDBACK_MATRIX.md`, `DECISIONS.md`, `RESEARCH_GAP.md`, `PROJECT_STATUS.md`, `LIMITATIONS.md`, `01_literature/novelty_analysis.md`, `01_literature/literature_matrix.csv`, `01_literature/matrix_agents.csv`, `05_experiments/historical_vs_current.md`, `06_standard_benchmarks/README.md`, `11_agent_worklogs/orchestration_plan.md`, `session_handover.md`, `task_registry.csv`, `03_mathematics/equation_reference.tex`.
- Worklogs: `a02b-lit-agents.md` l.90-91, `a07-benchmarks.md` l.31, l.54, `a08-results.md` l.9-12, `r03-status-plan.md` l.34.
- Code (read only): `capauth/policy.py:83-90`; `capauth/enforcers/c3_scoped.py`; `capauth/enforcers/base.py:45-58`; `capauth/broker/decide.py:60-122`; `capauth/agent/runtime.py:60-85`; `capauth/eval/gen_corpus.py:280-295`; `capauth/eval/spotcheck.py:55-80`; `capauth/eval/gates.py:15-23, 68-76, 112-126`; `capauth/eval/record.py:40-50`; `capauth/eval/metrics.py:54-66`; `capauth/eval/harness.py`, `replay.py` (grep for condition lists); `demo/app.py`, `demo/bypass.py` (grep for ports); `config.yaml` l.1-15; `docs/PRD.md` l.9, 50-58, 148, 165-182, 199-200, 255 (read only); `docs/SPEC.md` l.353 (grep); `CONTRIBUTIONS.md` (grep, and `git show b2ddac6 -- CONTRIBUTIONS.md`).
- Results (aggregate tables only): `results/20261129-1310-e6b0d11/tables/{cases,live_cases,case_outcomes,live_outcomes,e1,e2,e3,e6_matrix,e7}.csv`; `cases.csv` of runs `20261128-1232-5646b36` and `20261128-0302-fa3c621`; `results/20261128-1143-45c103c/manifest.json` (keys `kind`, `split` only).
- Literature: archived `2012_Hardt_OAuth2_RFC6749.txt` §3.3; `2026_Niyikiza_AttenuatingAgentTokens_draft02.txt` §1.1, §7.2, §9.8; `2026_Suresh_AgentCap_v2.pdf` p.5 (text extracted with Anaconda's pypdf into the console only); `paper_notes/trantruong2026delegateguard.md` l.25-35; `crypto_findings.md` F1, F3, F4; `round1_findings.md` F1.

## Commands run

- `git rev-parse --short HEAD`; `git log --format`; `git log -1 9dc36bf`; `git diff --stat 2ff5bd7 HEAD -- capauth/ ':!capauth/eval/corpus'` and over the security/decision paths; `git show fa3c621:capauth/eval/gates.py | sed -n 98,105p`; `git show --stat b2ddac6`; `git show b2ddac6 -- CONTRIBUTIONS.md`.
- `.venv/bin/python -I` scripts `scratchpad/phase2/r05/counts.py`, `counts2.py` and inline snippets over the aggregate tables above (counts by condition, label, label_reason, reason, agent; `metrics.correctness` per run and filter; `e3.csv` ratios).
- `/opt/anaconda3/bin/python` with pypdf on the archived AgentCap v2 PDF (run from the scratchpad directory; path passed as an argument).
- `sed`, `grep`, `awk`, `tr -cd '\r' | wc -c` (line-ending checks), file edits by exact-string replacement scripts with `assert count == 1`.
- No LLM call, no install, no network, no git write.

## Files written

- New: `11_agent_worklogs/review_rounds/round2_resolution.md`; this worklog.
- Rewritten: `11_agent_worklogs/orchestration_plan.md`.
- Edited: `PROFESSOR_FEEDBACK_MATRIX.md`; `DECISIONS.md` (D02, D03, D06, D08, D09, D13, D14, D16; new D18, D19, D20); `RESEARCH_GAP.md`; `PROJECT_STATUS.md`; `LIMITATIONS.md` (S16, E3, E8, E10, P10); `README.md` (decision count); `REQUIREMENTS_TRACEABILITY.md` (F7, AC-4); `01_literature/novelty_analysis.md`; `01_literature/literature_matrix.csv` (#12, #19); `01_literature/matrix_agents.csv` (DelegateGuard); `01_literature/paper_notes/rfc8693.md` (r05 update bullet); `03_mathematics/equation_reference.tex` (header); `03_mathematics/mathematical_formulation.md` (l.579); `05_experiments/historical_vs_current.md` (l.63); `05_experiments/experiment_coverage.md` (l.19, H4 row); `05_experiments/statistics/metric_definitions.md` (l.22); `06_standard_benchmarks/README.md` (§1, §6.6); `11_agent_worklogs/session_handover.md`; `11_agent_worklogs/task_registry.csv` (R4-01/02/04/05, R3-05, R5-01, R6-01 updated; R2-r05, T-01..T-03, R7-03, R7-04 added).
- CSVs keep their CRLF line endings (checked with `tr -cd '\r' | wc -c` before and after; backups in the scratchpad `r05/`).

## Verified findings (evidence)

1. All 50 LLM calls that C3 allows and C4 denies are A2; C4 reasons `E_RES` 41 (orch) and `E_NO_CRED` 9 (w1); live C4 out-of-scope denials `E_TOOL` 40, `E_RES` 29 (orch); no `E_POP`/`E_HOP_AUTH`/`E_SIG_ROOT` on any LLM call (`cases.csv`, `live_cases.csv`; `counts2.py`).
2. RFC 6749 §3.3 l.1256-1257: scope strings "are defined by the authorization server"; C3 renders `tool:op` only (`policy.py:87-89`).
3. AAT -02 §1.1 L317-330 (holder-derived, offline verified), §7.2 (`aat_tool`, `hta` REQUIRED), §9.8 (no revocation mechanism; status list for roots).
4. `c4_modes: [ed25519, ch-ec]` (`config.yaml` l.9); `e1.csv` has no macaroon rows; `C4:ch-dl` only crafted, n = 132.
5. Utility under attack: replay C0 246/252, C4 222/252, C1 173/252; live 82/84, 74/84, 53/84; 36 in-scope `E_NO_CRED` worker denials in attacked replay cases (`case_outcomes.csv`, `live_outcomes.csv`, `cases.csv`).
6. `metrics.correctness`: 4382/4382 all rows, 3667/3667 LLM, 715/715 crafted, identical in runs 1310, 1232, 0302; 4352 not reproducible.
7. `e3.csv` ch-dl/Ed25519 295-458× (cold d0 295×, mint 328-419×, warm 413-458×); ch-ec mint 4.2-7.8 % faster, decide 2.8-8.8 % slower.
8. Pre-registered H2 operationalisation: `fa3c621:capauth/eval/gates.py` l.102 `denied > 0.05 * n`.
9. `git diff --stat 2ff5bd7 HEAD -- capauth/` (corpus excluded): 13 files; empty over the security and decision paths.
10. AgentCap v2 §3.4 p.5: "Each hop is signed by the delegator over every field except the signature itself."
11. DelegateGuard attenuation is online in the monitor (`trantruong2026delegateguard.md` l.30); offline-attenuation "Yes" count #9-#20 is 10 after the fix.
12. `capauth gate` unlinks all `G*.ok` (`gates.py:120-121`) after the dirty-tree check (`:117-118`); G3 serves on 8701 (`:72-73`); demo bypass uses 8701 while running (`demo/bypass.py:58, 71`).
13. `b2ddac6` adds 2,112 lines after the audit fixed in `e6b0d11`; CONTRIBUTIONS.md l.18 "Demo review fixes".
14. Pointers: `base.py:49-56` (fail-closed wrapper), `decide.py:84-85` (skew), `:101` (D7), `:122` (D11), `:90-91` (D4 stale view).

## Remaining uncertainty

- Whether a resource-qualified bearer (C3+) would score 0/120 is inferred from labels and reason codes, not measured (D18).
- Whether `b2ddac6` received a `/ponytail-review` is UNVERIFIED.
- The exact line of AgentDojo's `BaseInjectionTask.ground_truth` was not recorded by a07 (UNVERIFIED); the D09-E option rests on a07's AST analysis.
- The targeted G1 search was not run (scheduled in R5-01 with suggested queries).
- Presentation date (D01) still UNVERIFIED; the plan's T-row dates follow PRD §10.

## Recommendations

- Team answers D18-D20 before any claim sentence is written; D19 (b) and D20 (a) recommended.
- Keep the freeze path to R3-01, R4-03, R4-04 (incl. review of `b2ddac6`), R4-05 (with pre-checks), R4-06.
- R3-05 should compute the D14 utility-under-attack and E7 rows with the stated filters.
- Later agents: never parse test-split JSONL; use `tables/*.csv` and manifests.

## Dependencies on other agents

- R5-01 (literature) runs the G1 search; R3-05 (results) adds the utility rows to the number sheet; R6-01 (tooling) implements the verbatim-string check; R3-04 (Q&A) should use the corrected C3, AAT and claim-1 framing.

## Completion status

Complete: 24/24 issues re-checked; all valid and fixed; none rejected (five fixed with a stated nuance).
