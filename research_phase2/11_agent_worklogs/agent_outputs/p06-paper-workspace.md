> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p06-paper-workspace (plan rows R6-01 and the paper workspace; DECISIONS D12, D13, D20), 4 Dec 2026

Structure, inputs and checks only. No report sentence, caption or equation was written anywhere.

## Files written

| Path (under `research_phase2/`) | What |
|---|---|
| `08_paper_orchestra/workspace/inputs/idea.md` | Fact bullets with pointers under the four S-AR9 headings; no result numbers; contribution by reference to PRD §2.1 only |
| `08_paper_orchestra/workspace/inputs/experimental_log.md` | Deterministic export of `05_experiments/number_sheet.csv`: all 348 rows as pipe tables with `claim_id`, plus 14 observation bullets whose numbers are filled from the sheet by `claim_id`; `src` tags with sha256 in every `##` section |
| `08_paper_orchestra/workspace/inputs/template.tex` | `\documentclass[conference]{IEEEtran}`, headings only, empty bodies |
| `08_paper_orchestra/workspace/inputs/conference_guidelines.md` | 25 course constraints (G01-G25), each VERIFIED or UNVERIFIED with its source |
| `08_paper_orchestra/workspace/inputs/figures/` | 27 byte copies (pdf, png, svg) of `09_paper/figures/design/` and `results/` |
| `08_paper_orchestra/workspace/outline.json` | `plotting_plan` (11 figures), `intro_related_work_plan` (pointers, "TEAM DECIDES"), `section_plan` (13 sections, 36 candidate subsections) with schemas.md §12.1 fields: evidence pointers with sha256 and status, feedback items, citation keys, must-not-claim |
| `08_paper_orchestra/workspace/citation_pool.json` | 70 records (S-AR9 shape plus §12.3 fields): key, title, venue, year, verification status, local copy and sha256, feedback items served |
| `08_paper_orchestra/workspace/refs.bib` | byte copy of `01_literature/references.bib` |
| `08_paper_orchestra/workspace/provenance.json` | sha256, bytes and source of every other workspace file; git HEAD and `git status --short` at build time; run manifest ids and hashes |
| `09_paper/overleaf/main.tex` | IEEEtran conference skeleton: "TEAM" title/author, 11 headings followed only by comments, 11 figure floats with empty `\caption{}` and a `% TEAM caption` comment, `\bibliographystyle{IEEEtran}`, `\bibliography{refs}`; `\nocite{*}` only in a comment |
| `09_paper/overleaf/refs.bib`, `09_paper/overleaf/figures/*.pdf` | byte copies (11 PDFs) |
| `09_paper/overleaf/README.md` | Upload steps, expected compile messages, how to run the check |
| `09_paper/checks/check_paper.py` | Stdlib checker plus `--self-test` |
| this file | worklog |

Scratch only (`scratchpad/phase2/r3/p06-paper-workspace/`): `build.py` (generates the derived files; its sha256 is in `provenance.json`), `validate.py`, `skeleton_check.txt`, `realtest/`, `mut/`, `run2.sha`, `run3.sha`, `log.bak`.

## Commands run (repo root; `.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1`)

