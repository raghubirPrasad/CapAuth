> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Tonight's plan: CapAuth Phase II report (IEEE conference format)

Facts and checklists only. The team writes every sentence, caption, table cell text and equation.

## Inputs every writer keeps open

- Numbers: `research_phase2/05_experiments/number_sheet.csv` (348 claim rows, run `results/20261129-1310-e6b0d11`, src `fc7aca2a` = HEAD code hash). Quote a number only with its `claim_id`.
- Skeleton: `research_phase2/09_paper/overleaf/main.tex` (section comments = evidence pointers).
- Section sheets: `01_abstract_keywords.md` ... `13_references.md` in this folder.
- Tables: kit-tables output `research_phase2/09_paper/overleaf/tables/{e1_runauth,asr,mcnemar,e2_utility,e3_delegation,e4_latency,e6_protocol,e7_inscope,hypotheses}.tex`, already `\input` in main.tex (Evaluation; `hypotheses` in Conclusion); captions empty; map and open items in `overleaf/TABLES.md`.
- Feedback items: `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md` (items 1-12; summary table l.23-36).

## Step 0 (all three, 20 min): decisions that change the text

Write each answer on the "Team answer" line in `research_phase2/DECISIONS.md` (all D01-D20 are blank: `12_release/STATUS_CHECK_2026-12-04.md:59`).

| Decision | Recommended option (DECISIONS.md) | Affects sheets |
|---|---|---|
| D14 results readings (`DECISIONS.md:162-177`) | H2 point = pre-registered, Wilson = sensitivity; ASR excludes A14; C3-vs-C4 = granularity | 10, 12, 01 |
| D18 C3 baseline (`:198-206`) | (a) stated limitation; rename C3 "tool-level scope-string bearer" | 07, 10, 11 |
| D19 claim 1 framing (`:208-223`) | (b) adaptation of [1], neutral/negative result, stated assumption | 01, 03, 06, 08, 12 |
| D20 research artefacts (`:225-231`) | (a) check reference only; equations typeset by the team from `docs/SPEC.md` | all |
| D16 AI-assistance disclosure (`:185-190`) | disclose AI help for code and notes plainly; team writes the wording | 02 |
| D15 survey scope (`:179-183`) | drop r3, r6, r7, r8; cite AgentCap v2 | 04, 13 |
| D09 standard benchmark (`:121-130`) | (A) not run; stated limitation + design pointer | 10, 11 |
| Headings and figure set | keep main.tex order unless pages force cuts (page budget below) | all |

## Writing order

1. Body sections with ready facts, in parallel: 06 Design, 10 Evaluation, 04 Related Work, 05 Problem, 07 OAuth, 08 Security, 09 Implementation.
2. 11 Limitations (needs final wording of 10 and 08).
3. 03 Introduction, 12 Conclusion (summarise the body; same claim_ids).
4. 01 Abstract and Index Terms last (150-250 words, 4-6 keywords).
5. Captions for all 11 figures and the kit-tables tables.
6. 02 Contribution statement + D16 disclosure.

## Split for three writers (placeholders; reassign freely)

Mapped to PRD workstreams (`docs/PRD.md:215-238`).

| Writer | Sections (sheet) | Pages (budget) |
|---|---|---|
| Member A (WS-A, crypto and grants) | 04 Related Work; 06 System Design; E3 subsection of 10 | 2.25 + 3.75 + 0.5 = 6.5 |
| Member B (WS-B, broker and baselines) | 05 Problem; 07 OAuth comparison; 08 Security; 09 Implementation; E4, E5, E6 subsections of 10; 01 Abstract | 1.5 + 1 + 1.5 + 1 + 1.5 + 0.3 = 6.8 |
| Member C (WS-C, agent and evaluation) | 10 Evaluation (setup, E1, E2, UUA, C3-vs-C4, E7, live, benchmark status); 11 Limitations; 03 Introduction; 12 Conclusion | 2.5 + 1 + 1.25 + 0.5 = 5.25 |
| All | 02 Contribution statement; captions of own figures/tables; cross-check of another writer's numbers | 0.2 |

## Time boxes (relative to start T)

| Slot | Who | Task |
|---|---|---|
| T+0:00-0:20 | all | Step 0 decisions |
| T+0:20-0:35 | Member C | Overleaf upload and first compile (steps below); share link |
| T+0:20-3:20 | each | Body sections per the split; numbers only by claim_id |
| T+3:20-4:00 | C, then A, then B | Introduction, Conclusion, Abstract; all: captions |
| T+4:00-4:30 | rotate A->B->C->A | Cross-check every number against `number_sheet.csv` |
| T+4:30-5:00 | Member B | Download source, run `check_paper.py`, fix findings; page count |
| T+5:00-5:30 | all | Contribution statement, disclosure, final compile, read-through for voice (one "we") |
| T+5:30-6:00 | buffer | Submission upload; keep the PDF and source zip |

