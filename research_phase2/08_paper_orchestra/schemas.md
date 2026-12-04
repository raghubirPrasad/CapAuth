> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# PaperOrchestra file schemas, as verified on 4 Dec 2026

Agent key `a12-paperorchestra`. These notes cover the file names and fields that each PaperOrchestra stage reads and writes, checked against the source code where possible. Section 12 holds the CapAuth extensions; they are proposals, not PaperOrchestra features.

## Status labels

| Label | Meaning |
|---|---|
| **CODE** | A script writes or enforces it. I read that script; I did not run it. |
| **DOC** | Only a Markdown reference in the repo states it. No script checked was found to enforce it. |
| **CONFLICT** | Two sources in the same repo disagree. The entry says which one to trust and why. |
| **UNVERIFIED** | Not checked, with the reason given. |

## Sources

| Id | What | Version pinned | How read |
|---|---|---|---|
| S-PAPER | Song, Song, Pfister, Yoon, "PaperOrchestra: A Multi-Agent Framework for Automated AI Research Paper Writing", arXiv:2604.05018v1, submitted 6 Apr 2026; arXiv lists cs.AI, cs.LG, cs.MA and licence CC BY 4.0 | v1 | `https://arxiv.org/abs/2604.05018` and the HTML at `https://arxiv.org/html/2604.05018v1`, first 100k characters only. PDF not downloaded: this agent is not a literature agent. |
| S-AR9 | `github.com/Ar9av/PaperOrchestra`, a skill pack for coding agents. Its LICENSE is MIT (2026, ar9av) plus a note that the verbatim prompts are excerpted from S-PAPER. The GitHub API reports `NOASSERTION` because of that note. | commit `bd37acd31b96be75df0ac93f97070aa80c354c2c` (2026-12-02) | 92 `.md`/`.json`/`.tex`/`.cff`/LICENSE files and 64 `.py` files from `raw.githubusercontent.com`, read as text only. Scratch copy at `<scratchpad>/phase2/a12/web_ar9av/files/`. |
| S-GOOG | `github.com/google-research/paper-orchestra`, the official code. Apache-2.0 (API and LICENSE header). The README says it is "not an officially supported Google product". | commit `290527df7be696e772d2adff1ee257cfe2224bc5` (2026-12-02) | README, `paper_writing_cli.py`, `methods/paper_writer*.py`, `methods/agents/*.py`, `methods/prompts/outline_agent.py`, `utils/scholar_utils.py` and `utils/llm_backend_utils.py`, read as text. Scratch copy in `.../a12/web_google/files/`. |

Page references to S-PAPER (for example "App. F.1, pp. 40–44") come from S-AR9's `docs/paper-fidelity.md`. **UNVERIFIED**: I did not open the PDF to check page numbers. The appendix headings themselves (App. B, C.1–C.3, D.1–D.5, E, F.1–F.3) were confirmed from the HTML.

---

## 0. The two implementations use different layouts

| Item | S-AR9 (skill pack) | S-GOOG (official CLI) | Status |
|---|---|---|---|
| Root | `workspace/`, built by `skills/paper-orchestra/scripts/init_workspace.py` | `--output_dir` (default `./paper_output_<timestamp>`) | CODE |
| Idea file | `workspace/inputs/idea.md` | `raw_materials/<idea_filename>`. The default is `idea_sparse.md` in `paper_writing_cli.py:44`, but `idea_dense.md` in `methods/paper_writer.py:36` (`write_single_paper`). | CODE; the S-GOOG defaults disagree with each other |
| Log | `workspace/inputs/experimental_log.md` | `raw_materials/experimental_log.md` | CODE |
| Template | `workspace/inputs/template.tex` | `<latex_template_dir>/template.tex`, copied to `latex_writeup/`, together with `guidelines.md`, `references.bib`, `preamble.tex` and the `.sty`/`.bst` files (see `templates/cvpr2025/`) | CODE |
| Guidelines | `workspace/inputs/conference_guidelines.md` | `<latex_template_dir>/guidelines.md` | CODE |
| Figures in | `workspace/inputs/figures/` | `raw_materials/figures/` plus `figures/info.json` | CODE |
| Outline | `workspace/outline.json` | `outline.json`, which the literature agent overwrites with `literature_agent_output/outline_v1.json` | CODE |
| Citations | `workspace/citation_pool.json` and `workspace/refs.bib` | `literature_agent_output/citation_map.json` and `references.bib` | CODE |
| Intro and Related Work draft | `workspace/drafts/intro_relwork.tex` | `literature_agent_output/updated_template.tex` | CODE |
| Full draft | `workspace/drafts/paper.tex` | `latex_writeup/raw_draft_paper.tex` | CODE |
| Refinement | `workspace/refinement/{worklog.json, iter<N>/}` | `content_refinement_workdir/{content_refinement_worklog.json, format_refinement_worklog.json, peer_reviews/review_<v>.json}` | CODE |
| Final | `workspace/final/{paper.tex, paper.pdf}` | `final_paper.pdf` at the root | CODE |
| LLM backends | The host coding agent's own model; the repo has no LLM client | Gemini or OpenAI only (`utils/llm_backend_utils.py`); defaults `gemini-3.1-pro-preview` and `gemini-3-pro-image-preview` (`paper_writing_cli.py:54–81`) | CODE |