- Reads: PROJECT_STATUS.md, DECISIONS.md (D12-D20), 08 README.md and schemas.md, style_reference.md, number_sheet.csv, statistics_report.md (rules, cross-check), p01 and p05 worklogs, figures/provenance.json, references.bib, literature_matrix.csv, citation_verification.csv, PROFESSOR_FEEDBACK_MATRIX.md, course_requirements.md, PRD §2.1, §8, §11, §14, SPEC headings, `results/20261129-1310-e6b0d11/manifest.json` and listings of its `tables/`, `bench/`, `figures/`. Table and bench CSVs of that run were hashed (sha256 for evidence pointers), not printed. No test-split file, no raw record or log of any run, nothing under `capauth/eval/corpus/`.
- a12's archived S-AR9 files in scratch (`phase2/a12/web_ar9av/files/`), read as text: `outline_schema.json` (sha256 `83e494c0…`, equals a12's record), `validate_inputs.py`, `validate_pool.py` l.1-60, `validate_outline.py` l.40-130, `io-contract.md`, `init_workspace.py` header. None of them was executed.
- a01's text extractions of the course PDFs (`phase2/txt/Mid-sem_Report_Instructions.txt`, `Instruction_1.txt`, `handout.txt`), grepped to re-check the VERIFIED rows.
- `grep -a -o "/MediaBox…"` on the figure PDFs (sizes for `figure` vs `figure*` and aspect ratios).
- `build.py` three times; outputs 2 and 3 byte-identical (`cmp` of sha256 lists over 47 files; `provenance.json` excluded because of `created_at`).
- `validate.py`: 0 errors, 15 warnings (below). A planted foreign number in the log was caught, then the file was restored byte-identically.
- `check_paper.py --self-test`: ok. Nine mutations of the checker were applied in scratch (run length 11 and 13, TAB, forbidden string, CITE, REF, FIGURE, run de-duplication, comment stripping) and the final self-test catches all nine. Two of them (run de-duplication and comment stripping) survived at first and were caught only after the self-test gained a 14-word run case and a commented 12-word run. A tenth sed mutation did not apply (escaping).
- `pandoc -f latex -t plain main.tex > /dev/null`: exit 0; same for `template.tex`. `--verbose` shows only "Could not load include file *.sty" and "Skipped" lines for IEEEtran macros and `\centering`.
- `check_paper.py main.tex`: exit 1 with 38 PLACEHOLDER findings and nothing else. On `template.tex`: 3 PLACEHOLDER findings.
- Real-corpus test in scratch: a 3,000-word filler `.tex` plus one pasted line of DECISIONS.md: OVERLAP reported with both locations (DECISIONS.md:186), plus a FORBIDDEN hit for "AI Generated" in that line; 0.7 s. The corpus is 175 text files, 5.6 MB, 0.86 M words; 73 PDF/PNG files skipped as binary.
- `git rev-parse HEAD`, `git status --short`, `git log --oneline -5`, `git diff --stat`, `git check-ignore -v`, `git show fa3c621:capauth/eval/gates.py` (l.102 confirmed). No git write.

No LLM call, no `make`, no install, no network.

## Undefined `\cite` / `\ref` targets in `main.tex`

None. `main.tex` has no live `\cite` or `\ref` (only `\nocite{*}` and `Fig.~\ref{fig:…}` pointers inside comments). All 11 commented `\ref` targets have a matching `\label`.

## Validation against a12's schemas.md, and where the schema itself is UNVERIFIED

| File | Checked against | Result | Schema status (schemas.md) |
|---|---|---|---|
| `outline.json` | the archived `outline_schema.json` (hash-matched), using a native Draft 2020-12 subset validator (jsonschema is not installed), plus the rules of `validate_outline.py` | 0 errors. 8 WARN: sections with one candidate subsection (the "orphan subsection" rule). Our subsections are comment groupings, not `\subsection` headings | CODE. The §12.1 fields are CapAuth proposals, checked only by my own rules: citation hints in the pool, every evidence pointer resolves, no result-like number without table evidence |
| `citation_pool.json` | `validate_pool.py` rules: top-level `papers` and `min_cite_paper_count`; `title`, `year`; authors as `[{name}]` | 0 errors. WARN: no authors for six project specifications (SPIFFE ×5, Biscuit); `paperId` and `abstract` null for all 70 by choice (no S2 ids; abstracts not copied) | CODE for these rules. CONFLICT: handoff Schema 2 says a top-level array; the object form of the scripts was used. §12.3 fields are proposals |
| `provenance.json` | §7 key shape; my own coverage check (every workspace file listed, sha256 equal, source given) | 0 errors | **DOC only**: no PaperOrchestra script writes or checks it, and the helper it names does not exist (schemas.md §7) |
| `idea.md` | `validate_inputs.py` headings; `check_idea_density.py` gate | pass | CODE |
| `experimental_log.md` | headings, figure/table-number regex, ≥1 table, ≥5 numbers, Jaccard with idea.md 0.139 (< 0.5), `src` tag hashes (log_provenance convention), every table row equal to its sheet row, no observation number outside the sheet | pass | CODE, except: the past-tense persona rule (DOC) is not followed, because the log is bullets and tables; the `audit-report` line `labels: a=N b=M` is omitted, because `metric_sanity.py` was never read and its meaning is **UNVERIFIED**. `trivial baseline:` is present |
| `template.tex` | `\documentclass`, `\section{`, `\begin{document}`; empty bodies | pass | CODE, except `\begin{document}` (DOC) |
| `conference_guidelines.md` | validator rule ("page" and "deadline"/"submission"); every G row has a status and source | pass | CODE vs handoff Schema 5: CONFLICT; the validator was trusted (the file also contains "page limit") |
| `inputs/figures/` | — | no `captions.json`: captions are team text | S-AR9 `figure_lint.py` would flag missing captions (DOC; script not read in full) |

