> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a12-paperorchestra (Round 1/2)

**Status: complete.** All three assigned files are written. The open items are team decisions, listed below under Recommendations.

## Assigned task

Study PaperOrchestra (the paper, google-research/paper-orchestra and Ar9av/PaperOrchestra) without installing or running anything. Record its stages, file names, JSON schemas, validators, external-API exposure and licences, and what must change so the writing stage yields evidence-backed outlines and section requirements instead of prose. Inspect the Phase I paper's structure, style and formatting weaknesses.

Write three files:

- `08_paper_orchestra/README.md`
- `08_paper_orchestra/schemas.md`
- `09_paper/style_reference.md`

## Inputs inspected

**Web.** Each page was read as text only; nothing was executed.

| Source | Version | How |
|---|---|---|
| `https://arxiv.org/abs/2604.05018` | — | WebFetch |
| `https://arxiv.org/html/2604.05018v1` | — | WebFetch; first 100k of about 172k characters |
| `github.com/google-research/paper-orchestra` | commit `290527df7be696e772d2adff1ee257cfe2224bc5` (2026-12-02) | GitHub API for metadata and tree; raw text of README, requirements, `paper_writing_cli.py`, `methods/paper_writer*.py`, `methods/agents/*.py`, `methods/prompts/outline_agent.py`, `utils/scholar_utils.py`, `utils/llm_backend_utils.py`, `templates/cvpr2025/{template.tex,guidelines.md}`, LICENSE header |
| `github.com/Ar9av/PaperOrchestra` | commit `bd37acd31b96be75df0ac93f97070aa80c354c2c` (2026-12-02) | Tree via `api.github.com`; 92 doc/schema files and 64 `.py` files as raw text from `raw.githubusercontent.com` |

Read in full or in the relevant parts:

- every `SKILL.md`;
- `paper-orchestra/references/{io-contract, pipeline, profiles}.md`;
- the outline schema files;
- `shared/{handoff_schemas, research_brief_template}.md`;
- `docs/paper-fidelity.md`;
- `claim-evidence-audit/references/schemas.md`;
- the key validator scripts.

**Local.**

- `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` (all 330 lines).
- `Cryptographic_Authorization_Overleaf_Project.zip`: `unzip -l`, then extracted to scratch and diffed.
- `phase 1 data/tmp/overleaf_agent_auth_project/main.tex` (diff only).
- `phase 1 report.pdf`: pypdf metadata, fonts, mediabox and text; pages 1, 3, 6 and 8 rendered to PNG with `sips` and viewed.
- `../Cryptography/Project Materials/{Instruction 1.pdf, Mid-sem Report Instructions.pdf, Cryptography Report Phase 1 and 2.pdf}`: text and headings.
- `../Cryptography/BITS F463-CRYPTOGRAPHY-Final.docx`: evaluation scheme rows.
- `docs/PRD.md` (header, §7, §10, §13, §14); `docs/SPEC.md` (§4.1, §14, §18, headings); `capauth/eval/figures.py:1–31`; `Makefile` targets; `config.yaml:18`.
- `results/` folder listing; `results/20261129-1310-e6b0d11/manifest.json` keys only (`git_commit`, `git_dirty`, `problems`, `kind`, `splits`, `recordings`).
- **Not opened:** any `cases.csv` or `e*.csv` content, and any test-split file.

## Files written

- `research_phase2/08_paper_orchestra/README.md`
- `research_phase2/08_paper_orchestra/schemas.md`
- `research_phase2/09_paper/style_reference.md`
- `research_phase2/11_agent_worklogs/agent_outputs/a12-paperorchestra.md` (this file)

Scratch only, not deliverables, under `<scratchpad>/phase2/a12/`:

- `web_ar9av/`, `web_google/`: raw text copies;
- `overleaf_zip/`;
- `phase1_pdf_text.txt`, `course_*.txt`;
- `render/*.png`;
- `scripts/{pdfinfo,pdfbox,split}.py`: my own pypdf helpers.

## Commands run (all read-only for the repo)

- `curl` to `api.github.com` and `raw.githubusercontent.com`, saving text files to scratch.
- `unzip -l`, `unzip -o -d <scratch>`, `diff`, `shasum -a 256`, `grep`, `sed`, `find`, `ls`.
- `/opt/anaconda3/bin/python` with the already-installed pypdf, running my own scripts on local PDFs.
- `sips` to render PDF pages to PNG.
- `which pdflatex latexmk xelatex lualatex kpsewhich bibtex`: all not found.

Not done: no installs, no git write operations, no `make` targets, no Ollama or LLM calls, no PaperOrchestra code executed.

## Verified findings, with evidence

1. **The paper.** arXiv:2604.05018 exists: "PaperOrchestra: A Multi-Agent Framework for Automated AI Research Paper Writing", by Yiwen Song, Yale Song, Tomas Pfister and Jinsung Yoon; v1 dated 6 Apr 2026; licence CC BY 4.0 (arXiv abs page). Its Ethics statement calls the system assistive, with humans accountable (HTML).
2. **The stages.** Outline (1 call) → Plotting and Literature Review in parallel (about 20–30 calls each) → Section Writing (1 multimodal call) → Content Refinement (about 5–7 calls). Optional extras: Step 3.5 reconciliation, a claim-evidence audit and provenance. Sources: S-AR9 `skills/paper-orchestra/SKILL.md:45–61`, `references/pipeline.md`; paper App. B (HTML).
3. **Exact schemas.** These are recorded in `schemas.md`:
   - `outline.json`: `outline_schema.json`, cross-checked against the S-GOOG prompt keys;
   - `citation_pool.json`: `dedupe_by_id.py:79–89`;
   - `refs.bib`: `bibtex_format.py`;
   - `worklog.json`: `apply_worklog.py:48–78`;
   - the claim-audit files;
   - `provenance.json`: documentation only.