---

## 1. Inputs, the (I, E, T, G, F) tuple

The tuple is defined in S-PAPER §3.1. The HTML gives I = Idea Summary, E = Experimental Log, T = LaTeX template, G = conference guidelines, F = optional figures. The output is P = (P_tex, P_pdf).

### 1.1 `idea.md` (I)

| Aspect | Value | Source | Status |
|---|---|---|---|
| Format | Markdown with H2 headings `Problem Statement`, `Core Hypothesis`, `Proposed Methodology (High-Level Technical Approach)` for the Sparse variant or `(Detailed Technical Approach)` for the Dense variant, and `Expected Contribution` | S-AR9 `skills/paper-orchestra/references/io-contract.md` § idea.md | DOC |
| Validator | Prints a WARN if the `Problem Statement` or `Core Hypothesis` heading is missing (regex `^#+\s*<heading>`); exit code 0 on WARN | S-AR9 `skills/paper-orchestra/scripts/validate_inputs.py:38–47` | CODE |
| Density gate | At least 50 words, and at least one of `hypothesis`, `propose`, `method`, `approach` or `contribution`. Exit 1 on fail, 2 if the file is missing. | `scripts/check_idea_density.py:9–50`, `skills/shared/handoff_schemas.md` Schema 5 | CODE |
| Optional | `inputs/style_profile.md` (author-voice calibration) | `handoff_schemas.md` Schema 5 | DOC. **Do not use**: it exists to imitate an author's voice. |

### 1.2 `experimental_log.md` (E)

| Aspect | Value | Source | Status |
|---|---|---|---|
| Headings | `# Experimental Log`, then `## 1. Experimental Setup` (Datasets, Evaluation Metrics, Baselines Compared, Implementation Details), `## 2. Raw Numeric Data` (Markdown pipe tables) and `## 3. Qualitative Observations` | `io-contract.md` § experimental_log.md | DOC |
| Rules | No "see Table N" or "Figure N"; past tense; no citations, URLs or author names; numbers must be exact, because they are the ground truth for later checks | same | DOC |
| Validator | WARN if `^##\s+1\.?\s*Experimental Setup` or `^##\s+2\.?\s*Raw Numeric Data` is missing. ERROR (exit 1) if `(see\|in\|from) (Figure\|Fig.\|Table\|Tab.) N` appears. The function **returns at the first WARN**, so a log that lacks the Setup heading is never checked for figure or table references. | `validate_inputs.py:50–64` | CODE (quirk) |
| Density gate | At least 1 Markdown table (a `\|---\|` separator line), at least 5 numbers, and Jaccard token similarity with `idea.md` below 0.5 | `check_idea_density.py`; `handoff_schemas.md` Schema 5 | CODE |
| Parsed by | `extract_metrics.py` reads only the `## 2. Raw Numeric Data` section and writes `{"tables":[{"label":str,"headers":[str],"rows":[[str]]}]}` | `skills/section-writing-agent/scripts/extract_metrics.py:1–35` | CODE |
| Provenance tags | `<!-- src: <path> sha256:<8–64 hex> -->` lines inside a `## ` section. Paths resolve against `--root`. An untagged section's numbers are listed. A section whose heading starts with `Derived` is exempt. | `skills/claim-evidence-audit/scripts/log_provenance.py:1–40` | CODE |
| Profile lines | The `audit-report` profile requires the lines `trivial baseline:` and `labels: a=N b=M`, checked by `metric_sanity.py` | `skills/paper-orchestra/references/profiles.md` | DOC (`metric_sanity.py` not read in full) |

### 1.3 `template.tex` (T)

| Aspect | Value | Source | Status |
|---|---|---|---|
| Required | `\documentclass` (ERROR if absent). WARN if there is no `\section{`. | `validate_inputs.py:67–77` | CODE |
| Also required | `\begin{document}` | `handoff_schemas.md` Schema 5 | DOC (`validate_inputs.py` does not check it) |
| Fallback | `init_workspace.py` writes an `article` template with TODO sections and `\bibliographystyle{plain}\bibliography{refs}` if none exists | `init_workspace.py:19–68` | CODE |

### 1.4 `conference_guidelines.md` (G)

