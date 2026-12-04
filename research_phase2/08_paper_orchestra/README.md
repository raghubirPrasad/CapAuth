> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# 08_paper_orchestra: adapting PaperOrchestra to the CapAuth Phase II report

Agent key `a12-paperorchestra`, 4 Dec 2026. I only read sources: nothing was installed or run, and no LLM was called. Exact field-level schemas are in `schemas.md` in this folder. Phase I format facts are in `../09_paper/style_reference.md`.

## 0. Bottom line

- **Use PaperOrchestra as a file contract, not as a writer.** Keep its input tuple, `outline.json`, the citation pool, the claim-evidence audit and provenance. Drop or replace every stage that writes manuscript prose: Step 3's Intro/Related Work drafting, Step 4 Section Writing and Step 5 Content Refinement.
  - Why: the course forbids AI-generated report content (Mid-sem Report Instructions.pdf p.1 header "No AI Generated content"; professor feedback item 1; PRD header).
- **Do not install or run either PaperOrchestra implementation.**
  - The official CLI sends every input to Gemini or OpenAI.
  - The skill pack hands all reasoning to the host agent and runs third-party scripts.
  - Our hard rules forbid installs and running third-party code, and CLAUDE.md forbids new dependencies without a SPEC update.
  - Anything we want from them we rebuild natively later as small deterministic checks, with the team's approval (§ 7).
- **The most useful part for us is the evidence machinery**, not the writing:
  - the outline's per-subsection bullets and citation hints;
  - `<!-- src: … sha256 -->` provenance tags in the experimental log;
  - number-vs-log consistency;
  - the claim → evidence map;
  - the orphan-citation check;
  - `provenance.json`.

## 1. Verified facts about PaperOrchestra

| Fact | Evidence |
|---|---|
| The paper exists: "PaperOrchestra: A Multi-Agent Framework for Automated AI Research Paper Writing", by Yiwen Song, Yale Song, Tomas Pfister and Jinsung Yoon. arXiv:2604.05018v1, submitted 6 Apr 2026, categories cs.AI / cs.LG / cs.MA, licence CC BY 4.0. | `https://arxiv.org/abs/2604.05018`, read 4 Dec 2026. The S-GOOG README lists the affiliation "Google Cloud AI Research". |
| The paper's structure is §3 Task and Dataset (3.1 Task Formulation, 3.2 Dataset Construction), §4 PaperOrchestra (five steps), §5 Experiments, Ethics Statement, and appendices A (Limitations), B (Computational Cost), C, D.1–D.5 and F.1–F.3 (Prompts). | `https://arxiv.org/html/2604.05018v1`; I read only the first 100k of about 172k characters. |
| The paper states that Steps 2 and 3 run in parallel. The writing backbone is Gemini-3.1-Pro; literature discovery uses Gemini-3-Flash with Google Search grounding; citations are verified with Semantic Scholar. The total is about 60–70 LLM calls. | HTML, §4, App. B and App. D.1 |
| The paper's Ethics statement calls the system an assistive tool, with human researchers accountable for the claims. | HTML, Ethics Statement |
| The official code is `google-research/paper-orchestra`, Apache-2.0, at commit `290527d`. It needs Gemini or OpenAI keys; the Semantic Scholar key and SMTP settings are optional. The dataset is not included. | README; `utils/llm_backend_utils.py`; GitHub API |
| The community skill pack is `Ar9av/PaperOrchestra`, MIT plus a note on the paper's prompts, at commit `bd37acd` (2 Dec 2026). It has 10 skills: the orchestrator, 5 step agents, paper-writing-bench, paper-autoraters, claim-evidence-audit and agent-research-aggregator. | `LICENSE`; `README.md`; tree listing via `api.github.com` |
| Its "verbatim prompts" are excerpted from the paper's appendix. I did not reproduce them here. | `LICENSE` note; `docs/paper-fidelity.md` |
| The paper's ICLR/CVPR cutoff rule and its 90% citation-integration rule are benchmark conventions, not requirements for us. | `skills/literature-review-agent/SKILL.md` § 0 and § 6 |

**UNVERIFIED:**

- the page numbers S-AR9 gives for the paper's appendix (I did not read the PDF);
- the project page `yiwen-song.github.io/paper_orchestra/` (link taken from the arXiv record; not opened).

## 2. Pipeline stages: inputs, outputs, what we do with each

Paths are S-AR9 workspace paths; § 0 of `schemas.md` maps them to S-GOOG.