## Decisions I made (team may change)

- Layout follows S-AR9 `io-contract.md`: the four inputs and `figures/` are under `workspace/inputs/`; `outline.json`, `citation_pool.json`, `refs.bib` and `provenance.json` are at the workspace root. The task text listed them flat.
- Section list = the candidate skeleton of style_reference.md §10 plus the course front matter (abstract, index terms, contribution statement). Headings are marked "candidate" in `outline.json` and in `main.tex`.
- `main.tex` preamble is minimal (`cite`, `amsmath`, `graphicx`); fonts, hyperref, footer, paper size and margins are left to the team (style_reference.md §9). Figures sit at the end of the section they belong to; `figure*` for PDFs wider than 300 pt, `figure` otherwise.
- Feedback items per citation key come only from the item sections of PROFESSOR_FEEDBACK_MATRIX.md (`south2025authdelegation_icml` mapped to `south2025position`). 22 keys are not named by any item and have an empty list.
- The overlap check compares the document body only. It drops comments, LaTeX command names and the arguments of cite/ref/label/includegraphics/begin/end/section commands. It compares against every non-binary file under `research_phase2/` except the files being checked. Run length is 12 as the task asks; DECISIONS D13 suggested 8. D13's separate "any line of `equation_reference.tex`" rule is not implemented. A copied equation is caught only if it yields 12 or more word tokens.
- `check_paper.py` exits 1 on any finding, placeholders included, so the skeleton is never reported as ready to submit.

## Issues found

- **`01_literature/references.bib` l.314**: a `%` comment contains `SecAssure@ESORICS'26`. BibTeX ignores `%` outside entries, so the `@` probably starts a bogus entry and produces an error message on Overleaf (**UNVERIFIED**: no TeX). Both `refs.bib` files are byte copies, so the fix belongs in the source (drop the `@`).
- An empty bibliography (no live `\cite`) probably makes LaTeX report "perhaps a missing \item" on Overleaf until the first `\cite` (UNVERIFIED). This is noted in the Overleaf README.
- No `claim_id` exists for E5 or credential sizes (F4, F6). The outline says a claim_id must be added before any of those numbers is quoted.
- **Repo state changed outside this task.** At the end of my session, `git status --short` showed `CONTRIBUTIONS.md`, `README.md` and `gates/G1.ok`-`G5.ok` as modified (mtimes 11:20-11:28, before my first write at about 11:31). `research_phase2/` is now listed in `.git/info/exclude`, so it no longer shows as untracked. I touched none of these. The status at build time is recorded in `workspace/provenance.json` (`git_status_short`).
- CLAUDE.md asks for a CONTRIBUTIONS.md entry per task, but this task's rules forbid editing that file. The team should add one. Closest workstream: WS-C (statistics and figures; PRD §11). Requested by the research_phase2 workflow (Round 6-7), not by a named member.

## UNVERIFIED

- Overleaf compile of `main.tex` (no local TeX): figure sizing at `\textwidth`/`\columnwidth`, empty-bibliography behaviour, the BibTeX `@` issue, and that Overleaf ships `IEEEtran.cls`/`.bst` (stated from general TeX Live knowledge, not checked).
- The citation records: p06 copied r01/a02 verification fields and did not re-check any record against its source.
- VERIFIED course rows rest on a01's text extraction of course documents from an earlier offering. They are not confirmed for this offering (DECISIONS D01).
- `evidence.status = verified` means only that the pointer resolves (the file exists, the line range fits, the claim_id glob matches, or the git object exists). The cited content was not re-read for every pointer.
- The S-AR9 scripts were not run. Agreement with them rests on my re-implementation of the rules I read.
- Whether the team accepts the p01 operationalisations quoted by `claim_id` in the log (DECISIONS D14).