| Aspect | Value | Source | Status |
|---|---|---|---|
| Content | Page limit (integer), mandatory sections, formatting (columns, font, margins), submission deadline | `io-contract.md` | DOC |
| Validator | WARN if the lowercased text lacks `page`. WARN if it lacks all of `deadline`, `cutoff` and `submission`. | `validate_inputs.py:80–92` | CODE |
| Alternative rule | Must contain one of `page limit`, `pages`, `page count` or `maximum` | `handoff_schemas.md` Schema 5 | **CONFLICT** with the validator; trust the validator |
| Use | `cutoff_date` (YYYY-MM-DD; a month alone means day 1) is taken as one month before the deadline. With no deadline, it defaults to one month before today. | `skills/outline-agent/SKILL.md` Directive 2; `skills/literature-review-agent/SKILL.md` § 0 | DOC |
| S-GOOG | `--research_cutoff YYYY-MM`, defaulting to the current year and month | `paper_writing_cli.py:63–93` | CODE |
| Profile | State `short-report` or `audit-report` in this file to record which steps are skipped | `profiles.md` | DOC |

### 1.5 Figures (F)

| Item | S-AR9 | S-GOOG | Status |
|---|---|---|---|
| Input dir | `inputs/figures/` (PNG or PDF). A file is reused if its file-name prefix matches a `figure_id` ("PlotOn" mode). | `raw_materials/figures/`. Without `--use_plotting`, the CLI only warns if no `.pdf/.png/.jpg` is present (`paper_writing_cli.py:115–139`). | CODE / DOC |
| Caption map | `figures/captions.json` = `{ "<figure_id>": "<plain-text caption, no 'Figure N:' prefix>" }` | `figures/info.json` = `[{"name": "<file incl. extension>", "caption": "<text>"}]`. A name without `.png/.jpg/.pdf` gets `.png` appended (`methods/agents/section_writing_agent.py:81–106`). | DOC (S-AR9 `io-contract.md`) / CODE (S-GOOG `paper_writer_with_plotting.py:159–174`) |
| Generated files | `figures/<figure_id>.png`, 300 DPI, size taken from the aspect ratio | `plotting_results.json`, plus each figure's `image_path` copied into `latex_writeup/` | DOC / CODE |
| Lint | `figure_lint.py`. ERRORs: a figure without a caption, a caption without a file, an empty caption, a raster too small. WARNs: under about 300 DPI, aspect ratio past 4:1, self-numbered captions, captions under 8 words, no overview figure. With `--paper`, it cross-checks `\includegraphics`. | `skills/plotting-agent/SKILL.md` § Verification gate | DOC (script not read in full) |

---

## 2. `outline.json` (Step 1, one LLM call)

The structure is confirmed by two independent sources: the S-AR9 JSON Schema and the JSON keys in S-GOOG's `methods/prompts/outline_agent.py`, which uses the same 25 keys.

S-AR9 `skills/outline-agent/references/outline_schema.json` (Draft 2020-12; sha256 prefix `83e494c05cd8fb1d`), condensed:

```text
{ plotting_plan:            [FigureSpec]            minItems 1
  intro_related_work_plan:  { introduction_strategy: { hook_hypothesis: str≥1,
                                                       problem_gap_hypothesis: str≥1,
                                                       search_directions: [str] 3..8 },
                              related_work_strategy: { overview: str≥1,
                                                       subsections: [RelWorkSubsection] 2..4 } }
  section_plan:             [SectionSpec]           minItems 1 }
additionalProperties: true at the top level (no additionalProperties:false anywhere, so extra fields validate)

FigureSpec        { figure_id: ^[a-z0-9_]+$ and not /figure(?!_)/, title: str≥1,
                    plot_type: "plot"|"diagram", data_source: "idea.md"|"experimental_log.md"|"both",
                    objective: str≥1,
                    aspect_ratio: "1:1"|"1:4"|"2:3"|"3:2"|"3:4"|"4:1"|"4:3"|"4:5"|"5:4"|"9:16"|"16:9"|"21:9" }
RelWorkSubsection { subsection_title, methodology_cluster, sota_investigation_mission,
                    limitation_hypothesis: str≥1, limitation_search_queries: [str≥1] ≥1,
                    bridge_to_our_method: str≥1 }
SectionSpec       { section_title: str≥1,
                    subsections: [ { subsection_title: str≥1, content_bullets: [str≥1] ≥1,
                                     citation_hints: [str≥1] (may be empty) } ] }   # no minItems on subsections
```

Checks that `skills/outline-agent/scripts/validate_outline.py` adds on top of the schema (CODE):

