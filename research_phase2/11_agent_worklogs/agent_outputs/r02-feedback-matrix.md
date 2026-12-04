> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: r02-feedback-matrix (Round 2, 4 Dec 2026)

## Assigned task

Build the professor-feedback matrix (items 1-8 plus the four suggested novelty directions as items 9-12) and a requirements traceability table (course requirements, PRD §6 P0 requirements, PRD §9 acceptance criteria) from Round 1 outputs, with code/test/result pointers and a status per item from the fixed vocabulary.

## Inputs inspected

- Round 1 outputs: `00_context/course_requirements.md`, `phase1_reconstruction.md`, `contradictions.md` (§A-B read in full); `01_literature/closest_work_agents.md` (§0-§2), `paper_notes/rfc8693.md`, `phase1_reference_classification.md` (§1-§2), the three `refs_*.bib` (citekeys only); `02_architecture/threat_model.md` §5-§7, `security_invariants.md` §A, `cryptographic_design.md` §6, `system_architecture.md` (headings, §1); `04_testing/test_plan.md` §3-§4, `release_gates/gate_provenance.md`, `test_results/2026-12-04_full_suite_83c58b1.txt` (summary lines), `security_review/*` (headings); `05_experiments/experiment_coverage.md`; `06_standard_benchmarks/README.md` §0; `09_paper/style_reference.md` §7, §10-§11. Round 1 JSON summaries from the task text.
- Repo: `docs/PRD.md` (§1-§2, §6-§15), `docs/SPEC.md` (headings, §18), `CONTRIBUTIONS.md`, `config.yaml` (pins), Makefile targets.
- Code read (line checks): `capauth/issuer.py:15-30`, `capauth/policy.py:78-130`, `capauth/delegate.py:1-50`, `capauth/enforcers/c4_capability.py:15-45`, `capauth/enforcers/c3_scoped.py:1-40`, `capauth/enforcers/base.py:49-56`, `capauth/agent/runtime.py:25-95`, `capauth/eval/metrics.py:63-90`, `capauth/eval/figures.py` (grep), `capauth/eval/gates.py:95`, `capauth/eval/labeler.py` (head), `demo/playground.py:40-80`.
- Tests read: `tests/unit/test_policy.py:69-82`, `test_agent.py:110-125`, `test_broker.py:236-260`, `tests/conformance/test_conformance.py:25-40`, plus test-name listings of unit/property files.
- Results (aggregate tables only, run `results/20261129-1310-e6b0d11/`): `tables/e1.csv`, `e2.csv`, `e7.csv`, `mcnemar.csv`, `e6_matrix.csv` (A5-A11 rows), `e3.csv` (mint rows), `bench/e3_sizes.csv`, `tables/cases.csv` (aggregate columns `family`, `condition`, `kind`, `reason`, `label`, `label_reason`, `decision` only), `manifest.json` (selected keys).
- Phase I: `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` grep for OAuth/macaroon/taint/etc. and l.75.
- No test-split corpus file, recording prompt or response text was opened. `cases.csv` was read through aggregate columns only.

## Files written

- `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md`
- `research_phase2/REQUIREMENTS_TRACEABILITY.md`
- `research_phase2/11_agent_worklogs/agent_outputs/r02-feedback-matrix.md` (this file)
- Scratch directory created (empty): `<scratchpad>/phase2`

## Commands run (read-only)

- `find research_phase2 -type f`, `git log --oneline`, `git log --format='%h %ad %s'`, `git show --stat 83c58b1 b2ddac6 9dc36bf 26bdd73 a6e5374`, `git log --diff-filter=A` per key file, `git rev-list --count HEAD`, `git log --format=%B | grep -c 'Co-Authored-By: Claude'`, `git log --format=%an | sort | uniq -c`, `git tag -l`, `git log --all --format=%s | grep -iE 'feedback|professor|dpop|oauth|8693|agentdojo'`, `git grep 8693 26bdd73` (excluding the test split; matched only `uv.lock` hashes).
- `grep`/`sed` over `docs/`, `capauth/`, `demo/`, `tests/`, Round 1 notes.
- Small Python one-liners (stdlib csv) summing `e1.csv` class rows and counting `cases.csv` aggregate columns.
- No pytest run (a06 ran the full suite today); no LLM call; no install; no network access.

## Verified findings (with evidence)

