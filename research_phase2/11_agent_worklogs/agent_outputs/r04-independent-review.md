> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: r04-independent-review (Agent 13, independent research reviewer), 4 Dec 2026

## Assigned task
Critically review nine Round 1/2 synthesis files against code, results tables, paper notes and SPEC/PRD. Spot-check at least 10 claims. Report:
- unsupported or overstated claims;
- historical numbers presented as current;
- unfair comparisons (C3 vs C4);
- missing professor-feedback items;
- unrealistic plans for the freeze;
- CLAUDE.md violations;
- literature cells contradicted by notes;
- anything an examiner would attack.

Output: `research_phase2/11_agent_worklogs/review_rounds/round2_review.md` plus structured issues.

## Inputs inspected / files read
- **Under review.**
  - `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, `RESEARCH_GAP.md`;
  - `11_agent_worklogs/orchestration_plan.md`;
  - `01_literature/novelty_analysis.md`, `01_literature/literature_matrix.csv`;
  - `05_experiments/historical_vs_current.md`, `06_standard_benchmarks/README.md`.
- **Supporting notes.**
  - `01_literature/paper_notes/suresh2026agentcap.md`, `trantruong2026delegateguard.md` (grep);
  - `01_literature/README.md` (grep);
  - `04_testing/security_review/crypto_findings.md` (F3);
  - `04_testing/release_gates/gate_provenance.md` §3;
  - `04_testing/test_results/2026-12-04_full_suite_83c58b1.txt`;
  - `05_experiments/experiment_coverage.md`, `LIMITATIONS.md` (grep);
  - `03_mathematics/equation_code_mapping.csv`, `equation_reference.tex` (header);
  - `04_testing/conformance/conformance_matrix.csv`;
  - worklogs a02b, a07, a08 (grep for test-split handling).
- **Code, read only.**
  - `capauth/broker/decide.py`;
  - `capauth/enforcers/{base,c3_scoped,c4_capability}.py`;
  - `capauth/policy.py`, `capauth/delegate.py`, `capauth/grant.py`;
  - `capauth/agent/runtime.py`;
  - `capauth/chains/macaroon.py`, `capauth/tools/adapter_app.py`;
  - `capauth/eval/{record,gates,manifest,metrics,labeler,spotcheck,replay,live,gen_corpus}.py` (relevant ranges);
  - `Makefile`, `config.yaml`, `.gitignore`, `CONTRIBUTIONS.md`;
  - test files at cited line numbers.
- **Docs, read only.** `docs/PRD.md` (l.1-12, 40-60, 84-90, 116-215, 250-285); `docs/SPEC.md` l.348-356.
- **Results, aggregate only.**
  - `results/20261129-1310-e6b0d11/manifest.json`;
  - `tables/{e1,e2,e3,e4,e6_matrix,e7,mcnemar}.csv`;
  - `tables/{cases,case_outcomes,live_cases,live_outcomes}.csv` (counts over label, reason, decision and agent columns only);
  - `bench/e3_sizes.csv`;
  - `cases.csv` of runs 1232 and 0302 (correctness recount);
  - `results/20261128-0212-fa3c621/manifest.json`;
  - `gates/G5.ok`.
- **Papers, archived copies.**
  - RFC 9449 §11.7, RFC 8693 (grep "informational"), RFC 6749 §3.3;
  - AAT draft-02 L317-330, L2763-2770, L2973-2993;
  - draft-correa-00 headings;
  - Biscuit spec (grep), UCAN revocation (grep);
  - DelegateGuard PDF pp.11-13 and AgentCap v2 PDF pp.3 and 5, extracted with pypdf into the scratchpad.

## Files written
- `research_phase2/11_agent_worklogs/review_rounds/round2_review.md`
- `research_phase2/11_agent_worklogs/agent_outputs/r04-independent-review.md` (this file)
- Scratch: `<scratchpad>/phase2/r04/` (page-text extracts of two archived PDFs)

## Commands run (all read-only on the repo)
- `find`, `wc`, `cat`, `sed -n`, `grep`, `awk` over `research_phase2/`, `capauth/`, `docs/`, `tests/`.
- `python3` / `.venv/bin/python` one-liners: CSV counts over aggregate tables; `metrics.asr`, `metrics.correctness`; `gates.src_hash()`, `record.CODE_SHA`.
- `git log`, `git diff --stat 2ff5bd7 HEAD [-- paths]`, `git diff --stat e6b0d11 HEAD`, `git show fa3c621:capauth/eval/gates.py`, `git show --stat 83c58b1`, `git tag -l`, `git rev-list --count HEAD`, `git check-ignore -v`, `git remote -v`.
- `du -sh research_phase2`; a zipfile text scan of the course handout docx (previous offering).
- `python3` with pypdf on two archived PDFs, output to the scratchpad.

Not done: no LLM or Ollama call, no install, no git write, no test-split corpus file or raw recording opened, no network access.

## Verified findings (details and evidence in round2_review.md)
- 29 claims spot-checked: 27 confirmed, 1 not reproduced (correctness 4352/4352 → 4382 or 3667 by filter), 1 contradicted (PROJECT_STATUS "only gates.py/metrics.py changed in capauth/").
- Key new evidence:
  - On LLM traffic every C3-vs-C4 difference is label A2 ("operation allowed, but not on this target", `spotcheck.py:75`).
  - C4 denial reasons: replay `E_RES` 41 / `E_NO_CRED` 9; live `E_TOOL` 40 / `E_RES` 29.
  - No LLM decision turned on cryptography. RFC 6749 §3.3 lets scope strings name resources.
- Utility under attack (aggregate tables): replay C0 246/252, C4 222/252, C1 173/252; live 82/84, 74/84, 53/84.
- The pre-freeze gate code tested H2 as a point estimate (`fa3c621` `gates.py:102`).
- AAT -02 already covers points (a) and (b) of the matrix's "new vs OAuth" answer.
- Macaroon and ch-dl never ran on LLM traffic. novelty_analysis's claim-1 wording says otherwise.
- `gates.run` deletes all `G*.ok` before re-earning (`gates.py:118-120`).

## Remaining uncertainty
- AdM theorem (B4), repo visibility, and course dates are still unverified.
- "C3+ would also score 0/120" is inferred from labels, not measured.
- The source of a08's 4352 count is unknown.

## Recommendations (top 5)
1. Reword the C3 baseline and the "new vs OAuth" answer: tool-level scope by design; AAT caveat; gap = resource granularity (issues 1, 2).
2. Add a team decision on claim-1 framing (issue 4) and fix novelty_analysis claim-1 wording (issue 3).
3. Relabel feedback-matrix statuses for items 2, 5, 10 and 11 (issue 5).
4. Trim the freeze path and schedule human writing; move R7 to after submission (issue 16); add gate pre-checks and rollback (issue 17).
5. Treat `equation_reference.tex` and the gap statements as check-only material (issue 19).

## Dependencies on other agents
- r01 (novelty_analysis, RESEARCH_GAP, matrix #19 cell), r02 (feedback matrix statuses and item 6), r03 (PROJECT_STATUS §0-§2, DECISIONS D02/D06/D09/D14, plan), a08 (correctness count) should apply the corrections.
- Any R5-02 "delta table" agent should use issue 2's two-layer answer.

## Completion status
Complete. Review file written; structured issues returned.