- ERROR if `figure_id` contains `figure` anywhere after an optional `fig_` prefix. This is **stricter than the schema regex**, which allows `figure_`.
- WARN if a `plot_type == "plot"` objective names none of the chart keywords in lines 70–74 (radar, bar, line, scatter, …).
- WARN if a section has exactly one subsection (the paper's "no orphan subsection" rule). It is a warning, not an error.
- Exit 0 means valid (warnings allowed). Exit 1 means schema or semantic errors. Exit 2 means `jsonschema` is not installed.

Citation-hint format (DOC, `references/allowed-values.md`): either `"Author (Exact Paper Title)"` or `"research paper or technical report introducing '<Name>'"`. Authors must not be guessed.

**CONFLICT.** `skills/shared/handoff_schemas.md` Schema 1 describes a different outline: `figure_type`, `caption_hint`, `required_by_section`, `keywords`, `target_citations`, `temporal_cutoff`, `title`, `content_hints` and `figure_ids`. Neither the validator nor S-GOOG uses these fields. Treat Schema 1 as stale and trust `outline_schema.json`.

Step 3.5 (S-AR9 only): `workspace/outline_reconciled.json` has the same schema and is validated by the same validator. `scripts/diff_outlines.py --original --reconciled --summary` writes `reconciliation_summary.md`. The step is skipped if the citation pool is empty, Step 3 failed, or the host cannot make the call (`skills/paper-orchestra/references/outline-reconciliation.md:47–112`). DOC; the diff script was not read.

---

## 3. Literature files (Step 3)

| File | Schema | Source | Status |
|---|---|---|---|
| `raw_candidates.json` | `{"candidates":[{"title","url","snippet","discovered_for":[str]}]}` or a bare list | `literature-review-agent/scripts/pre_dedup_candidates.py` docstring | CODE (docstring) |
| `deduped_candidates.json` | Same shape. Duplicates are found by exact arXiv id or a Levenshtein title ratio ≥ 92; `discovered_for` lists are merged. | same | CODE (docstring) |
| `cache/s2_cache.json` | A flat JSON map keyed by the normalised title (lowercase, alphanumeric only) → the stored S2 response. `--check` exits 0 on a hit and 1 on a miss; `--store` adds an entry. | `s2_cache.py:1–20` | CODE (docstring; fields not read) |
| `citation_pool.json` | `{"papers":[Paper], "min_cite_paper_count": floor(0.9·n), "n_total": n, "n_collisions_merged": k, "cutoff_date"?: "YYYY-MM-DD"}`. Paper = `{paperId, bibtex_key, title, authors:[{"name"}], year, venue, abstract, externalIds:{DOI?, ArXiv?}, verified_via, match_score, discovered_for:[str], cross_verification?}`. Dedup key order: `s2:paperId`, then `doi:`, then `arxiv:` (version stripped), then a normalised title. | `dedupe_by_id.py:26–89`; `validate_pool.py:31–33` (required: `title`, `year`; recommended: `paperId`, `abstract`, `venue`, `authors`; top level must have `papers` and `min_cite_paper_count`); `io-contract.md` § citation_pool.json | CODE |
| (conflicting form) | A top-level **array** of `{bibtex_key, semantic_scholar_id, doi, title, year, venue, abstract}` | `handoff_schemas.md` Schema 2 | **CONFLICT**; trust the scripts (object with a `papers` key) |
| `cross_verification_report.json` | `{"total_papers", "indices_checked":[...], "indices_unavailable":[...], "summary":{"high","medium","low","conflict"}, "flagged":[{"bibtex_key","title","confidence","notes"}]}`. With `--inplace`, each paper gains `cross_verification = {confidence, indices_found, doi_conflict, year_conflict, per_index, notes}`. Exit 0 = all corroborated, 1 = WARN, 2 = usage error. | `cross_verify.py:180–300` | CODE |
| `refs.bib` | Key = `<firstauthor lastname><year><first title word that is not a stopword and has more than 2 letters>`, with a suffix letter on collision. Entry type: `@inproceedings` (booktitle) if the venue matches a list of ML conference names, `@article` (journal) for any other venue, `@misc` if there is no venue. Fields: `title`, `author` (joined with ` and `), `year`, `booktitle`/`journal`, `doi`, `eprint` + `archivePrefix={arXiv}`. Only fields present in the pool are written; the key is written back to the pool. | `bibtex_format.py:23–140` | CODE |
| `drafts/intro_relwork.tex` | The full `template.tex` with Introduction and Related Work filled in and everything else unchanged. Gate: at least 90% of the pool's keys cited (`citation_coverage.py`, exit 1 below `--threshold`, default 0.90). | `literature-review-agent/SKILL.md` § 5–6; `citation_coverage.py:1–60` | CODE (gate) |
| S-GOOG `citation_map.json` | `{ "<citation_key>": {citation_key, title, authors, venue, year, abstract} }`. Only papers with an abstract are kept. | `methods/agents/literature_review_agent.py:571–583` | CODE |
| S-GOOG `references.bib` | Built in `_build_bibtex` (venue → `booktitle`, plus `year`, `volume`, `pages`) | same file, about lines 555–568 | CODE (partial read) |

Verification rules (DOC in S-AR9 `SKILL.md` § Phase 2; partly CODE in the helper scripts): S2 title search with `limit=5`; Levenshtein title ratio ≥ 70 (`levenshtein_match.py`); non-empty abstract; publication date strictly before the cutoff (`check_cutoff.py`, a month alone means day 1); then dedup.

S-GOOG's version is more lenient: `utils/scholar_utils.py` keeps a paper from the cutoff year whenever the cutoff month is after January, and **returns True (keep) on any parse exception**. CODE, `scholar_utils.py:40–60`.

---

## 4. Section writing (Step 4)

| File | Schema | Source | Status |
|---|---|---|---|
| `tex_profile.json` | `{"available":[pkg], "missing":[pkg], "use_cleveref", "use_nicefrac", "use_microtype", "use_t1_fontenc": bool, "tex_binary": str, "checked_at": iso}`. Written by `check_tex_packages.py`, which runs the local TeX tools through `subprocess`; no network. | `paper-orchestra/scripts/check_tex_packages.py:1–40, 98–116` | CODE |
| `metrics.json` | See § 1.2 (`extract_metrics.py`) | | CODE |
| `drafts/paper.tex` | Complete LaTeX. Must contain `\begin{document}`, `\end{document}`, `\begin{abstract}` and `\section`. Every `\cite` key must be in `refs.bib`; every `\ref` must have a `\label`; result tables must use booktabs; no `TODO`, `FIXME`, `PLACEHOLDER`, `XX` or `???`. | `handoff_schemas.md` Schema 3 | DOC. Only the cite check is CODE (`orphan_cite_gate.py`: exit 0 ok, 1 orphan, 2 usage). `latex_sanity.py` only warns about unescaped specials. |
| `claim_evidence_report.json` | `{"supported":[{claim,value,section,context,evidence_snippet}], "unsupported":[{claim,value,section,context}], "uncertain":[{...,reason}], "summary":{total,supported,unsupported,uncertain}}`. Exit 0 pass, 1 WARN, 2 error. `--out-md` writes the `claim_evidence_map.md` table. | `paper-orchestra/scripts/claim_evidence_gate.py:1–40` | CODE (docstring) |
| S-GOOG | `latex_writeup/raw_draft_paper.tex` | `methods/paper_writer.py:149` | CODE |

---

## 5. Content refinement (Step 5)

| File | Schema | Source | Status |
|---|---|---|---|
| `refinement/iter<N>/` | `paper.tex`, `paper.pdf`, `review.json`, `score.json`, `delta.json`, `da_guard.json`. `iter0` is the snapshot of the initial draft. | `content-refinement-agent/SKILL.md` | DOC; `snapshot.py` (CODE) only copies the `.tex` and the optional `.pdf` |
| `score.json` / `review.json` | `{"axis_scores":{scientific_depth, technical_execution, logical_flow, writing_clarity, evidence_presentation, academic_style: {"score":0..100, "justification":str}}, "overall_score":float, "decision_band":"Accept"\|"Minor Revision"\|"Major Revision"\|"Reject", "strengths":[str], "weaknesses":[str], "questions":[str]}`. Band thresholds: ≥ 80, 65–79, 50–64, < 50. | `references/reviewer-rubric.md:91–116`; `SKILL.md` § 2; `scripts/decision_band.py` | DOC / CODE |
| `delta.json` | `{decision, exit_code, overall_prev, overall_curr, overall_delta, decision_band_prev, decision_band_curr, band_improved, target_met, accept_threshold, subaxis_deltas, net_subaxis, is_small_delta, consecutive_small, plateau_threshold, plateau_streak, plateau_triggered}`. Exit codes: 0 ACCEPT, 1 REVERT (overall down), 2 REVERT (tie with negative sub-axis net), 4 HALT_PLATEAU, 5 HALT_TARGET_MET. | `scripts/score_delta.py:176–192` | CODE |
| `worklog.json` as written by the script | `{"iterations":[{"iter":int, "timestamp":iso, "decision":"ACCEPT_IMPROVED"\|"ACCEPT_TIED_NON_NEGATIVE"\|"REVERT_OVERALL_DECREASED"\|"REVERT_TIED_NEGATIVE_SUBAXIS", "review":obj\|null, "score":obj\|null, "actions":obj\|null}], "halted_because":str\|null, "best_iter":int\|null}`. `best_iter` is the accepted iteration with the highest `score.overall_score`. | `scripts/apply_worklog.py:48–78` | CODE |
| `worklog.json`, doc version 1 | Same top-level keys, but entries use `review`, `score{overall, axes}`, `actions_taken`, and lowercase `decision: "accept"`. `halted_because` is one of `iteration_cap_reached`, `overall_decreased`, `tie_with_negative_subaxis_delta`, `no_new_weaknesses`. | `paper-orchestra/references/io-contract.md` § worklog | **CONFLICT** |
| `worklog.json`, doc version 2 | A JSON **array** of `{iteration, scores_before{6 axes}, scores_after{6 axes}, changes_summary, decision:"accept"\|"revert"\|"halt", da_critical?, failure_mode?}` | `shared/handoff_schemas.md` Schema 4 | **CONFLICT**; trust `apply_worklog.py` |
| Agent's worklog block | `{addressed_weaknesses:[], integrated_answers:[], actions_taken:[]}`, passed to `apply_worklog.py --actions` | `content-refinement-agent/SKILL.md` § 3 | DOC |
| `da_concessions.json` | `{"rounds":[{"round":int, "findings":[{"id","severity":"critical"\|…, "attack":str, "rebuttal_score":1..5, "conceded":bool, "resolved":bool}]}]}`. `concession_guard.py` exit codes: 0 clear, 1 standing critical (forces REVERT), 2 rejected concession, 3 schema error. | `references/da-reviewer.md:57–102` | DOC + CODE |
| `critique_memory.json` | `{"focus_on":[...], "do_not_reflag":[...], …}`, built from `worklog.iterations[*]` | `scripts/update_critique_memory.py:127–255` | CODE (partial read) |
| S-GOOG `content_refinement_worklog.json` | `{ "v1": {scores_before, scores_after, deltas, total_gain, total_drop, outcome: "ACCEPTED_SCORE_INCREASE"\|"REJECTED_SCORE_DECREASE"\|…}, "v2": … }`, plus `format_refinement_worklog.json` and `peer_reviews/review_<version>.json`. The reviewer is `autoraters/agent_review.py::perform_review_agentreview`. | `methods/agents/content_refinement_agent.py:70–104, 209–210, 360–440, 568–572` | CODE |

---

## 6. Optional claim-evidence audit (S-AR9 only; core scripts are stdlib-only, with no network or LLM)

The skill docs state these schemas, and `scripts/validate_schema.py` (not read in full) is said to enforce them. Source: `skills/claim-evidence-audit/references/schemas.md` (sha256 prefix `afb45eeb8f8d344b`).

| File | Schema | Status |
|---|---|---|
| `claim_audit/claims.json` | `{"version":1, "source":path, "reviewed":bool, "claims":[{"id":"C\d{3,}", "section":str ("Abstract" for the abstract), "line":int≥1, "text":str, "types":⊆{numeric_result, comparison, show_claim, cited_fact}, "numbers":[{raw, value, percent, decimals, trivial}], "cite_keys":[str] (non-empty when the type is cited_fact), "refs":[label]}]}` | DOC (`validate_schema.py` claimed) |
| `claim_audit/claim_evidence_map.json` | `{"version":1, "claims":[{claim_id, text, section, line, types, "status":"supported"\|"partial"\|"unmapped", "evidence":[{"kind":"log_number"\|"log_table_row"\|"figure"\|"table"\|"citation", detail, locator, excerpt, audit_verdict?, audit_locator?, rejected?}], unmatched_numbers, missing_bib_keys, needs_citation_audit}], "summary":{total, supported, partial, unmapped, coverage_pct = supported/total, needs_citation_audit}}` | DOC |
| `claim_audit/citation_audit.json` | `{"audits":[{claim_id, cite_key, "verdict":"supported"\|"partially_supported"\|"not_supported"\|"cannot_verify", "locator":{"type":"section"\|"page"\|"quote","value":str} (required unless cannot_verify), "notes":str (required unless supported)}]}` | DOC |
| `claim_audit/numeric_report.json` | `{"summary":{checked, matched, unmatched}, "unmatched":[{number, section, line, …}], …}`. Exit 1 if any number is unmatched. Matching allows rounding to the paper's precision and reconciles percent with fraction. Plain integers ≤ `--min-int` (default 10) and `\jscore{}` arguments are ignored. | CODE (`numeric_consistency.py:1–25, 93–102`) |
| `claim_audit/audit_report.md` | Markdown written by `audit_report.py` | UNVERIFIED (script not read) |
| Gates | `coverage_gate.py --threshold 80`: exit 1 below the threshold. `redaction_scan.py` must report 0 findings when the paper was built from private logs. | DOC (`SKILL.md` exit-code table) |

---

## 7. `provenance.json` (S-AR9; no script writes it)

```text
{ created_at: iso,
  inputs: { "idea.md": {sha256, bytes}, "experimental_log.md": {sha256, bytes},
            "template.tex": {sha256, bytes}, "conference_guidelines.md": {sha256, bytes} },
  "outline.json": {sha256},  "refs.bib": {sha256, n_entries},
  figures: { "<file>": {sha256} },  final: { "paper.tex": {sha256}, "paper.pdf": {sha256} },
  skill_versions: { "paper-orchestra": "0.1.0" } }
```

DOC only (`io-contract.md` § provenance.json). `paper-orchestra/SKILL.md:252–255` points to "`scripts/snapshot.py` in the orchestrator scripts dir", but no such file exists there. The only `snapshot.py` is in `content-refinement-agent/scripts/` and it copies files without hashing them. So the host computes hashes inline.

## 8. `research_brief.md` (S-AR9; free-form Markdown)

Sections are appended in this order: §1 Core Claim and Narrative (Step 1), §2 Literature Landscape (Step 3), §3 Figure Insights (Step 2), §4 Drafting Decisions (Step 4). Step 5 reads §1–§4. Source: `skills/shared/research_brief_template.md` (it credits "AutoSci (arXiv:2605.31468)"; that citation is **UNVERIFIED**, not checked). DOC.

## 9. Aggregator files (S-AR9 `agent-research-aggregator`): we will not use them

`workspace/ara/{discovered_logs.json, raw_experiments.json, synthesis.json, aggregation_report.md}`. These were **not inspected field by field**, because the skill is unsuitable for us (see README § 3). Its defaults are `--search-roots` = the current directory and `~`, and `--depth 4`, and it reads `.claude/`, `.cursor/`, `.antigravity/` and `.openclaw/` caches (`SKILL.md` inputs table).

---

## 10. Validation and helper scripts

| Script (S-AR9 path) | Checks | Exit codes | Network | Status |
|---|---|---|---|---|
| `paper-orchestra/scripts/init_workspace.py` | Builds the dirs `inputs`, `inputs/figures`, `figures`, `drafts`, `refinement`, `final` and `cache`; writes `inputs/README.md` and a fallback `template.tex` | 0 / 1 (non-empty dir without `--force`) | no | CODE |
| `paper-orchestra/scripts/validate_inputs.py` | The four inputs (§ 1) | 0 ok or warnings only; 1 on MISSING, EMPTY or ERROR | no | CODE |
| `paper-orchestra/scripts/check_idea_density.py` | Density of idea and log | 0 / 1 / 2 | no | CODE |
| `paper-orchestra/scripts/validate_consistency.py` | Metric names in idea vs log | 0 / 1 (WARN, not blocking) | no | CODE (partial read) |
| `outline-agent/scripts/validate_outline.py` | § 2 | 0 / 1 / 2 | no (needs `jsonschema`) | CODE |
| `paper-orchestra/scripts/diff_outlines.py` | Outline vs reconciled outline | UNVERIFIED | no | not read |
| `literature-review-agent/scripts/{pre_dedup_candidates, dedupe_by_id, validate_pool, bibtex_format, sync_keys, citation_coverage, levenshtein_match, check_cutoff, s2_cache}.py` | § 3 | see § 3 | no | CODE (partial reads) |
| `literature-review-agent/scripts/{s2_search, crossref_client, openalex_client, exa_search, tavily_search, serply_search, keenable_search}.py`, `cross_verify.py` | Search and verification | see § 3 | **yes**, stdlib `urllib`: `api.semanticscholar.org`, `api.crossref.org`, `api.openalex.org`, `api.exa.ai`, `api.tavily.com`, `api.serply.io`, `api.keenable.ai` | CODE |
| `section-writing-agent/scripts/{orphan_cite_gate, latex_sanity, table_lint, extract_metrics}.py` | § 4 | orphan: 0 / 1 / 2; sanity: warnings | no | CODE (partial reads) |
| `paper-orchestra/scripts/{anti_leakage_check, claim_evidence_gate, check_tex_packages}.py` | anti-leakage: emails, "corresponding author", a list of affiliation tokens and author-name patterns in the title block. The token list includes `MIT` and `CMU`. It **would flag our real author block.** | anti-leakage: 0 / 1 | no; the TeX probe uses `subprocess` | CODE |
| `plotting-agent/scripts/{render_matplotlib, render_diagram, figure_lint}.py` | Rendering and figure lint | — | no | DOC / CODE (not run) |
| `plotting-agent/scripts/paperbanana_render.py` | Imports PaperBanana's own modules from `PAPERBANANA_PATH` (`utils.config`, `agents.vanilla_agent`, …), which calls Gemini or OpenRouter | — | **yes**, through third-party code | CODE (imports read, lines 56–135) |
| `content-refinement-agent/scripts/{snapshot, apply_worklog, score_delta, decision_band, concession_guard, score_trajectory, reverse_outline, update_critique_memory}.py` | § 5 | see § 5 | no | CODE (partial reads) |
| `claim-evidence-audit/scripts/*` | § 6 | see § 6 | no ("stdlib-only, deterministic, no network") | CODE / DOC |

The repo's `requirements.txt` says "No network clients", yet 7 helper scripts make HTTP calls with `urllib`. The comment is accurate only in the narrow sense that no HTTP-client *package* is required.

---

## 11. Inconsistencies inside the sources

1. The outline schema in `handoff_schemas.md` Schema 1 does not match `outline_schema.json`, the validator or S-GOOG (§ 2).
2. `citation_pool.json`: Schema 2 says a top-level array; the scripts use an object with a `papers` key (§ 3).
3. `worklog.json` has three incompatible shapes: `apply_worklog.py`, `io-contract.md` and Schema 4 (§ 5). S-GOOG uses a fourth shape (dict keyed `v1…`).
4. `provenance.json` points to a helper script that does not exist (§ 7).
5. The `figure_id` rule: the schema regex allows `figure_`; `validate_outline.py` rejects it (§ 2).
6. The guidelines checks differ between `validate_inputs.py` and Schema 5 (§ 1.4).
7. S-GOOG's default idea file name is `idea_sparse.md` in the CLI but `idea_dense.md` in the function (§ 0).
8. S-AR9 `CITATION.cff` gives `repository-code: https://github.com/ar9av/paper-orchestra` and version 0.3.0. The real repository is `Ar9av/PaperOrchestra`, and `provenance.json`'s example uses `skill_versions "0.1.0"`.
9. `content-refinement-agent/SKILL.md` § "Critical safety constraints" forbids explicitly stating limitations, because that games the reviewer score. `profiles.md` (`audit-report`) requires limitations. For a course report, limitations are required (PRD §14 lists them), so the profiles.md rule is the one that fits us.

---

## 12. PROPOSED CapAuth extensions (not PaperOrchestra; for team review)

Every extension below keeps `outline.json` valid under `outline_schema.json`, because extra fields are allowed (§ 2). Nothing here has been implemented.

### 12.1 Evidence-backed `SectionSpec` (replaces the prose-writing input for Step 4)

```json
{
  "section_title": "<heading chosen by the team>",
  "rubric_item": "<PRD §14 row, e.g. 'Simulation/implemented results (5)'>",
  "owner": "<team member, set by the team>",
  "page_budget": 0,
  "subsections": [
    {
      "subsection_title": "<heading>",
      "content_bullets": ["<requirement in imperative form, e.g. 'Report R_unauth per condition, test split, with Wilson CI'>"],
      "citation_hints": ["<key from citation_pool.json only>"],
      "evidence": [
        {"kind": "table|figure|code|spec|prd|paper|rfc",
         "pointer": "<results/<run>/tables/e1.csv | capauth/broker/decide.py:decide | docs/SPEC.md §7 | 01_literature/... >",
         "sha256": "<optional, for files>",
         "status": "verified|unverified"}
      ],
      "figures": ["F1"],
      "tables": ["E1"],
      "equations": ["Eq. 3′ (SPEC §7)"],
      "must_not_claim": ["novelty beyond PRD §2.1"],
      "prof_feedback_items": [5, 6],
      "status": "open|drafted-by-team|reviewed"
    }
  ]
}
```

Rules:

- `content_bullets` state requirements, never sentences intended for the report.
- Every bullet that carries a number needs at least one `evidence` entry whose `kind` is `table` and whose pointer is a `results/` CSV.
- `citation_hints` use pool keys only, not free text.

### 12.2 `experimental_log.md` as a deterministic export

- Use PaperOrchestra's three headings (§ 1.2).
- Put one `<!-- src: results/<run>/tables/<e?>.csv sha256:<hex> -->` tag per `## ` subsection (`log_provenance.py` convention).
- Use only aggregate tables (`e1.csv` … `e7.csv`, `mcnemar.csv`). Never use test-split prompt or response text.
- Computed numbers go under `## Derived …` with the arithmetic shown.

### 12.3 `citation_pool.json` paper record: extra fields

`local_pdf` (path under `research_phase2/01_literature/papers/`), `pdf_sha256`, `source_url`, `verified_via` set to `"publisher|arxiv|rfc-editor|datatracker|manual"` instead of the S2 default, `venue_checked_by` (team member), and `phase1_ref` (`r1`…`r8` where applicable). `min_cite_paper_count` stays computable but is advisory only, because the 90% rule is a PaperOrchestra benchmark convention.

### 12.4 `figures.json` (instead of generated PNGs)

`[{"figure_id":"F1", "file":"results/<run>/figures/F1_vNN.pdf", "sha256":"…", "spec_row":"SPEC §14 F1", "width":"figure*|figure", "caption_owner":"<team>"}]`. Captions are report text, so the team writes them.

### 12.5 `refinement/worklog.json` as a human review log

Use the `apply_worklog.py` shape, with `decision` ∈ {`ACCEPT_REVIEWED`, `CHANGES_REQUESTED`} and an added `reviewer` (team member). An `actions` entry lists only checks run and issues found; it never contains rewritten text.