4. **Internal conflicts in S-AR9.** `handoff_schemas.md` disagrees with the code on the outline, the citation pool and the worklog; `provenance.json` has no writer; the `figure_id` rule differs between the schema regex and the validator script. Details in `schemas.md` § 11.
5. **Licences.**
   - S-GOOG: Apache-2.0 (GitHub API and LICENSE).
   - S-AR9: MIT, plus a note that the prompts are excerpted from the paper; the API reports "NOASSERTION".
   - Paper: CC BY 4.0.
6. **External exposure.**
   - S-GOOG uses only Gemini or OpenAI backends (`utils/llm_backend_utils.py`); literature discovery uses Gemini GoogleSearch (`literature_review_agent.py:87`); Semantic Scholar is called through `requests` (`scholar_utils.py:62`).
   - S-AR9 has 7 `urllib` scripts calling the S2, Crossref, OpenAlex, Exa, Tavily, Serply and Keenable APIs, and the PaperBanana wrapper imports third-party code that calls Gemini or OpenRouter.
   - The aggregator scans the current directory and `~` by default.
7. **The Phase I PDF is not the Phase I `.tex`.** The PDF (2026-11-22) has the real author block and a footer; the `.tex` and the zip `main.tex` are byte-identical older drafts (sha256 `a215ee68…`) with "Member 2/3" placeholders.
8. **Phase I format.**
   - IEEEtran 10 pt conference, US Letter, pdfTeX with newtx (TeXGyreTermesX fonts).
   - Body 10 pt, tables 9 pt.
   - Left text edge at about 0.68 in, against the course's 1 in.
   - No page number on p.1; no figures; hand-written `thebibliography`.
9. **Professor item 1 confirmed.** The "Draft status" AI note is printed on p.1 (PDF, and `.tex:75`).
10. **Equation (5) is broken.** It renders "outext−ofext−scope" because of literal TAB characters at `.tex:281–282` (see the p.8 render).
11. **Professor item 8 confirmed.**
    - The Table II row 1 vs §III-A contradiction (p.7 vs p.2).
    - Garbled Table I rows 2 and 3 (p.6).
    - The §III-G broken sentence (p.4).
    - Mixed I/we/you voice (pp. 2, 4, 9).
12. **Course format.** Times New Roman 10 pt, single spacing, 1 in margins, page numbers bottom centre, 6–10 pages excluding references (Phase 1), IEEE or APA references; abstract 150–250 words; 4–6 keywords; a contribution statement is required (Mid-sem Report Instructions.pdf pp. 1–5).
13. **The CapAuth figures already match IEEE column widths.** WIDE = 7.16 in and NARROW = 3.5 in, saved as vector PDF with TrueType fonts (`capauth/eval/figures.py:12–16`).

## Remaining uncertainty

- The paper's appendix page numbers as given by S-AR9: not checked against the PDF, since I am not a literature agent and did not download it.
- The source of the submitted Phase I `.tex` (probably Overleaf).
- The Phase II page limit and deadline. PRD says 20 pages and "before 10 Dec 2026"; the course handout lists May 2026 dates.
- Without TeX, untested: the IEEEtran footer and page-1 numbering, `\textwidth`, the effect of `geometry`, and whether IEEEtran.bst prints `eprint`.
- Scripts read only partly: `validate_schema.py`, `diff_outlines.py`, `figure_lint.py`, `metric_sanity.py`, `audit_report.py`, `table_lint.py`. Their exact output fields are marked in `schemas.md`.
- Which `results/` run is final for the paper. The latest local run is `20261129-1310-e6b0d11` at commit e6b0d11, not HEAD; the v1.0 `make all` is still to come.

## Recommendations (for the team)

1. Treat PaperOrchestra as a file contract plus evidence gates. Do not use its writing, refinement, plotting or aggregator stages (README §§ 2, 6, 8).
2. Build `outline.json` with the evidence-backed `SectionSpec` (`schemas.md` § 12.1), then per-section `09_paper/authoring_notes/*.md`. The team writes every sentence.
3. Rebuild these checks natively in stdlib Python, after approval: orphan-cite, numbers-vs-log, log provenance, figure coverage, labels/placeholders, a forbidden-content grep (the "Draft status" line and TABs in math), and provenance (README § 7).
4. Fix the 20 Phase I defects listed in `style_reference.md` § 7 when the Phase I part is carried into the 20-page report.
5. Decide margins (course 1 in vs Phase I layout), paper size (Letter vs A4), contribution-statement placement, and whether any AI critique of drafts is allowed.
6. `CONTRIBUTIONS.md` was **not** updated, because the hard rules restrict this agent to its assigned files. The team should record the workstream and requester there if wanted.

## Dependencies on other agents

- **Literature agents (01):** verified records to fill `citation_pool.json`, covering professor items 3, 4 and 6.
- **Experiments and figures agents (05, 07):** the final run id and hashes for `experimental_log.md` and `figures.json`.
- **Paper or structure agents (09):** a choice of section skeleton (`style_reference.md` § 10).

## Completion status

Complete for Round 1. No blockers.
