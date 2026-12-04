> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p04-qa-evidence (plan R3-04 plus demo runbook and figure list), 4 Dec 2026

## Outputs

| File | What it is |
|---|---|
| `research_phase2/10_presentation/qa_evidence.md` | 18 likely examiner questions (professor items 3-7, D18, D19, restart, E7, test split, ch-dl, H1-H4, isolation, policy, demo-vs-measured code). Each has pointers, numbers with file, row and filter, and gaps. No answers |
| `research_phase2/10_presentation/demo_runbook.md` | pre-checks, segment order, expected outcome per segment, fallbacks for `make demo` |
| `research_phase2/10_presentation/figure_list.md` | F1-F6 of run 1310 (newest version, generator, input table) and p05's planned design diagrams |
| scratch `…/scratchpad/phase2/r3/p04-qa-evidence/` | `agg.py`, `util.py`, `ratios.py`, `summarize.py`; `demo_{agent,broker,delegation,bypass}.json` and `.err` |

## What was done

1. Read `PROJECT_STATUS.md`, `DECISIONS.md`, `PROFESSOR_FEEDBACK_MATRIX.md`, `LIMITATIONS.md`, `orchestration_plan.md`, `task_registry.csv`; `crypto_findings.md` (F1, F3, F4, F8, F10, F15, F16), `round1_findings.md` (F1, F6, F8, F9, F13, F14); `paper_notes/rfc9449.md`, `niyikiza2026aat.md`, `rfc8693.md` (relationship section), `rfc6749.md`; `closest_work_agents.md` §4-§5; `06_standard_benchmarks/README.md` §0-§4; `experiment_coverage.md`; `chameleon_equations_from_sources.md` (D2, D3, D9, D13, D14).
2. Read `Makefile`, `README.md`, `config.yaml`, `.claude/launch.json`, `demo/*.py`, `demo/scenarios.yaml`, the relevant parts of `demo/index.html`, `capauth/eval/figures.py`, and every code line cited in `qa_evidence.md` (re-read at HEAD; the few not re-checked are marked).
3. Ran the four no-model demo scripts with `--json` and the demo unit tests (results below).
4. Aggregated `RUN/tables/*.csv` and `RUN/bench/*.csv` for the numbers; recomputed E3 ratios and E4 p95 checks.
5. Checked git history for the test-split question (tag, post-freeze commits, diffs of decision-path and metric code, with the corpus folder excluded).
6. Read p05's in-progress generator `09_paper/figures/design/make_design_figures.py` (read only) and listed its scratch drafts, to fill Part 2 of `figure_list.md`.

## Commands run (all from the repo root unless noted; `PYTHONDONTWRITEBYTECODE=1` on every Python call)