| Stage | Reads | Writes | LLM calls (App. B) | External services | Our decision |
|---|---|---|---|---|---|
| 0. Pre-flight | `inputs/{idea.md, experimental_log.md, template.tex, conference_guidelines.md, figures/}` | `tex_profile.json` | 0 | none (local `subprocess` for the TeX probe) | **Keep the checks** (rebuilt natively). No TeX is installed on this machine, so there is no TeX probe. |
| (opt.) Aggregator | the current directory and `~` by default; agent caches `.claude/`, `.cursor/`, … | `inputs/idea.md`, `inputs/experimental_log.md`, `ara/*.json` | 1 per batch of about 50 KB, plus 1 | host LLM | **Drop.** It would read `secrets/`, test-split corpus files, results recordings and session transcripts. |
| 1. Outline | I, E, T, G | `outline.json` (`research_brief.md` §1) | 1 | host LLM | **Keep, modified.** AI or the team builds an *evidence-backed* outline (schemas.md § 12.1); the team reviews it. No prose. |
| 2. Plotting | `outline.plotting_plan`, I, E, `inputs/figures/` | `figures/<figure_id>.png` and `captions.json` | about 20–30 | host LLM plus vision; optional PaperBanana → Gemini or OpenRouter | **Drop.** F1–F6 already exist from `capauth figures` under the house rules: grayscale, serif, `_vNN` names, never overwritten (`capauth/eval/figures.py:12–31`, SPEC §14). Captions are written by the team. |
| 3. Literature review | `outline.intro_related_work_plan`, G, I, E | `citation_pool.json`, `refs.bib`, `drafts/intro_relwork.tex`, `cross_verification_report.json` | about 20–30 | web search; S2, Crossref and OpenAlex APIs; optional Exa, Tavily, Serply or Keenable | **Keep the pool and bib only.** Fill them from the literature agents' verified notes (01_literature). **Drop the Intro/Related Work drafting.** |
| 3.5 Reconciliation | outline plus pool | `outline_reconciled.json`, `reconciliation_summary.md` | 1 | host LLM | **Optional**, as a team-reviewed diff of the outline only. |
| 4. Section writing | everything above plus figure images | `drafts/paper.tex` | 1 (multimodal) | host LLM | **Replace** with "section authoring requirements" (§ 6). The team writes `09_paper/sections/*.tex`. |
| 5. Content refinement | `paper.tex`, PDF, E, pool | `refinement/…`, `final/paper.{tex,pdf}` | about 5–7 | host LLM | **Replace** with human review plus deterministic gates. An AI critique, if the team allows it, gives findings only and never rewrites (§ 6). |
| 5.5 Claim-evidence audit (opt.) | final tex, E, `refs.bib` | `claim_audit/*` | 0 (opt-in source checks) | none in the core; source fetch is opt-in | **Keep**, and make it mandatory for numeric claims (rebuilt natively). |
| 6. Compile and provenance | final tex | `final/paper.pdf`, `provenance.json` | 0 | none | **Keep.** Compile on Overleaf: there is no local TeX (`which pdflatex latexmk` found nothing). Write `provenance.json` with the run ids. |

## 3. Data-exposure risks per stage

| Stage | What leaves the machine | Risk for us | Evidence |
|---|---|---|---|
| Aggregator | Content of every log it discovers, sent to the host LLM | **High.** It could pull test-split text, `secrets/` keys and transcripts. | S-AR9 `agent-research-aggregator/SKILL.md` (inputs table); `references/log-formats.md:203` treats `.env` and `*.key` as credential-like files |
| Outline, section writing, refinement | idea, log, template, guidelines, full drafts, the PDF and figure images, sent to the host LLM (cloud). S-GOOG sends them to Gemini or OpenAI. | **High** for authorship: the output is AI-written report text. Medium for data, since the inputs are aggregate only. | S-AR9 `paper-orchestra/SKILL.md` §§ 1, 4, 5; S-GOOG `methods/paper_writer.py:93–176` |
| Literature discovery | Search queries derived from the outline, sent to the host's search engine (S-GOOG: Gemini `GoogleSearch` tool) | Low to medium: it reveals the topic, not data | S-AR9 `literature-review-agent/SKILL.md` § 1; S-GOOG `literature_review_agent.py:87, 468` |
| Citation verification | Candidate titles sent to `api.semanticscholar.org`, `api.crossref.org` and `api.openalex.org`. Optional `PAPER_ORCHESTRA_MAILTO`, `CROSSREF_MAILTO` or `OPENALEX_MAILTO` addresses go out as a mailto parameter or User-Agent. | Low. **Never set a personal email.** | `crossref_client.py:13–15, 51–53`; `cross_verify.py` docstring |
| Optional search backends | Queries go to Exa, Tavily, Serply or Keenable and require an API key in the environment (Keenable can run without one) | Not needed | `literature-review-agent/SKILL.md` § 1 options |
| PaperBanana | `idea.md` content and figure objectives go to Gemini or OpenRouter, through third-party code imported from `PAPERBANANA_PATH` | **High**, and it also breaks the figure house rules | `plotting-agent/SKILL.md` § 4; `scripts/paperbanana_render.py:56–135` |
| Claim audit, optional Phase 4 | The host fetches each cited source | Low; it reads public pages only | `claim-evidence-audit/SKILL.md` Phase 4 |
| S-GOOG demo | Optional SMTP email (`SMTP_EMAIL`, `SMTP_PASSWORD`) | Not relevant; do not use | S-GOOG README |