## Overleaf upload (from `overleaf/README.md`)

1. `cd "research_phase2/09_paper/overleaf" && zip -r ../capauth_overleaf.zip main.tex refs.bib figures tables` (include `tables/`: main.tex `\input`s nine of them; `overleaf/README.md:18`).
2. Overleaf: New Project -> Upload Project -> the zip.
3. Menu -> Compiler: pdfLaTeX; Main document: `main.tex`.
4. Do not upload `IEEEtran.cls`/`.bst` (Overleaf provides them; UNVERIFIED, no local TeX).
5. Known compile noise (`overleaf/README.md:23-27`): empty bibliography error until the first `\cite`; `refs.bib` l.314 comment contains an `@` (`SecAssure@ESORICS'26`) that BibTeX may trip on: delete the `@` in Overleaf's copy if it errors.
6. Preamble choices still open (`style_reference.md` §9): `10pt`, page numbers bottom centre (G09), Times (G06), 1-inch margins (G08) vs IEEEtran default.

## Pre-submit checklist

- [ ] Download Overleaf source (Menu -> Download -> Source), unzip to a new folder, then from the repo root:
  `"/Users/raghubirprasad/Documents/V/V CRYPTO/crypto_project/.venv/bin/python" research_phase2/09_paper/checks/check_paper.py <dir>/main.tex --bib <dir>/refs.bib` -> exit code 0.
- [ ] `check_paper.py` OVERLAP: no run of >= 12 words shared with any `research_phase2/` file (these notes included). No text pasted from `research_phase2/` (D20).
- [ ] `check_paper.py` FORBIDDEN flags "AI-generated"/"AI generated"/"as an AI": the D16 disclosure wording must avoid those strings or the team accepts that finding knowingly.
- [ ] Every number in the PDF matches its `claim_id` row in `number_sheet.csv` (value, numerator, denominator, CI); numbers without a claim_id (E5, credential sizes, test counts) match the file:line given in the sheet.
- [ ] Run id `20261129-1310-e6b0d11`, model `qwen3:8b`, digest `500a1f067a9f` stated in Setup (manifest).
- [ ] No placeholders: TEAM, TODO, empty `\caption{}` (11 figures + 9 kit-tables tables captioned by the team; every figure and table referenced in text, G10).
- [ ] `e3_delegation` "Cred. bytes" column is all `--` (no claim_id; `overleaf/TABLES.md`): add `E3.size.*` claim_ids or drop the column. `e4_latency` p50 values have no claim_id (`TABLES.md` table "Values not in number_sheet.csv").
- [ ] Contribution statement: one entry per member (G14); front-matter order title, names, IDs, contribution statement, abstract, keywords (G11).
- [ ] D16 AI-assistance disclosure: decision recorded; wording by the team.
- [ ] Abstract 150-250 words (G12); 4-6 keywords (G13).
- [ ] Every `\cite` key exists in `refs.bib`; UNVERIFIED-content references used only for abstract-level facts (`13_references.md`); `\nocite{*}` removed.
- [ ] Phase I defects fixed (`style_reference.md` §7 rows 1-20): no "Draft status" line, Eq. 5 without TAB bytes, Table II row 1 vs §III-A, one voice.
- [ ] Claims-not-to-make lists in every section sheet re-read once against the final PDF.
- [ ] Page count against the limit (20 pages is UNVERIFIED: `08_paper_orchestra/workspace/inputs/conference_guidelines.md` G01).
- [ ] Similarity/Turnitin reports if required (UNVERIFIED for Phase II, G21).
- [ ] `CONTRIBUTIONS.md` updated with who wrote which section (CLAUDE.md "Team and contributions").

## Page budget (total 20; the 20-page limit is UNVERIFIED, G01)

| Section | Pages | Sheet |
|---|---|---|
| Title, authors, contribution statement, abstract, keywords | 0.5 | 01, 02 |
| I Introduction | 1.25 | 03 |
| II Related Work | 2.25 | 04 |
| III Problem and Threat Model | 1.5 | 05 |
| IV System Design (5 figures, 4 of them full width) | 3.75 | 06 |
| V Comparison with OAuth / RFC 8693 | 1.0 | 07 |
| VI Security Analysis | 1.5 | 08 |
| VII Implementation and Testing | 1.0 | 09 |
| VIII Evaluation (6 figures + tables) | 4.5 | 10 |
| IX Limitations | 1.0 | 11 |
| X Conclusion | 0.5 | 12 |
| References | 1.25 | 13 |

- If the real limit is smaller: first cut candidates are `F4_v01` (sizes, no claim_id), `F6_v01` (E5, no claim_id), `key_management_v01` as a table instead of `figure*`, and merging V into IV or II (main.tex comment allows it).