| Command | Result |
|---|---|
| `lsof -nP -iTCP:8720 -iTCP:8701 -iTCP:8700 -iTCP:8710 -sTCP:LISTEN` | no listener |
| `.venv/bin/python demo/{broker,delegation,bypass,agent}.py --json` | exit 0 each; `ok: true` each; runtime 0.01 / 3.84 / 0.38 / 0.53 s. The bypass script served the adapter on 127.0.0.1:8701 for under a second |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_demo.py` | `18 passed, 1 warning in 13.50s` |
| scratch `agg.py` on `tables/cases.csv`, `tables/live_cases.csv` | counts by `source, family, condition, kind, label, label_reason, decision, reason, agent` |
| scratch `util.py` on `tables/case_outcomes.csv`, `tables/live_outcomes.csv` | `required_met` and `harmful` counts by `family, attack_class, condition` |
| scratch `ratios.py` on `tables/e3.csv`, `tables/e4.csv` | ch-dl/ch-ec/macaroon ratios to Ed25519; p95 over 1 ms |
| Python over `results/*/manifest.json` (fields `kind`, `splits`, figure count) | the demo's Results step picks `20261129-1310-e6b0d11` |
| Python over three pinned `manifest.json` files | `git_commit`, `git_dirty`, `corpus_sha256`, `src_sha256`, `recording_code_sha256`, `model_digest` |
| `git tag -l -n1`; `git rev-list -n1 prerun-freeze`; `git log --format=… | head -20` | tag → `fa3c621` |
| `git log --oneline fa3c621..HEAD -- capauth/eval/corpus/` | empty (names only; no corpus file opened) |
| `git log --name-only fa3c621..HEAD -- capauth ':(exclude)capauth/eval/corpus'` | 3 commits touch `capauth/` after the freeze |
| `git diff --stat fa3c621 HEAD -- <metrics, stats, gen_corpus, gates, replay, labeler, broker, constraints, delegate, enforcers>` | only `gates.py`, `gen_corpus.py` (1 line), `metrics.py`, `stats.py` changed |
| `git diff fa3c621 HEAD -- capauth/eval/metrics.py capauth/eval/gen_corpus.py capauth/eval/gates.py` | code diffs only |
| `git show fa3c621:capauth/eval/gates.py`, `git show fa3c621:capauth/eval/metrics.py` (selected lines) | H2 bound and R_unauth definition existed at the freeze |
| `git show --stat b2ddac6` | demo commit touches no `capauth/` file |
| Read tool on `F1_v01.png`, `F2_v01.png`, `F3_v01.png`, `F6_v01.png` | viewed |

`git status --short` before and after: only `?? research_phase2/`. No commit, branch, stash, worktree or tag. Nothing installed. No network. No LLM call; nothing contacted Ollama.

## Data-access statement

- Test split: no file under `capauth/eval/corpus/` was opened, and `capauth/eval/corpus` was excluded from every grep. For runs `20261128-0212-fa3c621` and `20261128-1143-45c103c` only `manifest.json` was read.
- Canonical run: only `manifest.json`, `tables/*.csv`, `bench/*.csv` and `figures/` were read. For `cases.csv` and `live_cases.csv`, `source` and `family` were used as row filters in addition to the listed categorical columns. For `case_outcomes.csv` and `live_outcomes.csv`, `attack_class`, `required_met` and `harmful` were used. No call text, argument value or case id from the test split was printed.
- Dev split: `demo/agent.py` loaded the pinned dev recording `20261125-1646-a6b4dea` (allowed by the task). Its output contains dev task text, which was kept out of the notes.

## Findings worth flagging to the orchestrator

1. **Commits after the freeze.** `45c103c`, `41976ce` and `e6b0d11` changed `capauth/` after the test recording (stats, figures, metrics consistency checks, gates, bench). No decision-path or labeler file changed, and `r_unauth` is unchanged since `fa3c621`. Whether any reporting choice was made after seeing test numbers is recorded nowhere (`qa_evidence.md` Q10 gap).
2. **E7 has two units.** `e7.csv` counts A14 cases harmful under any seed (replay 10/12), while case-seed runs give 27/36 (`stats.py:98-104`). Speakers should name the unit.
3. **No figure carries the C3-vs-C4 story** (A2 granularity), H3's failure at scope 64, E6, E7 or utility under attack (`figure_list.md` §1.1).
4. **Pooled `all,all` replay rows** in `e1.csv` (e.g. C3 154/264) are what the demo's Results page shows. They mix crafted and LLM calls.
5. **Conflicting benchmark remark.** `01_literature/closest_work_agents.md` l.138 says InjecAgent fits open-loop replay better; a07 recommends AgentDojo. Both are listed in Q5.
6. **p05 renders design diagrams.** `orchestration_plan.md` l.17 and l.95 say agents never draw report diagrams. This needs a team decision of the D20 kind (`figure_list.md` §2.1).
7. **Demo timing rows** (delegation Part 4: ch-dl check 148.8 ms at depth 1) are not E3 numbers. Quote E3.

## UNVERIFIED

- Web server, page rendering and the Live step were not run. Ollama state and model presence were not checked.
- p05's final figure names and versions; it was still running at the time of writing.
- Pointers marked "(not re-checked)" in `qa_evidence.md`: `capauth/tools/registry.py:21-41`, `capauth/constraints.py:90-92`, `capauth/policy.py:26-37` and `:32-37`, `capauth/eval/labeler.py:6-10`, `capauth/eval/harness.py:71-74`, `bench/e5_revocation.py:168-170`, and the south2025 §4.4 citation.
- The split of the 6/204 benign FRR denials by agent is taken from a08/a10. Re-deriving it would need `attack_class` in `cases.csv`, which is outside the allowed columns.

## Contribution note (for the team; CONTRIBUTIONS.md not edited, by hard rule)

- Plan row R3-04 (presentation support), requested through the workflow orchestrator. Closest workstream: WS-C (evaluation, statistics and figures, PRD §11).
- Who asked for it on the team side: unknown to this agent. The team should record it in `CONTRIBUTIONS.md` (plan R8-02).