The CapAuth LLM rule (CLAUDE.md "LLM calls") covers the Ollama agent model. PaperOrchestra's host LLM falls outside that rule, but under the course's ban on AI-written content. Both together mean no PaperOrchestra stage may produce report text.

## 4. Native adaptation design

```text
PRD/SPEC + code ──(AI or team, bullets with pointers)──► 08/inputs/idea.md
results/<run>/tables/*.csv ──(deterministic export, src tags)──► 08/inputs/experimental_log.md
course PDFs + PRD §14 ──(AI, pointers)──► 08/inputs/conference_guidelines.md
09_paper/build/template.tex  (IEEEtran skeleton, headings only; team-owned)
results/<run>/figures/F*_vNN.pdf ──(manifest + sha256)──► 08/inputs/figures.json
01_literature verified notes ──► 08/citation_pool.json ──► 09_paper/build/refs.bib
                     │
                     ▼
08/outline.json  (evidence-backed SectionSpec, schemas.md §12.1; team approves)
                     │
                     ▼
09_paper/authoring_notes/<NN>_<section>.md  (requirements per section; no prose)
                     │
           TEAM WRITES 09_paper/sections/*.tex  (only humans author text)
                     │
                     ▼
gates: orphan-cite · numbers-vs-log · figure/table coverage · equation/label check ·
       forbidden-content grep (AI-note, "Draft status", placeholders) · provenance
                     │
                     ▼
08/claim_audit/*  +  08/refinement/worklog.json (human review log)  +  08/provenance.json
```

Principles:

1. **Humans write every sentence of the report.** AI artefacts are inputs, requirement lists, evidence maps and check reports.
2. **Every number traces to a file.** A claim's evidence pointer must resolve to `results/<run>/tables/*.csv` or another repo file at a recorded commit or sha256.
3. **Literature comes only from verified records.** The pool is filled from 01_literature notes with a local PDF and its sha256, or with an official URL. Nothing goes into `refs.bib` without a pool record.
4. **Figures and tables come from the CapAuth pipeline**, never from PaperOrchestra plotting. `results/` is gitignored and absent from teammates' clones, so the paper build needs copies in `09_paper/figures/`, recorded in `provenance.json`.
5. **No test-split text anywhere in 08/09.** Aggregate CSVs only. The latest local analysis run is `results/20261129-1310-e6b0d11`: kind `replay`, splits `["test"]`, git commit `e6b0d11…`, `git_dirty: false`, `problems: []`, built from recordings `20261128-0212-fa3c621` (its `manifest.json`). The v1.0 `make all` will create a new run id. The final run id is **UNVERIFIED** until the code freeze.

## 5. File-by-file mapping with schema sources

