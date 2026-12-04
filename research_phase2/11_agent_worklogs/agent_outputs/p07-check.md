> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p07-check (independent check of Round 3), 4 Dec 2026, 11:42-12:05 +04

Output: `research_phase2/11_agent_worklogs/review_rounds/round3_check.md` (results per check, issues I1-I7, re-derived numbers).
Scratch: `<scratchpad>/phase2/r3/p07-check/`.

## Read

`PROJECT_STATUS.md`, `DECISIONS.md` (D07, D16, D20), worklogs p01-p06, `07_proposals/proposed_tests.md` and the 4 test files, `07_proposals/spec_prd_patch.md` (structure, hunks A1a-A1d), `08_paper_orchestra/workspace/inputs/idea.md`, `experimental_log.md` (§1, §3), `outline.json` (long strings), `09_paper/overleaf/main.tex` (head, includes), `10_presentation/qa_evidence.md` (head), `orchestration_plan.md` l.15-19, l.93-97; code lines named in `round3_check.md` §4; `gates/G1.ok`, `gates/G2.ok`; `git show d70c65d -- README.md`; `results/20261129-1310-e6b0d11/` `tables/*.csv` headers, `e7.csv`, `bench/*.csv` headers; manifests of the three `results/20261204-11*` gate runs (fields `git_commit`, `git_dirty`, `kind`, `src_sha256` only).

## Commands (repo root; `.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1`; `-I` where the script needs no repo import)

- `git status --porcelain [--ignored]`, `git diff --stat`, `git diff --cached --stat`, `git check-ignore -v research_phase2`, `git log -3`, `git reflog -5`, `git tag -l -n1`, `git show --stat d70c65d`, `git diff --stat 83c58b1 d70c65d -- capauth config.yaml tests docs` (empty), `git show fa3c621:capauth/eval/gates.py | sed -n 98,104p`.
- `find . -newer <ref 11:46>` outside `research_phase2/`, `.venv`, `.git`, `capauth/eval/corpus`; `stat` mtimes; `find ~/.matplotlib -newer <ref>` (nothing).
- Check 2: `sed` copy of `number_sheet.py` with `ROOT`/`OUT` pointed at the repo and scratch → `ns/number_sheet_scratch.py`; run; `shasum -a 256`; `cmp`. `spot.py` (stdlib + numpy, no `capauth` import) → `spot_out.txt`. Inline scripts for UUA, E3 p95/linear fit, H2 rows, gap-row consistency, `experimental_log.md` vs sheet.
- Check 3: `git archive HEAD -- . ':(exclude)capauth/eval/corpus/tasks/test' | tar -x -C tree`; 4 files copied to `tree/tests/unit/`; `run.py` (asserts `capauth.__file__` inside the copy; `pytest -p no:cacheprovider`) on the 4 new files, then with the 4 paired existing files; `mutate.py` (M2, M5a, M6, M8 against the new files) and `mutate_existing.py` (same mutants against `test_broker.py`, `test_encoding.py`, `test_tools.py`, `test_agent.py`); each asserts unique old text, restores original bytes in `finally`, and checks the sha256 after restore.
- Check 4: `MPLCONFIGDIR=<scratch>/mpl make_design_figures.py <scratch>/figs`; `cmp` of 15 files; provenance sha256 loop; Read tool on 2 PNGs; grayscale test (R=G=B) on 5 PNGs; `grep -a /BaseFont`, `/FontFile2` on 5 PDFs; `grep`/`sed -n` on the code and SPEC lines for 7 labels.
- Check 5: `TMPDIR=<scratch>/tmp check_paper.py --self-test`; on `overleaf/main.tex`; on `workspace/inputs/template.tex` with and without `--bib`; planted copy `probe/main.tex` (TAB, `\cite`, `\ref`, `\includegraphics`, a 17-word line from `PROJECT_STATUS.md`).
- Check 6: header line test on 16 round-3 `.md` files; `patch_check.py` (36 CURRENT blocks vs cited lines); 5 × `grep -nF`; grep for novelty wording; `ptr_check.py` (308 pointers range-checked).
- Check 7: `grep -o` for paths under `20261128-0212-fa3c621/` and `20261128-1143-45c103c/`; grep for `.jsonl`, `record.load`, `/sandbox/`, `tasks/test`, `case_id=`, `payload_id=`, `goal=`, `-s<digit>`.

No LLM call, no `make`, no install, no network. No commit, branch, stash, worktree or tag. Nothing written outside the two output files and scratch; no `__pycache__` in `research_phase2/` or the scratch tree.

## Data access

- Test split: nothing under `capauth/eval/corpus/tasks/test/` opened; the scratch copy was extracted without that folder. Runs 0212 and 1143: not opened (paths only grepped in our notes).
- Canonical run 1310: `tables/*.csv` and `bench/*.csv`. `live_cases.csv` aggregated on condition, kind, label, label_reason, decision, reason only. `case_outcomes.csv` read with source, family, attack_class, condition, out_effect, required_met and `case_id` (grouping key for the case-level ASR check; never printed). The scratch re-run of `number_sheet.py` loads the columns in its `KEEP` tuple (I5).

## UNVERIFIED

See `round3_check.md` §5: attribution of `d70c65d` and the exclude line; full suite with p03's files; the other 18 mutants and the conformance file; the C3/C4 pairing and cluster-bootstrap rows; Overleaf/BibTeX behaviour; `src_hash()` at HEAD (inferred, not run).

## Contribution note

Requested through the research_phase2 workflow orchestrator (Round 3 check). No team member named. Closest workstream: WS-C (PRD §11). `CONTRIBUTIONS.md` not edited (hard rule).