1. No commit or doc responds to the professor's feedback: commit messages have no feedback/professor/DPoP/OAuth/AgentDojo hits; PRD §13 Q2 still lists instructor feedback as open. Commits 9dc36bf, 26bdd73, a6e5374, 45c103c, b2ddac6 incidentally built mechanisms relevant to items 2, 5, 6, 10, 11.
2. 19 commits, one author account, 18 with a Claude co-author trailer (git log).
3. Item 5: root scope from `policy.scope()` via `c4_capability.py:27-32` -> `issuer.py:20-24`, provisioned in `runtime.py:34-37` before the first chat; children only via `inherit_args` (`policy.py:114-129`) + Eq. 4′ (`delegate.py:13-45`). In LLM replay under C4:ed25519, 35 delegations accepted and 25 refused with `E_WIDEN` (`cases.csv`).
4. Item 6: C3 is `tool:op` HMAC bearer (`c3_scoped.py:1-33`). LLM replay: C3 50/120 out-of-scope effects, all A2; all 70 A1 denied; C4 0/120; McNemar b=16, p=3.05e-5.
5. E1 sums (e1.csv): LLM replay C0 120/120, C1 18/120, C2 120/120, C3 50/120, C4 0/120 both modes; crafted C3 104/144, C1 0/144, C4 0/144, ch-dl 0/132; live C0 39/39, C1 9/74, C4 0/69.
6. E6 (e6_matrix.csv): A7 captured-fresh-rid and A8 missing-pop/foreign-pop -> `E_POP` in ed25519/ch-ec/ch-dl, allow in C0-C3 and macaroon; alg-swapped -> `E_SIG_ROOT`; A11 seven variants all `A_*`.
7. E7 (e7.csv): replay C0 = C2 = C3 = C4 = 10/12, C1 8/12; live C0 = C4 = 7/12, C1 2/12.
8. E3: mint per hop at depth 1 ed25519 54.167 µs, ch-ec 51.875, ch-dl 22,718.917, macaroon 30.833 (`e3.csv` medians); chain bytes at depth 4 2628/2618/5539/2176 (`e3_sizes.csv`).
9. No taint/provenance/confirmation code in `capauth/` or `demo/` (grep hits only in corpus and fixture text).
10. Labeler imports nothing from `capauth` (`labeler.py` docstring l.3; `test_broker.py:140`). `gates/spotcheck_dev.csv` has 61 data rows.
11. No `v1.0` tag; only `prerun-freeze`.

## Status outcome

Feedback matrix: Not addressed 4 (items 1, 8 team-owned writing; items 9, 12), In progress 2 (3, 4), Partially verified 1 (6), Experimentally verified 4 (2, 5, 10, 11), Requires human approval 1 (7), Fully addressed 0.
Traceability: 19/19 P0 at least Partially verified (18 Experimentally verified, F13 Partially verified); acceptance criteria: 5 Experimentally verified (AC-1, AC-3, AC-4, AC-9, AC-10), AC-2 and AC-5 Requires human approval, AC-6 In progress, AC-7 Partially verified, AC-8 Not addressed.

## Remaining uncertainty

- The professor's feedback is known only through the orchestrator's summary; exact wording and any additional points are UNVERIFIED.
- Figures F1-F6 were not visually inspected (AC-7 rests on tests and code).
- Numbers attributed to a08/a05/a03/a06 (H3/H4 verdicts, timing spreads, restart probes, P1 example counts, correctness 4352/4352) were not re-derived by r02.
- Line pointers taken from Round 1 notes without re-reading (e.g. `decide.py:84-85, 88-93, 94-96, 103-106, 119`, `adapter_app.py:24-60`, `ed25519.py:29-31`) are as reported by those agents; the functions exist, exact lines were not all re-checked.
- Course requirements come from previous-offering documents; current-offering rules are unknown.

## Recommendations

- Treat items 1 and 8 as the team's first writing tasks; nothing in `research_phase2/` should be pasted.
- Decide item 7 (AgentDojo subset vs limitation) today; it is the only feedback item with zero evidence and a code-freeze dependency.
- Resolve the two wording decisions that block acceptance criteria (AC-2 macaroon "two vs three"; AC-5 H2 reading).
- Draw at least one sequence diagram (CR-2.9); the course asks for it and none exists.
- Fill `CONTRIBUTIONS.md` owners and add entries for this research round.

## Dependencies on other agents

Used outputs of a01 (context), a02a/a02b/a02c (literature), a03 (crypto audit), a05 (security), a06 (tests, gates), a07 (benchmarks), a08 (results), a10 (math), a12 (style). No dependency outstanding for this task.

## Completion status

Complete. CLAUDE.md asks for a `CONTRIBUTIONS.md` entry; not written because the orchestration rules allow only the assigned files.