| PaperOrchestra file | Schema source (S-AR9 @ `bd37acd` unless noted) | Our path | Producer | Adaptation |
|---|---|---|---|---|
| `inputs/idea.md` | `paper-orchestra/references/io-contract.md` § idea.md; `validate_inputs.py:38–47`; `check_idea_density.py` | `08_paper_orchestra/inputs/idea.md` | AI may assemble fact bullets with pointers; the team approves | Dense headings. Each bullet points to PRD §2.1 or SPEC §§ 2–7. Contribution claims are copied by reference to PRD §2.1, never reworded. |
| `inputs/experimental_log.md` | `io-contract.md` § experimental_log; `validate_inputs.py:50–64`; `extract_metrics.py`; `claim-evidence-audit/scripts/log_provenance.py` | `08_paper_orchestra/inputs/experimental_log.md` | deterministic export script (to be written, not yet approved) | schemas.md § 12.2: `src` tags with sha256, aggregate CSVs only, `## Derived` section, no "Table N" references |
| `inputs/template.tex` | `validate_inputs.py:67–77` | `09_paper/build/template.tex` | team | IEEEtran skeleton per `../09_paper/style_reference.md` § 9; headings only |
| `inputs/conference_guidelines.md` | `validate_inputs.py:80–92`; `profiles.md` | `08_paper_orchestra/inputs/conference_guidelines.md` | AI from course PDFs and PRD §14, with pointers | Page limit: "20 pages" (PRD §14; course source **UNVERIFIED**). Format: Times New Roman 10 pt, 1-inch margins, page numbers bottom centre, IEEE or APA references (Mid-sem Report Instructions.pdf p.5). Rubric rows from PRD §14. Profile: `audit-report`, because limitations and negative results must be stated. |
| `inputs/figures/` and `figures/captions.json` | `io-contract.md`; S-GOOG `figures/info.json` (`section_writing_agent.py:81–106`) | `08_paper_orchestra/inputs/figures.json` → `results/<run>/figures/F1…F6_vNN.pdf` | deterministic manifest | schemas.md § 12.4: PDF vectors; WIDE 7.16 in → `figure*`, NARROW 3.5 in → `figure` (`capauth/eval/figures.py:16`); captions by the team |
| `outline.json` | `outline-agent/references/outline_schema.json`; `validate_outline.py` | `08_paper_orchestra/outline.json` | AI draft of structure and evidence; team approval | `plotting_plan` = inventory of F1–F6 (`plot_type: plot`, `data_source: experimental_log.md`). Architecture or sequence diagrams are `diagram` entries that the team draws (course Phase 2 asks for sequence diagrams: Instruction 1.pdf p.2 item 5). `section_plan` uses § 12.1 fields. Extra fields keep the schema valid. |
| `citation_pool.json` | `dedupe_by_id.py:79–89`; `validate_pool.py:31–33` | `08_paper_orchestra/citation_pool.json` | from 01_literature verified records | § 12.3 extra fields. No S2 discovery loop. The 90% citation rule is dropped. |
| `refs.bib` | `bibtex_format.py` | `09_paper/build/refs.bib` | generated from the pool, then checked by the team | Fields suited to IEEEtran.bst: `@misc` with `howpublished` or `url` for arXiv and IETF drafts, RFCs as `@misc` or `@techreport`. `bibtex_format.py` emits `eprint`/`archivePrefix`, which IEEEtran.bst probably does not print (**UNVERIFIED**: no TeX to test). |
| `drafts/intro_relwork.tex`, `drafts/paper.tex` | `literature-review-agent/SKILL.md` § 5; `section-writing-agent/SKILL.md` | **none from AI** → `09_paper/authoring_notes/*.md` (requirements) and `09_paper/sections/*.tex` (team) | team | § 6 below |
| `refinement/worklog.json`, `iter<N>/` | `apply_worklog.py:48–78` | `08_paper_orchestra/refinement/worklog.json` | team (human review log) | schemas.md § 12.5; no automated reviewer score loop |
| `claim_audit/*` | `claim-evidence-audit/references/schemas.md`; `numeric_consistency.py` | `08_paper_orchestra/claim_audit/` | native deterministic checks (to be written) | The numeric threshold is a team decision (suggested: every non-trivial number maps to the log or the `Derived` section) |
| `provenance.json` | `io-contract.md` § provenance (DOC only) | `08_paper_orchestra/provenance.json` | deterministic | Add `git_commit`, `results_run_ids`, `recordings` ids, `corpus/MANIFEST.sha256` hash, `config.yaml` sha256, figure sha256 |
| `research_brief.md` | `shared/research_brief_template.md` | optional: `08_paper_orchestra/research_brief.md` | AI notes | Internal notes only; never pasted |
| `tex_profile.json` | `check_tex_packages.py` | not used | — | Overleaf compiles; local TeX absent |

## 6. Changes to the writing stage

What Step 4 hands the team, per section: `09_paper/authoring_notes/<NN>_<section>.md`, generated from `outline.json` § 12.1. Each file holds bullets and tables only:

- the rubric row (PRD §14), page budget and owner (all team decisions);
- the requirement list (the `content_bullets`);
- the evidence table: pointer, sha256 or commit, and status;
- the figures, tables and equations to reference;
- allowed citation keys (pool only);
- the professor-feedback items addressed;
- a "must not claim" list (PRD §2.1 limits);
- an open-questions list.

AI roles:

| Allowed (internal artefacts) | Not allowed |
|---|---|
| Assemble and validate inputs from repo files | Draft any report paragraph, abstract, caption or conclusion |
| Propose outline structure and evidence pointers | "Humanise", paraphrase or polish team text (S-AR9 `shared/writing_quality_check.md` is an "Anti-AI-Prose Checklist": exactly what we must not use) |
| Run deterministic gates; list findings with line numbers | Rewrite team text after a review (PaperOrchestra Step 5) |
| Check citations against official records | Use `style_profile.md` voice imitation (`handoff_schemas.md` Schema 5) |
| Produce a structural critique of a team draft as bullets, if the team agrees | Run the anti-leakage gate unchanged: it would flag our real author block (`anti_leakage_check.py` title-block rules) |

The PaperOrchestra refinement rule against stating limitations (`content-refinement-agent/SKILL.md`, "Never explicitly state a limitation") conflicts with our need to state limitations (PRD §14). **Do not adopt it.**

## 7. Deterministic gates we would rebuild natively (proposals; none written or run)

| Gate | Modelled on | Fails when |
|---|---|---|
| Orphan citation | `section-writing-agent/scripts/orphan_cite_gate.py` | a `\cite{k}` has no `@…{k,` in `refs.bib`, or a pool key is cited without a pool record |
| Numbers vs log | `claim-evidence-audit/scripts/numeric_consistency.py` | a number in the `.tex` body, captions or tables appears neither in `experimental_log.md` nor in its `Derived` section (allowing for rounding) |
| Log provenance | `log_provenance.py` | a `src` file is missing or its sha256 has changed |
| Figure coverage | `plotting-agent/scripts/figure_lint.py --paper` | an `\includegraphics` target is missing, or a figure in `figures.json` is never referenced |
| Labels | `handoff_schemas.md` Schema 3 | a `\ref` has no `\label`, or a placeholder (`TODO`, `XX`, `???`) remains |
| Forbidden content | new | the `.tex` contains "Draft status", "AI-generated", "source-grounded working draft" or a literal TAB inside math (the Phase I Eq. 5 bug; style_reference § 7) |
| Provenance | `io-contract.md` § provenance | any hash is missing for inputs, figures or the final PDF |

Write these in the repo's language (Python ≥ 3.11, stdlib) under a team-chosen path, only after approval. They must not live in the security-code paths listed in CLAUDE.md, and they must not import `capauth.broker` or `capauth.constraints`.

## 8. Conflicts with CapAuth house rules

| PaperOrchestra default | House rule | Resolution |
|---|---|---|
| 300 DPI PNG figures, "muted academic colours", generated per run | Grayscale by default, serif font, `_vNN` names, never overwrite (CLAUDE.md "Figures"; SPEC §14) | Use the F1–F6 PDFs; no plotting agent |
| The aggregator scans caches and the home directory | Never read test-split files; never log prompts or keys (CLAUDE.md) | No aggregator |
| Host LLM writes and refines | AI-generated report text is not evaluated (course) | Requirements only (§ 6) |
| `pip install -r requirements.txt` (jsonschema, python-Levenshtein, reportlab, matplotlib, pypdf) | No new dependency without updating `pyproject.toml` (CLAUDE.md) | Stdlib re-implementation, or a team decision to add a dependency |
| Anonymised author block (anti-leakage) | The course needs names, IDs and a contribution statement (Mid-sem Report Instructions.pdf p.1) | Skip the anti-leakage gate |

## 9. Decisions for the team

1. Whether any AI-produced critique of team drafts is acceptable under the course rule, or whether only deterministic gates may run.
2. Section owners and page budgets per section (PRD §14 says 20 pages; where that number comes from is **UNVERIFIED** in the course files on this machine).
3. Whether to rebuild the gates in § 7, and where they live.
4. Which `results/` run is final for the paper (after the v1.0 `make all`).
5. Whether arXiv and IETF items are acceptable references (PRD §13 Q7). This affects `refs.bib` entry types.
6. Whether to keep the PaperOrchestra field names exactly, so that `validate_outline.py` could be used later after vendoring (MIT allows it), or rename them.

## 10. Dependencies on other agents

- **Literature agents (01_literature):** verified records (PDF sha256 and URL) to fill `citation_pool.json`, especially the professor's items 3, 4 and 6: Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent and IsolateGPT.
- **Experiments and figures agents (05, 07):** the final run id, table and figure hashes, and which CSV columns are reportable.
- **Paper or structure agents (09):** the section skeleton choice. See `../09_paper/style_reference.md` § 10 for a candidate skeleton.
