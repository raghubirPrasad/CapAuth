> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

## Correction by the orchestrator (read this first)

The synthesis agent's input was cut off in §23, so the counts below it cover 336 of the requirements. The full count over all eight slice audits plus the critic's 102 additions (6 downgrades applied) is **827 requirements: 447 Done, 235 Partial, 100 Not started, 44 Blocked, 1 Not permitted**. That is 54.1 % Done and 82.6 % Done-or-Partial of the permitted rows. Some critic additions overlap slice rows, so treat these as approximate shares. Per slice (Done/Partial/Not started/Blocked/Not permitted): A-B 41/15/1/4/1; C-D 22/11/1/4/0; E 62/17/5/1/0; F 80/11/9/3/0; G-H 34/33/8/10/0; I-K 34/35/23/5/0; L-N 76/31/26/2/0; O-S 69/37/8/6/0; critic 29/45/19/9/0. Raw rows: `<scratchpad>/status/all_items.json`.

The line about AC power at 15:12 is out of date. Later the Mac read "Battery Power, discharging" with powermode 1 (Low Power Mode), so make all is still not run.

# Status check, 4 Dec 2026 (15:12 +04)

## 1. Bottom line

Of the 336 requirements counted here, 197 are Done, 88 Partial, 32 Not started, 16 Blocked and 3 Not permitted. Done is 59.2 % of the 333 permitted rows. Most of the done work is code, security and crypto review, tests, and numbers from the canonical run 1310: Part E (§14-§22) is 78 % done. The gaps are in five places. (1) The release run: `make all` at d70c65d has not been re-run since the power blocker cleared (15:12: AC power, powermode 2, newest run still `20261204-1211-d70c65d` with replay tables only). So there are no release-commit E3-E5 timings, no v1.0 figures, no v1.0 tag and no release packages. (2) Team decisions: all twenty DECISIONS.md D01-D20 answer lines are blank. (3) Human-only sources: the current course brief, the written professor feedback, the submitted Phase I PDF, the AdM papers and Het's handover files. (4) Post-v1.0 work: hardening, C3+, step-up and the AgentDojo replay. (5) The report prose, which only the team may write. The team can start writing now from the run 1310 numbers and figures, which have the same source hash (fc7aca2a) as the release code. Once the v1.0 run exists, re-point every number to it.

| Part | Rows | Done | Partial | Not started | Blocked | Not permitted | Done share |
|---|---|---|---|---|---|---|---|
| Part A-B (§1-§8) | 120 | 73 | 33 | 8 | 5 | 1 | 61 % |
| Part C-D (§9-§13) | 38 | 23 | 10 | 1 | 2 | 2 | 64 % |
| Part E (§14-§22) | 103 | 80 | 11 | 9 | 3 | 0 | 78 % |
| Part F (§23; input cut off after the fourth row) | 4 | 1 | 3 | 0 | 0 | 0 | 25 % |
| Critic additions §29-§30 (benchmark) | 6 | 1 | 2 | 3 | 0 | 0 | 17 % |
| Critic additions §31-§40 (experiments E1-E7, ablations) | 12 | 4 | 7 | 1 | 0 | 0 | 33 % |
| Critic additions §41-§46 (environment, tests, release record, statistics) | 11 | 5 | 4 | 1 | 1 | 0 | 45 % |
| Critic additions §47-§55 (mathematics, figures, paper format) | 11 | 2 | 5 | 1 | 3 | 0 | 18 % |
| Critic additions §56-§59 (integrity, PaperOrchestra inputs, reviews) | 5 | 0 | 4 | 0 | 1 | 0 | 0 % |
| Critic additions §60-§66 (workspace, records, publication) | 10 | 3 | 4 | 3 | 0 | 0 | 30 % |
| Critic additions §67-§72 (release packages) | 6 | 0 | 1 | 5 | 0 | 0 | 0 % |
| Critic additions §73 (final checklist; input cut off) | 10 | 5 | 4 | 0 | 1 | 0 | 50 % |
| **Total** | 336 | 197 | 88 | 32 | 16 | 3 | 59 % |
| Share of all counted rows | 100 % | 58.6 % | 26.2 % | 9.5 % | 4.8 % | 0.9 % | |

How to read the table:

- The Part letters for §1-§23 are the slice labels the audit used (A-B, C-D, E, F). The input gave no Part letters for the critic's additions (§29-§73), so those rows are grouped here by section range. Treat the grouping as this file's, not the original prompt's.
- The audit input was cut off part-way through slice F (§23). Every requirement after the §23 "For every paper extract" row, including any Part G-S rows the audit had, did not reach this check and is not counted. The critic's list was also cut off: its last row ("Additional mechanisms are documented and separately evaluated", §73 Implementation) arrived without a status and is not counted. No critic downgrades reached this check, so none were applied.
- "Done share" = Done / (all counted rows minus Not permitted).

### Changes this check made to the input statuses

| Row | Input status | Status here | Why |
|---|---|---|---|
| Agent 08 / §8 Round 4: missing experiments at the release commit | Blocked | Not started | The blocker (power) is cleared. At 15:12 `pmset -g batt` reports "Now drawing from 'AC Power'" and `pmset -g` reports `powermode 2`. But no run newer than `results/20261204-1211-d70c65d` exists, no make or capauth process is running, and that run's `tables/` still holds only case_outcomes.csv, cases.csv and e6.csv. So `make all` has not been run since power was restored. |
| §6 Human-authored manuscript assembly | Not started | Not permitted | The remaining work is writing report text, which the rules forbid for agents (see §5 below). |
| §9 item 1: no AI-generated report content | Blocked | Not permitted | Same reason. The rule itself is being kept (no report prose exists). |
| §9 item 8: fix garbled sentences, voice and Table II | Blocked | Not permitted | Same reason: this is rewriting report prose. |

## 2. Report readiness (Phase II report)

| Item | Exists? | Where, and the caveat |
|---|---|---|
| Code | Yes | `capauth/` at d70c65d, src fc7aca2a, unchanged since e6b0d11. Full suite 1110 passed, 2 skipped at 83c58b1 (same src). Known open weaknesses F1, F3, F4, F5, F6, F11 listed in README, deferred to after v1.0. |
| Results (canonical) | Yes, at run 1310 | `results/20261129-1310-e6b0d11` (src fc7aca2a, problems []): E1-E7 tables, bench/, figures. Local only (results/ is gitignored), no backup (D17). |
| Results (release commit d70c65d) | Partial | `results/20261204-1211-d70c65d`: replay only (cases, case_outcomes, e6). No bench, stats or figures. `make all` not yet re-run on AC power. |
| Numbers | Yes, from run 1310 | `05_experiments/number_sheet.csv` (348 rows), re-derived independently (round3_check). Must be re-pointed to the v1.0 run (R5-05). |
| Figures | Yes, from run 1310 | F1-F6 _v01 in `09_paper/figures/results/` with provenance.json. 5 AI-drawn design diagrams; whether they may enter the report is open (D20). No E6/E7 figures. |
| Notes | Yes | `research_phase2/`: literature (70 citations, 42 notes, matrix), mathematics (83 equations), crypto and security review, limitations, feedback matrix, Q&A pointers. Several status files are stale (still say HEAD 83c58b1 / gates on 2ff5bd7). |
| Overleaf skeleton | Yes, not compiled | `09_paper/overleaf/`: main.tex (IEEEtran, headings and 38 PLACEHOLDER markers), refs.bib, 11 figure PDFs. No local TeX; not uploaded (D12). |
| Any report prose | No | `09_paper/sections/` is empty. Team-only (see §5). |
| Team decisions in DECISIONS.md | No | All twenty D01-D20 "Team answer: ____" lines are blank, including the decisions taken on 4 Dec (freeze, C3+ and step-up after v1.0, AgentDojo replay, no taint or DPoP variant). |
| Course brief check | No | Current-offering brief, rubric, page limit and dates are not on this machine (B1, D01). Requirements come from the previous offering. |
| v1.0 tag and release packages | No | `git tag -l` shows only prerun-freeze; `12_release/packages` is empty. |
| Slides and demo rehearsal | No | Team-owned (T-02, T-03). Q&A sheet and demo runbook exist. |

## 3. Full requirement table

### Part A-B (§1-§8)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §1 / Agent 01 | Understand the complete historical research and implementation, including Phase I decisions and how the research progressed | Done | 00_context/phase1_reconstruction.md §1 provenance, §2 research question/threat model/decisions, §3 Phase I equations and Phase II extensions, §5 hypotheses. a01 worklog lists oldchat.md, the Claude export, phase 1 report.pdf (10 pp) and the Phase I tex as read in full. | - | None | - |
| Agent 01 | Compare Phase I and Phase II | Done | phase1_reconstruction.md §6 "Phase I ideas: implemented, changed or dropped in Phase II". | - | None | - |
| Agent 01 | Identify outdated assumptions | Done | phase1_reconstruction.md §7; PROJECT_STATUS.md §3 "Historical or unverified". | - | None | - |
| Agent 01 / §3 | Build the source inventory | Done | 00_context/source_inventory.csv: 111 rows (path, kind, phase, sha256, size, accessibility), incl. course files, phase 1 data/, docs/, gates/, 16 run manifests (as of 4 Dec morning), git history, unavailable sources marked accessible=no. | - | Optionally add the four 4 Dec run manifests (20261204-*) | minutes, machine |
| §1 | Address every relevant point raised by the professor | Partial | PROFESSOR_FEEDBACK_MATRIX.md §1, 12 items: 0 fully addressed, 1 implemented and tested (item 5), 2 in progress (3-4), 1 partially verified (6), 1 requires approval (7), 4 not addressed (1, 8 team writing; 9, 12 novelty directions). | Human: team writes items 1, 3, 4, 8 and answers D02, D09, D18 | Record the team's answers in DECISIONS.md, then team writing (T-01) | days, human |
| §1 / Agent 04 | Improve the existing implementation; fix weaknesses keeping the architecture compatible | Partial | Last code fixes e6b0d11 (28 Nov, audit findings 1-9). `git log e6b0d11..d70c65d -- capauth` is empty. 4 Dec weaknesses (a05 F1, F3, F4, F5, F6, F11; audit items 10-19) listed as open in README "Known open items at v1.0"; deferred to post-v1.0 branches. | Human decision: freeze capauth/ for v1.0; F4, F5, F11, audit #10/#14 change CODE_SHA and need a re-record (D03) | After the tag, fix F1, F6, F3 test-first on branches; write hardening plan R8-03 | 1-2 days, machine plus review |
| §1 / §2 | Establish a technically defensible research contribution (title provisional) | Partial | RESEARCH_GAP.md, novelty_analysis.md, closest_work_agents.md. a03 F3: ch-* openings add no security over Ed25519. D18, D19 blank. main.tex title "TEAM" placeholder. RESEARCH_GAP §6 G1 targeted search (R5-01) pending. | Human decisions D19 and D18 | Team answers D18, D19; run R5-01 | hours human plus 2 h machine |
| §1 / Agent 08 / §8 Round 4 | Complete the missing experiments: native evaluation and crypto benchmarks (E3-E5) at the release commit | Not started | results/20261204-1211-d70c65d: kind replay, git_dirty false, src fc7aca2a, problems []; tables/ only case_outcomes.csv, cases.csv, e6.csv; no bench/, no figures. make all refused timing on battery. This check, 15:12: AC power, powermode 2, no newer run, no make/capauth process. (Input status: Blocked.) | None now (power cleared) | Run make all at d70c65d; check problems [] and git_dirty false; diff replay tables against run 1310 | ~30-45 min machine |
| §1 / Agent 07 | Integrate a standardized benchmark: implement the selected adapter | Not started | 06_standard_benchmarks/README.md §0: "Nothing was installed or run". Design only (AgentDojo recommended). agentdojo not installed. .worktrees/ only .DS_Store. LLM-free ground-truth replay chosen for after v1.0. D09, D10 blank. | Install (new dependency, D10); v1.0 first; time | After the tag: worktree and own venv, pin agentdojo, write and hash policies before the replay (R7-04) | 0.5-1 day, machine plus human-written policies |
| Agent 07 | Inspect AgentDojo and InjecAgent | Done | 06_standard_benchmarks/README.md §1 (AgentDojo 089ed468, InjecAgent f19c9f2); benchmark_versions.md. | - | None | - |
| Agent 07 | Determine the integration strategy | Partial | Analysis complete (README §0; InjecAgent rejected, 0/1054 attacker tools equal the user tool; task_selection_plan.md). Team's 4 Dec choice (D09-E) not recorded: D09 blank. | Human: write the chosen option into D09 | Team records D09 = E and D10 | minutes, human |
| Agent 07 | Establish reproducible benchmark conditions | Not started | Plan only (task_selection_plan.md). No benchmark manifest or hashed policies. | Depends on the adapter (install, after v1.0) | Hash subset and policies before any run; separate manifest | hours, machine |
| Agent 07 | Validate independence and correctness of benchmark outcome labels | Not started | No benchmark run, so no labels. | Depends on the adapter | Compare AgentDojo ground truth with CapAuth decisions on a hand-checked sample | hours, human plus machine |
| §1 | Prepare technical material for the Phase III presentation and demo | Partial | 10_presentation/qa_evidence.md (493 lines, pointers), demo_runbook.md (161 lines; demo scripts run with --json, not the web server), figure_list.md, demo/ and Makefile demo target. No slides. Figures from run 1310. | Human-only: slides and rehearsal (T-02, T-03); date unknown (D01) | Team builds slides after the v1.0 run; demo dry run on AC | 1 day, human |
| §1 | Do not restart or rebuild the existing implementation | Done | No capauth/ commit since e6b0d11; src_sha256 fc7aca2a unchanged in gates/G1.ok and the 1211 manifest. | - | None | - |
| §1 | Do not stop after a plan: execute feasible work, verify, document blockers | Partial | Rounds 1-3 executed (23 worklogs; round3_check.md). Blockers in PROJECT_STATUS §5 (B1-B8). R5-01 to R5-04 feasible and pending. Release unfinished. task_registry.csv shows R3-02 to R3-05 pending though their outputs exist. | - | Run R5-01 to R5-04; update task_registry.csv; finish the release | ~6 h machine |
| §2 | Inspect the actual Git state; do not assume 83c58b1 is latest | Done | main = origin/main = d70c65d; research-phase2-notes = origin = 49031f3; only tag prerun-freeze; working tree clean. round3_check.md I1 recorded the move. | - | Update PROJECT_STATUS.md §0, §1, §4.4 (still HEAD 83c58b1, gates on 2ff5bd7) | 30 min, machine |
| §2 | Treat the refined title as provisional | Done | main.tex "TEAM" placeholder; D19 open; docs/ unchanged since e6b0d11; changes only proposed in 07_proposals/spec_prd_patch.md. | - | None (title depends on D19) | - |
| §3.1 | Locate and inspect the complete local repository | Done | source_inventory.csv; a03, a05, a06, a07 module lists; test log l.51: 1110 passed, 2 skipped. | - | None | - |
| §3.2 | Locate the Phase I and Phase II folders (resolve paths from a teammate's machine) | Done | course_requirements.md l.5 resolves ../Cryptography/; inventory lists Project Materials, phase 1 data/ and the repo. | - | None | - |
| §3.3 | Inspect the originally submitted Phase I PDF | Partial | "phase 1 report.pdf" read (10 pp). Whether it is the submitted file is UNVERIFIED (contradictions C14; created 22 Nov). "Cryptographic Authorization Project (1) (1).pdf" not found. | Human-only: get submitted PDF and source (B6) | A team member downloads them | minutes, human |
| §3.4 / Agent 02 | Collect all original and updated research papers | Partial | citation_verification.csv 70 records; papers/ 38 files (omitted from the published branch). Unreadable: AdM 2004 and Ateniese et al. 2017 (B4), Dennis and Van Horn 1966, Hardy 1988. | Human-only: library or browser access (B4) | Fetch the ePrint texts; record section and theorem | 1-2 h, human |
| Agent 02 | Read the complete relevant papers | Partial | full_text_read: yes 32, partial 10, no 28. agent_defenses_abstract_only.md. PaperOrchestra HTML read to 100k of ~172k chars. | Partly access (B4), partly time | Read in full AgentCap v2, AAT -02, AdM 2004 | hours |
| Agent 02 | Verify publication information and citations | Done | citation_verification.csv 70 rows with verified fields and source checked; bib verified against Crossref and datatracker; l.314 "@" fixed. | - | None | - |
| Agent 02 | Analyse the crypto-authorization and agent-security literature | Done | 42 paper notes; matrix_agents.csv, matrix_crypto.csv, matrix_standards.csv. | - | None | - |
| Agent 02 | Identify research gaps | Partial | RESEARCH_GAP.md §3-§5; §6 still lists the G1 targeted search (R5-01 pending). | - | Run R5-01, log queries, dates, hits | 2 h, machine |
| Agent 02 | Build the literature comparison matrix | Done | literature_matrix.csv 49 rows (48 sources plus CapAuth, 20 columns). | - | None | - |
| §3.5 / Agent 01 | Collect the assignment instructions and rubrics | Partial | course_requirements.md from previous-offering files (handout 02 Feb 2026, Instruction 1.pdf, Mid-sem Report Instructions.pdf). Current brief rows accessible=no. D01 blank. | Human-only: current brief, rubric, page limit, dates (B1) | Get the brief; fill D01 | minutes, human |
| §3.6 | Professor's complete feedback | Partial | Inventory row accessible=partial: only the summary in the task text; matrix built from that summary. | Human-only: supply the written feedback | Export feedback from the LMS; re-check the matrix | minutes, human |
| §3.7 / Agent 01 | Read previous Claude and Codex conversations | Partial | Claude export read in full; private claude.ai chat not fetched. grep "codex" in research_phase2: 0 hits. | Human: say whether Codex exports exist | Ask; add an inventory row either way | minutes, human |
| §3.8 | Read oldchat.md and exports; shared ChatGPT conversation or record unavailable | Done | oldchat.md (2503 lines) read in full. ChatGPT link: HTTP 503 twice on 4 Dec; accessible=no. | - | None | - |
| §3.9 | Inspect 13_MASTER_HANDOVER.md | Blocked | Not found on this machine (Spotlight, 4 Dec). | Human-only: provide the file (probably Het's machine) | Ask Het | minutes, human |
| §3.10 | Inspect CapAuth_Complete_Technical_Handover.zip | Blocked | Not found on this machine. | Human-only: provide the archive | Ask Het | minutes, human |
| §3.11 | Collect existing experiment recordings and results | Done | run_index.csv 16 runs; historical_vs_current.md re-confirms 11 claims. Four 4 Dec runs not indexed. | - | Add the 4 Dec runs to run_index.csv | minutes, machine |
| §3.12 | Collect LaTeX, DOCX, diagrams and artifacts | Done | Inventory rows with sha256 for the Phase I tex, Overleaf zip, two docx drafts, templates, render folders, build scripts. | - | None | - |
| §3.13 | Collect technical documentation and contribution records | Done | Inventory rows for PRD, SPEC, docs/DECISIONS.md (52), PAYLOAD_PILOT, CONTRIBUTIONS, README, CLAUDE.md. | - | None | - |
| §3 | Do not confuse historical proposals with implemented features | Done | phase1_reconstruction.md §6; PROJECT_STATUS §3 vs §2. | - | None | - |
| §3 | Do not read unrelated private conversations or files | Done | a01 "Not opened" list (test split, secrets/, per-case tables); private chat not fetched; published branch 49031f3 has no share link, teammate home path or email (grep 0). | - | None | - |
| §4 | Use the source hierarchy; no README, gate marker or AI summary as sole evidence | Done | contradictions.md resolved by hierarchy; gate_provenance.md; full suite re-run; round2_review 29 spot checks (27 confirmed). | - | None | - |
| §4 | Record all contradictions and their resolution | Partial | contradictions.md C01-C29; C02, C03, C11, C14 UNRESOLVED. Not updated after d70c65d: CONTRIBUTIONS.md 4 Dec row claims a make all run of record and v1.0 tag (no tag exists); research_phase2/README.md still says gates certify 2ff5bd7 and "Untracked". | - | Add C30 onward and resolve | 30 min, machine |
| §5 | Check whether PaperOrchestra or equivalent is installed | Done | PROJECT_STATUS §1: not installed; installed_plugins.json has no entry. | - | None | - |
| §5 | Read orchestrator SKILL.md, sub-skills, references, I/O, layout, validators | Done | a12 worklog: Ar9av/PaperOrchestra bd37acd and google-research/paper-orchestra 290527d; 08_paper_orchestra/README.md and schemas.md. | - | None | - |
| §5 | If not installed: pinned, reviewed local install where permitted; no data to external APIs | Blocked | Pinned review done; nothing installed. Official CLI sends inputs to Gemini or OpenAI; skill-pack aggregator would read secrets/ and test split. orchestration_plan.md does not plan an install. D13 blank. | Human decision D13 | Team answers D13; native reproduction needs nothing more | minutes, human |
| §5 | If install not feasible, reproduce natively with subagents | Done | 23 worklogs (a01-a12, r01-r05, p01-p07); p06 build.py byte-identical x3; round2_review, round3_check. | - | None | - |
| §5 | Verify real capabilities; do not claim independent agents if sequential | Partial | Subagents ran partly in parallel (16, 7, 4). README makes no concurrency claim. No file records execution mode per round. | - | Add an execution record to 11_agent_worklogs | 15 min, machine |
| §6 | Run the extended pipeline (aggregation to packaging) | Partial | Done: aggregation, history, audit, crypto, tests, statistics, literature, outline, figures, independent review. Not done: code improvement (freeze), evaluation at the release commit, human manuscript, packaging. | Power or time (release); human (manuscript) | Finish the release run; team writes; package after the tag | days |
| §6 | Keep PaperOrchestra input structure | Done | workspace/inputs/: idea.md, experimental_log.md, template.tex, conference_guidelines.md, figures/ (11). Pass S-AR9 validate_inputs. experimental_log from run 1310. | - | Re-point experimental_log.md after v1.0 (R5-05) | 30 min, machine |
| §6 | Generate outline.json | Done | workspace/outline.json: plotting_plan 11, intro_related_work_plan, section_plan 13; 0 errors, 8 warnings. | - | None | - |
| §6 | Generate outline_reconciled.json | Not started | Not found; README §2 marks stage 3.5 optional. | - | Write a reconciled outline diff | 1 h, machine |
| §6 | Generate research_brief.md | Not started | Not present; template read but not filled. | - | Fill from idea.md, RESEARCH_GAP.md, PRD §2.1 (pointers only) | 1 h, machine |
| §6 | Generate citation_pool.json | Done | 70 records; validate_pool 0 errors. | - | None | - |
| §6 | Generate cross_verification_report.json | Partial | No JSON; equivalent data in citation_verification.csv. | - | Export to the S-AR9 shape | 30 min, machine |
| §6 | Generate reconciliation_summary.md | Not started | Not present. | - | Write with outline_reconciled.json | 30 min, machine |
| §6 | Generate claim_evidence_report.json | Blocked | Not present; no team draft (T-01, R8-01 pending). Evidence side exists (number_sheet.csv, outline pointers). | Human-only: team draft | Run the claim audit on the draft (R8-01) | 1 h machine after the draft |
| §6 | Generate refs.bib | Done | workspace/refs.bib and overleaf/refs.bib copy references.bib; l.314 fixed. Compilation UNVERIFIED (no TeX). | - | Compile on Overleaf once | minutes, human |
| §6 | Generate provenance.json | Done | workspace/ and figures/provenance.json (27 entries, 0 mismatches); built at 83c58b1. | - | Refresh after the v1.0 run | 15 min, machine |
| §6 | Generate refinement/worklog.json | Blocked | Not present; it logs the human review of a draft that does not exist. | Human-only: team draft and review | Start when the team review begins | minutes |
| §6 | Use the actual filenames and schemas of the skill version | Done | schemas.md maps S-AR9 at bd37acd; archived outline_schema.json used. | - | None | - |
| §6 | Section writing as notes, evidence maps and templates, not prose | Done | main.tex headings and comments only (38 PLACEHOLDER findings); round3_check check 6 found no prose. | - | None | - |
| §6 | Human-authored manuscript assembly | Not permitted | T-01 owner blank, pending; no report prose exists. (Input status: Not started.) | Human-only (CLAUDE.md "Do not write report text"; course rule "No AI Generated content") | Team assigns section owners and writes on Overleaf | days, human |
| Agent 03 / §1 | Verify crypto mechanisms: Ed25519, Macaroon, chameleon hash | Done | crypto_findings.md F1-F20 (no must-fix); AdM hash matches SPEC §6.4; vectors reproduced independently; F5 macaroon non-guarantees. | - | None | - |
| Agent 03 | Review grant issuance and capability chains | Done | cryptographic_design.md; F3, F12, F19. | - | None | - |
| Agent 03 | Identify crypto assumptions and design weaknesses | Done | F4 (nonce reuse exposes x), F10, F15 (112/128-bit UNVERIFIED), F20. | - | Verify F15 security levels (optional) | 1 h |
| Agent 03 | Review key custody, domain separation, PoP | Done | F10, F17, F8. | - | None | - |
| Agent 04 | Inspect the complete codebase | Done | No a04 worklog, but code read by a03, a05, a06, a07; equation_code_mapping.csv 83 rows. | - | None | - |
| Agent 04 | Add the necessary features and tests | Partial | 22 tests in 07_proposals/tests pass in a scratch copy, 4/4 mutants caught; not applied (R4-02 pending). C3+ and step-up chosen for after v1.0, not started. | Human approval (R4-02); v1.0 first | After the tag, apply tests; build C3+ and step-up on branches | 1-2 days |
| Agent 04 | Document architectural decisions | Partial | docs/DECISIONS.md (52). research_phase2/DECISIONS.md D01-D20 all blank though 4 Dec decisions were taken. | Human: confirm the wording | Write 4 Dec decisions into D02, D03, D06, D09, D18, D19 | 15 min, human |
| Agent 05 | Review changes independently | Done | round1_findings.md (a05 at 83c58b1); r04 and p07 reviews; /ponytail-review of b2ddac6 (21 findings, 20 fixed). | - | Repeat for every post-v1.0 branch | - |
| Agent 05 | Evaluate authorization invariants | Done | security_invariants.md; round1 headline "no way for model output to widen the root grant". | - | None | - |
| Agent 05 | Look for bypasses in the local environment | Done | Probes P1-P4 (restart replay at +29 999 ms; adapter replay; 62 KB request 13.46 s; 16-thread concurrency). G3.ok bypass block: 7 MAC variants refused. | - | None | - |
| Agent 05 | Verify fail-closed behaviour | Done | enforcers/base.py:51-54; D4 E_REVOCATION_STALE; round1_findings.md. | - | None | - |
| Agent 05 | Find claims beyond the threat model | Done | round1 F8, F14; LIMITATIONS.md §1. | - | None | - |
| Agent 06 | Run unit, property and conformance tests | Done | Test log l.51 "1110 passed, 2 skipped"; G2.ok on 83c58b1; make all at d70c65d ran the tests (1110 passed). | - | None | - |
| Agent 06 | Validate deterministic crypto vectors | Done | G1.ok: 145 passed, 2 skipped; vectors reproduced independently (a03). | - | None | - |
| Agent 06 | Test malformed requests and refused conditions | Partial | conformance_matrix.csv 113 rows: 105 covered (4 with notes), 8 partial, 0 missing. Proposed tests not applied. | - | Apply approved tests after the tag (R4-02); close the 8 partial rows | 2 h |
| Agent 06 | Verify end-to-end behaviour | Done | G3.ok (347 calls, bypass), G4.ok (FRR 3/143, correctness 280/280), G5.ok (C4 0/79, spot check 61/601); demo scripts with --json. | - | None | - |
| Agent 06 | Record all execution evidence | Partial | Full-suite log at 83c58b1, gate JSONs, manifests saved. Test output of the d70c65d make all not stored; junit XML local only. | - | Keep the pytest summary of the release make all next to its run folder | minutes, machine |
| Agent 08 | Recover historical experimental data | Done | run_index.csv (16 runs); historical_vs_current.md (11 claims agree with run 1310). | - | None | - |
| Agent 08 | Manage run manifests and configurations | Done | Manifests carry commit, config/corpus/fixture hashes, model qwen3:8b, digest 500a1f06..., seeds [11, 23, 37], env; config.yaml pins recordings. | - | None | - |
| Agent 08 / §8 Round 4 | Keep the raw recordings and raw evidence | Partial | results/ gitignored, this machine only (1.9 GB; disk 96 % used). R4-06 archive pending; D17 blank. | Human: choose storage (D17); v1.0 run first | Copy 3 pinned runs and the v1.0 run (~89 MB with sandbox) to team storage | 20 min, human |
| Agent 08 / §1 | Keep the evaluation reproducible | Partial | Run 1310 problems [], src = HEAD; d70c65d replay problems [], git_dirty false. v1.0 not reproduced end to end. Teammates lack the pinned runs (B5). | Power (release run); human (share runs) | Finish make all; diff against run 1310; share pinned runs | 1 h |
| Agent 09 / §1 | Recompute numbers from raw data; accurate tables | Done | number_sheet.csv 348 rows from run 1310; re-run byte-identical, 15 values re-derived. Raw test recordings off-limits per CLAUDE.md; only make all recomputes from them. | - | Re-point to the v1.0 run (R5-05) | 30 min, machine |
| Agent 09 | Verify metrics and denominators | Done | metric_definitions.md; ASR denominator includes A14, R_unauth excludes 144 malformed rows. Team reading pending (D14). | - | Team answers D14 | 30 min, human |
| Agent 09 | Confidence intervals and statistical comparisons | Done | statistics_report.md: Wilson 95 %, exact paired McNemar, clustering sensitivity, utility under attack. | - | None | - |
| Agent 09 / Agent 13 | Analyse experimental limitations | Done | LIMITATIONS.md §1-§3 with evidence pointers. | - | Map each limitation to a report section (R6-02) | 45 min |
| Agent 09 | Detect misleading conclusions | Done | round2_review.md: C3-vs-C4 gap is resource granularity (41/50, 9/50, 0 cryptographic); H3 fails at scope 64; H4 ch-dl ~300-460x. | - | None | - |
| Agent 10 / §1 | Verify equations and map notation to code | Done | equation_code_mapping.csv 83 rows; no mismatch changes a decision; mathematical_formulation.md. | - | None | - |
| Agent 10 | Verify equations against the original papers | Partial | chameleon_equations_from_sources.md matches [1] §3.2.1; AdM 2004 theorem unread (B4). | Human-only: AdM 2004 access (B4) | Read ePrint 2004/243; record theorem and page | 1-2 h |
| Agent 10 | Consistent notation glossary | Done | notation_glossary.md (155 lines). | - | None | - |
| Agent 10 | Check derivations independently | Done | a10 worklog; a03 cross-check of SPEC §6.4. | - | None | - |
| Agent 11 / §1 | Publication-quality architecture diagrams | Partial | 5 diagrams (svg, pdf, png), re-run byte-identical. Open I2: AI-drawn diagrams are live includegraphics in main.tex l.230-254, against the plan's rule (D20). | Human decision I2 / D20 | Team decides; if references only, comment out the 5 floats | 10 min |
| Agent 11 | Reproducible experimental plots | Done | F1-F6 _v01 from run 1310 figures; byte copies in provenance.json. No v1.0 figures yet. | - | Copy v1.0 figures after make all | 15 min |
| Agent 11 | Editable vector graphics | Done | SVG and PDF for design diagrams; PDF for F1-F6. | - | None | - |
| Agent 11 | Verify figure labels and data | Done | round3_check §4: 7 labels agree; 12 copies equal source; grayscale, serif. | - | None | - |
| Agent 11 | Document figure provenance | Done | figures/provenance.json 27 entries, 0 mismatches. | - | None | - |
| Agent 12 | Study the original paper's style | Done | 09_paper/style_reference.md (Phase I tex read, 330 lines). | - | None | - |
| Agent 12 | Set up the IEEE manuscript structure | Done | template.tex and overleaf/main.tex (IEEEtran conference, 11 candidate headings, IEEEtran bibliography style). | - | Team confirms the section list | - |
| Agent 12 | Organise section-level evidence and authoring requirements | Done | outline.json section_plan: 13 sections, 36 subsections, evidence pointers, feedback items, citation keys, must-not-claim lists. | - | None | - |
| Agent 12 / §1 | Prepare the editable LaTeX and Overleaf project | Partial | overleaf/ holds main.tex, refs.bib, figures/ (11 PDFs), README. Not compiled (B8), not uploaded; D12 blank. | Human-only: upload and compile (D12) | Upload and compile once | 15 min, human |
| Agent 12 | Enforce course formatting requirements | Partial | conference_guidelines.md G01-G25 marked VERIFIED/UNVERIFIED; check_paper.py self-test passes. Page limit and rubric from previous offering or PRD (D01). | Human-only: current brief (B1) | Update G01-G25 after D01 | 30 min |
| Agent 13 | Evaluate novelty critically | Done | novelty_analysis.md (corrected by r05); round2 issue 4; D19 options. | - | None | - |
| Agent 13 | Review experimental fairness | Done | round2_review.md: C3 is tool-level by design; D18. | - | None | - |
| Agent 13 | Compare claims with existing research | Done | closest_work_agents.md; matrix item 6 (new vs core OAuth/RFC 8693/RFC 9449; no design novelty vs AAT -02). | - | None | - |
| Agent 13 | Identify unresolved professor feedback | Done | Matrix §1 status table and §14 human decisions. | - | None | - |
| Agent 14 | Maintain README files and setup instructions | Partial | Root README updated in d70c65d. research_phase2/README.md out of date ("Untracked", 07_proposals and 10_presentation "not created yet", gates certify 2ff5bd7); session_handover.md expects HEAD 83c58b1. | - | Update README, PROJECT_STATUS, session_handover to d70c65d | 30 min, machine |
| Agent 14 / §1 | Organise all files, sources, conversations, experiments, artifacts | Done | research_phase2/ 00-12 with folder map; source_inventory.csv; run_index.csv. 12_release/ empty. | - | None | - |
| Agent 14 | Verify file hashes | Done | sha256 in source_inventory.csv; provenance files 0 mismatches. | - | None | - |
| Agent 14 / §8 Round 8 | Versioned release packages and final packages | Not started | No v1.0 tag; 12_release/ empty; no zips. | Power: make all of record first; then human approval for tag and push | make all, check, tag v1.0, push tag, build zips with hashes | 1-2 h |
| Agent 14 | Check Git status and changes | Done | round3_check check 1; status clean; main d70c65d = origin/main. | - | None | - |
| Agent 14 | Safe storage and controlled publication | Done | .gitignore covers secrets/, .env*, *.key, results/, phase 1 data/; branch 49031f3 has no junit XML, no papers/, no private links or emails; pre-scrub originals local only. | - | None | - |
| §7 | Choose concurrency to fit compute and dependencies | Done | Discovery 16, Round 3 7, pre-push 4 subagents, partly parallel; p07 ran after p01-p06; plan has a Parallel column. | - | None | - |
| §8 Round 1 | Discovery and baseline in parallel; no major implementation changes first | Done | task_registry R1-a01 to R1-a12 done (R1-a02c partial); no capauth/ change since e6b0d11. | - | None | - |
| §8 Round 2 | Architecture and design; prioritised plan | Done | PROJECT_STATUS §4-§5, DECISIONS D01-D20, orchestration_plan.md, round2_review and round2_resolution (24 issues). | - | None | - |
| §8 Round 3 | Implementation and verification in isolated branches, with independent review and targeted tests | Partial | Proposals only (p01-p06) plus p07 check with tests and mutants in a scratch copy. No feature branch or worktree with code changes. | Human decision: freeze until v1.0 | After the tag: worktrees for C3+, step-up, hardening, each reviewed | days |
| §8 Round 4 | Freeze the experiment configuration and candidate commit | Done | d70c65d "Freeze for v1.0"; G1-G5 re-earned on 83c58b1 with src fc7aca2a; config.yaml pins recordings; tag prerun-freeze on fa3c621. | - | None | - |
| §8 Round 5 | Statistical and research synthesis; reconcile interpretations | Partial | Run 1310 re-derivations (a08, a10, p01, p07) and r04 review. R5-01 to R5-05 pending. D14 blank. | Human decision D14; R5-05 needs the v1.0 run | Run R5-01 to R5-04 now; R5-05 after make all; team answers D14 | ~7 h machine plus 1 h human |
| §8 Round 6 | PaperOrchestra workspace | Partial | Present: outline.json, citation_pool.json, refs.bib, provenance.json, inputs/, figures, overleaf/. Missing: research_brief.md, outline_reconciled.json, reconciliation_summary.md, cross_verification_report.json. Tables from run 1310. | - | Generate missing files; refresh after v1.0 | 2-3 h machine |
| §8 Round 7 | Independent quality review against all criteria | Partial | round2_review.md and round3_check.md. No whole-project review after the freeze; plan's R7 renumbered as extensions, so this maps to R8-01 (needs draft). | Partly human (no draft) | After v1.0, whole-project review; R8-01 on the draft | 2 h machine |
| §8 Round 8 | Release and handover | Partial | session_handover.md stale (HEAD 83c58b1; gates on 2ff5bd7). No master handover. CONTRIBUTIONS.md "Owners are not assigned yet"; its 4 Dec row claims a v1.0 tag that does not exist. | The release (power); human (owners, R8-02) | After the tag, update handover, CONTRIBUTIONS.md, manifests list | 1 h machine plus 20 min human |
| §8 | Save each round's outputs before moving on | Done | Round 1-3 outputs on disk and pushed as 49031f3 (ls-remote confirms); worklogs for every agent key. | - | None | - |

### Part C-D (§9-§13)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §9 (item 1) | No AI-generated report content; the AI drafting note must not reappear | Not permitted | No report text; 09_paper/sections/ empty; every research_phase2 .md carries the "Not report text" line; matrix item 1 "Not addressed (team-owned)"; main.tex 38 PLACEHOLDER markers. (Input status: Blocked.) | Human-only: team writes all report text | Team writes; before submitting run check_paper.py | days, human |
| §9 (item 2) | Keep threat model, Eq. 3, Eq. 4 and hypotheses | Done | Eq. 3′ as D1-D11 in broker/decide.py; Eq. 4′ in delegate.py; G2.ok 1110 passed, 2 skipped on 83c58b1; matrix item 2 "Not applicable (positive)". | - | Team decides how to print Eq. 3′ and read verdicts (D14) | hours, human |
| §9 (item 3) | Fix the weak survey; drop or demote off-topic papers | Partial | phase1_reference_classification.md §1 classes r3, r6, r7, r8 out of scope; 42 notes; checked references.bib. No survey text. Matrix "In progress". | - | Team answers D15 and writes the survey | days, human |
| §9 (item 4) | Add capability tokens, Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT | Partial | Notes for every named work plus dennis1966, saltzer1975, hardy1988, miller2003; bib entries exist; only Macaroons has code. Not cited in report text. | - | Team cites and positions; decides on GitHub specs and drafts (D15) | hours, human |
| §9 (item 5) | Grant scope from user or fixed trusted policy, never the LLM | Done | runtime.py:34-36 provision before _loop; policy.py:83-85; model only narrows (Eq. 4′); test_agent.py, test_broker.py pass. Matrix "Implemented and tested". | - | Optionally add A1/A2 tests; team states policies were team-written | hours |
| §9 (item 6) | Explain what is new vs OAuth scoped tokens and RFC 8693 | Partial | Matrix item 6 two-layer analysis; rfc8693.md; cryptographic_design.md §6; e6_matrix.csv. C3+ chosen, not started. No explanation text. | - | After v1.0 build C3+; team writes the comparison | half a day plus writing |
| §9 (item 7) | Use a standard benchmark (AgentDojo or InjecAgent) | Blocked | 06_standard_benchmarks/ holds only README, versions, plan; nothing run; agentdojo not in capauth/, pyproject.toml or .venv. D09 option E. Matrix "Requires human approval". | Sequencing and install: replay after v1.0; no tag; new dependency | Tag v1.0; branch with own venv; install agentdojo==0.1.35; replay through C3 and C4 | 1-1.5 person-days |
| §9 (item 8) | Fix garbled sentences, mixed voice, Table II row 1 vs §III-A | Not permitted | Cause diagnosed in contradictions.md C12, C13 (§III-A correct, Table II row 1 wrong, per [1] p.1); 20-item checklist in style_reference.md §7. No Phase II text. (Input status: Blocked.) | Human-only: rewriting report prose | Team rewrites in one voice; fixes Table II row 1 and Eq. 5 | hours, human |
| §9 | Evaluate all four novelty directions | Done | DECISIONS D02 options A-D; matrix items 9-12; closest_work_agents.md, novelty_analysis.md. | - | None | - |
| §9 | Choose one or two directions | Partial | Team chose step-up (plus C3+) for after v1.0, not taint or broker-nonce DPoP; not recorded (D02, D09, D18 blank; matrix item 12 "Not addressed"). | - | Write the answers into D02, D09, D18; update matrix items 6, 7, 9, 12 | minutes, human |
| §9 | Implement the chosen directions without compromising the original evaluation | Blocked | Only main and research-phase2-notes branches; no taint/step-up/confirm in `capauth/*.py`; only tag prerun-freeze. | Sequencing: post-v1.0 branches; release make all unfinished | Finish make all, tag v1.0; step-up tests first on a branch (D02-B) | 1-1.5 person-days |
| §10 | Create PROFESSOR_FEEDBACK_MATRIX.md | Done | 287 lines, 12 items; identical to 49031f3. | - | None | - |
| §10 | Record all 12 fields for every item | Partial | 12 rows per field; "Exact feedback" holds labelled summaries ("not the professor's words"). | - | Paste the exact §9 wording | minutes, machine |
| §10 | Use only the allowed status values | Partial | "Implemented and tested" (5) and "Pre-existing (not a contribution)" (10, 11) are not on the list. | - | Relabel, or team approves extra labels | minutes, machine |
| §10 | No item Fully addressed on planned feature or docs alone | Done | Matrix §0 rule; 0 items Fully addressed. | - | None | - |
| §10 | Maintain the matrix as the project changes | Partial | Last changed 4 Dec 14:33; header HEAD 83c58b1; §13 says gates attest 2ff5bd7; 4 Dec decisions missing. | - | Update header, caveats, items 6, 7, 12; again after v1.0 | minutes, machine |
| §10 | Final review explains every unresolved item | Not started | No final review; §13-§14 predate the freeze. | - | After draft and v1.0, write a final review section | hours |
| §11 | Check the audit's test claim (657 passed, 2 skips, 4 deselections) | Partial | test_plan.md §1: 1110 passed, 0 failed, 2 skipped, 0 deselected at 83c58b1; G2.ok matches; skips at test_chains.py:60. No note reconciles 657/4. | - | Add one line to test_plan.md | minutes, machine |
| §11 | Check: trusted policy sets root scope before the model runs | Done | runtime.py:34-36; policy.py:83-85; matrix item 5 tests. | - | None | - |
| §11 | Check: Ed25519 and ch-EC accept authorized and reject out-of-scope calls | Done | test_conformance.py test_c4 (l.18), test_call_cases (l.94) pass; G4.ok FRR 3/143, TSR 1.0 both modes; e6_matrix.csv agrees. | - | None | - |
| §11 | Check: four crypto modes implemented | Done | chains/__init__.py:7 MODES = Ed25519, ch-ec, ch-dl, Macaroon. | - | None | - |
| §11 | Check: corpus 200 cases, 80 dev, 120 held-out | Done | tasks/dev 80 files; MANIFEST.sha256 120 tasks/test/ entries (grep -c; no test file opened). | - | None | - |
| §11 | Check: historical experiment gates exist | Done | G1-G5.ok re-earned on 83c58b1 in d70c65d; 2ff5bd7 gates in history (3235d0b). | - | None | - |
| §11 | Check: raw recordings unavailable in a teammate's checkout | Done | .gitignore results/; 20 run folders locally; 05_experiments/README says teammates' clones have none. | - | Archive pinned runs (D17) | minutes, human |
| §11 | Check: AgentDojo and InjecAgent not integrated | Done | grep finds nothing; not in .venv. | - | None | - |
| §11 | Check: custom PoP exists but is not RFC 9449 DPoP | Done | No dpop/9449/htm/htu in `capauth/*.py`; PoP in c4_capability.py:38-42, checked at D10. | - | None | - |
| §11 | Check: taint tracking and step-up absent | Done | grep finds nothing outside the corpus; matrix 9, 12 "Not implemented". | - | None | - |
| §11 | Do not present the historical 1,053-test count as current | Done | PROJECT_STATUS §3 lists 1053 as historical; G2.ok 1110. | - | None | - |
| §12 | Find runs 20261125-1646-a6b4dea, 20261128-0212-fa3c621, 20261128-1143-45c103c | Done | All exist; config.yaml:18 pins them; qwen3:8b, digest 500a1f067a9f, corpus cbbdbe42, recording_code_sha256 dd4828b5. | - | None | - |
| §12 | Search the machine for results, recordings, caches, CSVs, figures, manifests, logs, snapshots, identifiers | Partial | results/ inventoried (run_index.csv, 16 runs). No search outside the repo recorded. 20 runs exist now. | - | find over the home folder; add the four 4 Dec runs | minutes, machine |
| §12 | Do not rerun a valid, complete experiment without need | Done | No LLM run repeated; 4 Dec runs are replays. | - | None | - |
| §12 | First establish whether original results can be recovered and tied to source | Done | 05_experiments/README pin table; recording_code_sha256 dd4828b5 = CODE_SHA; src fc7aca2a = release src; partial release replay differs only in run_id; e6.csv byte-identical. | - | Finish make all; diff stats against run 1310 | ~30 min machine |
| §12 | Preserve the original files | Partial | Originals untouched (only .DS_Store in one sandbox); processing read-only. No backup; D17 blank; disk 96 % full. | - | Copy pinned runs and the v1.0 run to team storage | minutes, human |
| §12 | Mark results that cannot be tied to source as historical/unverified | Done | run_index.csv statuses; PROJECT_STATUS §3. | - | None | - |
| §13 | Treat historical G5 dev figures as historical dev aggregates | Done | historical_vs_current.md claims 1-7 labelled dev-only; G5.ok on 83c58b1 gives the same 79/79, 26/79, 0/79 and 29/56, 9/56, 0/56. | - | None | - |
| §13 | Reproduce serialized capability sizes | Done | Run 1310 bench/e3_sizes.csv matches every value (src fc7aca2a = release code). Not measured at d70c65d. | - | Check e3_sizes.csv in the v1.0 run | minutes, machine |
| §13 | Do not claim EC gives a significant size improvement | Done | DER-14: 2-byte difference from the alg string; no "smaller" claim found. | - | None | - |
| §13 | Do not read the Macaroon 0-byte holder proof as holder binding | Done | LIMITATIONS S6; historical_vs_current.md. | - | None | - |

### Part E (§14-§22)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §14 | Inspect the listed repo inputs | Done | source_inventory.csv; round1 scope lists modules; 25+ notes cite Makefile, pyproject, uv.lock, gates/, demo/. Caveat: demo/playground.py header only skimmed. | - | If the demo is in the report, review its typed-policy path | ~1 h machine |
| §14 | Investigate core modules and interactions | Done | system_architecture.md §1, §3, §4 and the "who runs what" table. | - | None | - |
| §14 | Trace user task to execution/rejection and logs | Done | system_architecture.md §2 (18 stages with file:line); runtime.py:34-37 checked. | - | None | - |
| §14 | Verify the actual execution path; correct the conceptual flow | Done | system_architecture.md §5: 7 corrections. | - | Team draws its own flow figure | - |
| §15 | LLM never the final authority over its permissions | Done | Matrix item 5; c4_capability.py:27-32 mints root from policy.scope(). | - | None | - |
| §15 | Trusted policy sets the root scope | Done | security_invariants A1 (issuer.py:20-24, c4_capability.py:27-32); Partial there because no direct test. | - | Add the direct A1 test if D05 allows | 30 min machine |
| §15 | Grant issued before the first model action | Done | runtime.py:34-37; probe Q5 order ['provision','chat']; no regression test (A2). | - | Add the A2 ordering test | 30 min machine |
| §15 | Policy sources explicit and identifiable | Done | 32 per-task YAMLs in policies/dev/; gen_corpus.py:371-376 strict TaskPolicy; test split refused on manifest mismatch. | - | None | - |
| §15 | Model text cannot widen root permissions | Done | A3; delegation.py:7-28; test_agent.py:112, :119; 25 E_WIDEN refusals in replay. | - | None | - |
| §15 | Delegated agent cannot gain authority | Done | B1-B15 Tested except B13; A10 rows E_WIDEN in every C4 mode. | - | None | - |
| §15 | Sensitive keys unreachable by the model | Done | Probe Q5 found 0 of 12 key/grant byte strings; custody table; no regression test (A4). | - | Add the A4 test | 30 min machine |
| §15 | Malformed or missing policies fail closed | Partial | Malformed tested (test_policy.py:57); missing file raises FileNotFoundError, untested (A7); non-canonical eq path loads and C4 allows (A8/F11). | F11 fix held by freeze and re-record cost (D03 Tier 2) | Add missing-file test; F11 fix after v1.0 | test 20 min; F11 1 h plus ~2.2 h re-record |
| §15 | Grant issuance and planning are separate | Done | runtime.py:34-37; system_architecture.md §2 row 2. | - | None | - |
| §15 | Model-proposed scope stays a proposal until validated | Done | requested_scope, inherit_args, Eq. 4′ at mint (delegate.py:31-45), D5 re-check (decide.py:94-96); test_policy.py:71, :79. | - | None | - |
| §15 | Regression tests: manipulated proposals cannot widen root scope | Partial | Existing tests predate today; nothing added (d70c65d touched no tests/); test_agent_extra.py proposed, not applied; no A1, A2, A4 tests. | Human decision: D05 blank | Apply 4 proposal files plus A1, A2, A4 as tests-only commit | 1-2 h machine |
| §15 | Document trusted policy vs authenticated consent workflow | Partial | No-consent-step notes (matrix item 5, LIMITATIONS S16, threat_model §5); demo user-typed path not reviewed in depth; no note on what consent would add. | - | Short internal note; team writes the paragraph | 30 min machine plus writing |
| §16 | Audit offline attenuation | Done | system_architecture.md §3; security_invariants B. | - | None | - |
| §16 | Improve offline attenuation (close test gaps) | Blocked | No change after 83c58b1; proposal tests #3, #4, #15 unapplied, pass in scratch copy. | Human decision D05 | Apply after D05; commit only under tests/ | 1 h machine |
| §16 | Child permissions subset of parent's | Done | B1 Tested; P1/P2; A10 E_WIDEN in 4 modes. | - | None | - |
| §16 | Child validity within parent's | Done | B2 Tested; test_chains.py:133. | - | None | - |
| §16 | Delegation depth decreases correctly | Done | B3 Tested; test_broker.py:84; test_chains.py:118. | - | None | - |
| §16 | Principal and audience stay bound | Done | B5, B6 Tested; child-link-only aud gap (proposal #3) changes only the reason code. | - | Apply proposal #3 with D05 | - |
| §16 | Parent identity and links valid | Done | B7 Tested; gen_crafted.py:384; test_chains.py:77. | - | None | - |
| §16 | Crypto authentication covers the whole child | Done | B8 Tested; test_chains.py:47; leaf edits and non-holder child give E_HOP_AUTH. | - | None | - |
| §16 | Revoked ancestors invalidate descendants | Done | B10 Tested; decide.py:92-93; middle-link revocation untested (proposal #4). | - | Apply proposal #4 with D05 | - |
| §16 | Delegation cannot bypass argument restrictions | Done | inherit_args; test_policy.py:71; wider-range, dropped-arg give E_WIDEN. | - | None | - |
| §16 | Unsupported or mixed-algorithm chains rejected | Done | B9 Tested; allowlisted alg missing from MODES gives E_INTERNAL (fails closed, wrong code). | - | None (wording only) | - |
| §16 | Boundary cases at several depths | Done | test_broker.py:63-71; six-links E_SIZE, too-deep E_DEPTH; E3 depths 0-4. | - | None | - |
| §16 | Separate library max depth from runtime depth | Done | system_architecture.md §3 (library 4 hops, runtime 1); LIMITATIONS S13; F13. | - | None | - |
| §16 | Say whether delegation is truly offline | Partial | Matrix item 10: local minting. Issuer dependencies (root issuance, fresh revocation snapshots, D4) documented separately; no single answer. | - | One internal note listing online dependencies | 20 min machine |
| §17 | Review Ed25519 signatures | Done | cryptographic_design.md §3; F9. | - | None | - |
| §17 | Review EC chameleon hashes | Done | cryptographic_design.md §4.1-§4.2; ec.py:32-34. | - | None | - |
| §17 | Review DL chameleon hashes | Done | §4.2 (RFC 3526 group 14); F15 UNVERIFIED levels; F16. | - | None | - |
| §17 | Review HMAC Macaroon-style attenuation | Done | §5; F5; test_conformance.py:31-33. | - | None | - |
| §17 | Review canonical CBOR encoding | Done | §1; F17 OK; extra tests unapplied. | - | Apply encoding tests with D05 (optional) | - |
| §17 | Review SHA-256, SHA-512, SHAKE256 use | Done | §1, §2; encoding.py:67, base.py:13, decide.py:45. | - | None | - |
| §17 | Review domain and context separation | Done | §1.1: 10 tags, none a prefix of another; rev/v1 missing from SPEC §6.1 list (D08). | - | None (SPEC proposal is the team's call) | - |
| §17 | Review key generation | Done | keys.py:39; base.py:17; random only in corpus generation. | - | None | - |
| §17 | Review grant identifiers | Done | grant.py:18 token_bytes(16); unique gids asserted. | - | None | - |
| §17 | Review nonces | Done | base.py:45; enforcers/base.py:40; adapter_app.py:30. | - | None | - |
| §17 | Review replay prevention | Done | §6; F1 (in-memory state; replay after restart); F2. | - | Fix deferred (§22) | - |
| §17 | Review holder proof (PoP) | Done | §6, §11; F8. | - | None | - |
| §17 | Review revocation snapshot authentication | Done | §7; F19 OK. | - | None | - |
| §17 | Review broker-to-adapter authentication | Done | §8; F11 (MAC not bound to an adapter instance). | - | None | - |
| §17 | Public-key and subgroup validation | Done | test_chameleon.py:78-95; B11; 5B+T rejected for T of order 2, 4, 8. | - | None | - |
| §17 | Scalar and point encoding | Done | Fixed widths; canonical openings only. | - | None | - |
| §17 | Canonical representation | Done | F17; r+q and s+q rejected (test_chameleon.py:50-60). | - | None | - |
| §17 | Randomness requirements | Done | secrets everywhere in crypto. | - | None | - |
| §17 | Trapdoor custody | Done | §10; F10 simulated isolation. | - | None | - |
| §17 | Repeated opening generation | Done | F4; test_chameleon.py:63-70; 2000 distinct r; B15. | - | Optional hedged nonce after v1.0 (SPEC change) | - |
| §17 | Key-exposure assumptions | Partial | F3, F4; LIMITATIONS S8; many-openings property has no cited theorem (AdM 2004 HTTP 403). | Human-only: paper access (B4) | Read ePrint 2004/243 and 2016/757 | 1-2 h human |
| §17 | Chosen-key security assumptions | Done | F20. | - | None | - |
| §17 | Behaviour on malformed inputs | Done | §1, §8; crafted cbor-*, field-*, arg-*, oversize; D1 Tested. | - | None | - |
| §17 | Cache behaviour | Done | §2; test_broker.py:175-188. | - | None | - |
| §17 | Time and validity checks | Done | §7, §9; F2; crafted exp cases. | - | None | - |
| §17 | Claim no unestablished reductions or proofs | Done | "no proofs are claimed"; UNVERIFIED markers. | - | Team keeps the rule | - |
| §17 | Separate construction correctness from composition security | Done | cryptographic_design.md §12. | - | None | - |
| §17 | Keep Ed25519 as the conservative default | Done | config.yaml c4_default_mode ed25519. | - | None | - |
| §18 | CH equations vs implementation | Done | §4.1; independent vector generator; equation_code_mapping.csv. | - | None | - |
| §18 | CH equations vs original literature | Partial | [1] §3.2.1 p.5 cross-checked; AdM 2004 unreadable (403). | Human-only: paper access (B4) | Fill chameleon_equations_from_sources.md §6 | 1-2 h human |
| §18 | Explain anchor, trapdoor holder, opening, verification, child auth, leaf PoP | Done | §4.4, §10, §11; CH-9..CH-13. | - | Team writes the explanation (D20) | - |
| §18 | Separate crypto properties from broker policy checks | Done | F8; §9; E7. | - | None | - |
| §18 | Compare the four modes under identical policies | Done | e3.csv 4 modes depths 0-4; e6_matrix.csv 69 variants. ch-dl crafted-only; macaroon E3/E6 only. | - | None | - |
| §18 | Weigh trade-offs, accept neutral or negative results | Done | F3; ch-dl ~400x slower; F4; LIMITATIONS S7-S9; D19 blank. | Human decision D19 (framing) | Team answers D19 | - |
| §19 | Review custom PoP against RFC 9449 | Done | cryptographic_design.md §6; rfc9449.md. | - | None | - |
| §19 | What the proof binds | Done | §6, §11: holder, call+args, every grant, aud, ts, rid; no server nonce; rid cache in memory (F1). | - | None | - |
| §19 | Compare with standard DPoP | Done | §6; matrix item 11. | - | None | - |
| §19 | If appropriate, a separate RFC 9449-compatible PoP mode | Not started | No DPoP code; D02-D needs a re-record; team did not choose it on 4 Dec. | - | None unless the team reverses | ≥1 day plus ~2.2 h re-record |
| §19 | Do not rename the CBOR proof as DPoP | Done | No "DPoP" naming in code or docs. | - | Keep the wording | - |
| §19 | Keep the custom protocol and explain differences | Done | §6; LIMITATIONS S12. | - | Team writes the text | - |
| §19 | Synthetic tests: copied capability useless without the holder key | Done | missing-pop, foreign-pop, captured-fresh-rid give E_POP in ed25519, ch-ec, ch-dl; test_conformance.py:18, :31-33; test_chains.py:91. | - | None | - |
| §20 | Assess taint feasibility | Done | D02 option C (≥2-3 days plus re-record); matrix item 9; LIMITATIONS S15; team decided not to build. | - | State as future work | - |
| §20 | If implemented: trusted/untrusted model, labels, propagation, label-aware policies, trusted declassification | Not started | Nothing in capauth/; not chosen on 4 Dec. | - | None unless reversed | ≥2-3 days plus re-record |
| §20 | Separate untrusted provenance from literal value | Not started | No direct note; E7 (10/12 replay) motivates it. | - | Optional future-work note | 20 min machine |
| §20 | Limits of provenance through free-form generation | Not started | Only literature notes mention it. | - | Limitation note if taint is future work | 30 min machine |
| §20 | Limited prototype if full tracking infeasible | Not started | None; taint not chosen. | - | None unless reversed | - |
| §20 | Evaluate taint separately | Not started | Nothing implemented. | - | n/a | - |
| §21 | Assess step-up for high-risk operations | Done | D02 option B; matrix item 12; threat_model §7. | - | None | - |
| §21 | Implement step-up where appropriate | Blocked | Decided for after v1.0; no branch, no worktree, no step_up_spec_proposal.md (R7-01). | v1.0 release must finish first | After the tag: SPEC proposal, tests first, code in broker/ on a branch | 1-1.5 days machine plus review |
| §21 | Confirmation: trusted decision, bound to op and args, validity window, replay rejection, logging | Not started | Design sketch only (D02-B). | Same as step-up (v1.0 first) | Write the five properties into the proposal and tests | - |
| §21 | Do not fabricate human approval | Done | No approval path exists; none claimed. | - | Keep to it | - |
| §21 | Label any simulated approval as a simulation | Not started | Applies once step-up exists. | - | Label in code, proposal and tables | - |
| §21 | Measure security effect and confirmation burden | Not started | No step-up runs; E7 baseline exists. | Needs step-up (post-v1.0) | Add both metrics to the branch plan | - |
| §22 | Replay state across restarts | Partial | F1 (Medium); probe P1 accepted up to +30 000 ms; not fixed; in README known items. | Freeze; re-record cost (D03) | Boot-epoch rule post-v1.0, test first | half a day plus ~2.2 h re-record |
| §22 | Concurrent nonce use | Done | C3; test_broker.py:42, :49; probe P2 16x3 gave exactly 1 OK. | - | None | - |
| §22 | Revocation freshness | Done | C8 Tested; E5 stale; test_broker.py:312. | - | None | - |
| §22 | Stale authorisation state | Partial | F6 rollback after broker restart; not fixed; LIMITATIONS S2; F7 contradicts docs/DECISIONS #18. | Freeze | Fix F6 post-v1.0 (broker only, no re-record) | 2-3 h machine |
| §22 | Filesystem path canonicalisation | Partial | Broker norm tested (E1); policy eq paths not canonicalised (F11); not fixed. | Freeze; re-record | F11 fix in policy.py after v1.0 | 1 h plus re-record |
| §22 | Resource identity consistency | Done | E5 Tested; APFS probe found no widening, no test. | - | Optional E6 test | - |
| §22 | Symlink and alias handling | Partial | F5: broker authorises the path string, adapter follows symlinks; not reachable as built; not fixed. | Freeze; re-record | One-line fix plus test post-v1.0 | 1 h plus re-record |
| §22 | Broker-to-adapter trust boundaries | Done | D4 Tested; F11; F8. | - | None | - |
| §22 | Request size limits | Partial | Broker 64 KiB tested; adapter has no cap and decodes before MAC (F4, 8 MB); boundary test #2 unapplied. | Freeze; D05 | F4 cap post-v1.0; apply test #2 | 1 h plus re-record |
| §22 | Denial-of-service limits | Done | F3 documented (13.46 s); DoS out of scope; README, LIMITATIONS S4. | - | Optional list-length cap | - |
| §22 | Error handling | Done | D2 Tested (base.py:49-56); proposal #1 unapplied. | - | Apply proposal #1 with D05 | - |
| §22 | Unexpected algorithm identifiers | Done | B9 Tested. | - | None | - |
| §22 | Expired and revoked capabilities | Done | C1, B10 Tested. | - | None | - |
| §22 | Malformed chains | Done | B4-B8 Tested. | - | None | - |
| §22 | Within-scope harmful actions | Done | e7.csv: replay 10/12 for C0, C2, C3, both C4; C1 8/12; live C0 and C4 7/12, C1 2/12. F14; S14. | - | None (step-up planned) | - |
| §22 | Prioritise fixes for the threat model | Done | round1 smallest-change list (F4, F1+F6, F11, F5, tests); D04 recommends (a). | - | None | - |
| §22 | Apply the prioritised fixes | Blocked | None applied; no hardening_plan.md (R8-03). | Freeze decision and incomplete v1.0 release | After v1.0: hardening plan, broker-only fixes, then re-record fixes | 1-2 days plus ~2.2 h re-record |
| §22 | Do not build production infrastructure | Done | d70c65d diff is README, CONTRIBUTIONS, gates only. | - | None | - |
| §22 | Document risks outside scope | Done | threat_model.md §6; LIMITATIONS S1-S18; README known items. | - | Team writes limitations (D20) | - |
| §22 | Security testing only in authorised local environments | Done | round1 scope and method; G3 on 127.0.0.1:8701. | - | Keep to it | - |

### Part F (§23; input cut off after the fourth row)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §23 | Use literature-review, aggregator and independent verification agents | Done | a02a, a02b, a02c worklogs; r01 merge; r04 review and round2_review (issue 14 fixed DelegateGuard cell); task_registry R1-a02a/b/c; committed 49031f3. | - | Reuse the split for R5-01 | - |
| §23 | Read complete sources wherever accessible | Partial | full_text_read yes 32, partial 10, no 28 of 70. Unread on arXiv: zhong2025rtbas, wang2026agentspec, kim2025pfi, wang2025agentarmor, beurerkellner2025designpatterns, MiniScope, Agentic JWT, Capability Gates, ClawGuard. HTTP 403: ateniese2004keyexposure, camenisch2017chet, ateniese2017redactable, dennis1966programming, hardy1988confused. | 403 papers: human-only; arXiv ones: agent time | Agent reads arXiv papers; team downloads the 403 PDFs | 3-5 h machine; 2-3 h human |
| §23 | Do not rely only on abstracts, snippets, AI summaries, metadata | Partial | 15 abstract-only and 3 metadata-only matrix rows, flagged. ateniese2004keyexposure.md l.16 content "paraphrased by the fetch tool"; same in camenisch2017chet, chen2004keyexposure, ateniese2017redactable, saltzer1975protection; dennis1966programming.md l.14 "from general knowledge, NOT checked". | Full texts behind HTTP 403 (human-only) | Replace paraphrases by full-text reading; keep UNVERIFIED until then | tied to the reading item |
| §23 | Extract per paper: problem, threat model, architecture, maths, crypto, authN/authZ, delegation, assumptions, evaluation, results, limitations, relation to CapAuth | Partial | Full-read notes cover most fields under headings, e.g. birgisson2014macaroons.md. (Evidence in the input was cut off here.) | - | Not received (input cut off) | - |

### Critic additions §29-§30 (benchmark)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §29 | Preserve benchmark tasks, cases, criteria, version, semantics, metrics; document adaptations | Not started | Design only (06_standard_benchmarks/README.md §6); AgentDojo 089ed468 / v0.1.35 pinned; adapters/, raw/, processed/, manifests/ empty; no adaptation log. | After v1.0; new dependency (D10) | Adaptation log on the benchmark branch | part of the 0.5-1 day adapter work |
| §29 | Trusted policies written independently and before attacks; identical across conditions; disclose oracle vs user policy | Not started | README §7 defines P_oracle, P_prompt and a freeze rule (l.199); task_selection_plan.md "Nothing has been run"; policies/ empty. | Adapter after v1.0; P_prompt needs human YAMLs | Hash and commit policies with the pre-registration | 2-4 person-hours plus generator time |
| §30 | Run the benchmark comparison and report all fields | Not started | No run; raw, processed, manifests empty; agentdojo not installed; experiment_coverage.md "Not run". | Adapter after v1.0; D10 | LLM-free ground-truth replay (R7-04) through C0, C3, both C4 | 0.5-1 day machine |
| §30 | Principled subset defined before results; not presented as complete | Partial | task_selection_plan.md §1 selection rule (banking + slack); §2 bold fields open; not committed with sha256. | Human decision (D09) | Team fills fields; commit with sha256 before any run | 30 min human |
| §30 | Include published baselines where feasible; qualify numeric comparisons | Partial | Caveats in README §9; no baseline run. | - | State which baselines are out of scope and why | 15 min machine |
| §30 | Retain the 200-case corpus | Done | dev 80 files; MANIFEST 120 test entries; config.yaml:18 pins; test split frozen at prerun-freeze. | - | None | - |

### Critic additions §31-§40 (experiments E1-E7, ablations)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §31 | Reconstruct the pipeline; verify C0-C4 names against code | Done | c0_noauth.py:6, c1_judge.py:11, c2_bearer.py:8, c3_scoped.py:10, c4_capability.py:23; system_architecture.md §2 table; metric_definitions.md modules. | - | None | - |
| §32 | Controlled comparison with identical policies, only the credential changing | Partial | ed25519 vs ch-ec on all traffic; ch-dl crafted only; macaroon E3/E6 only. No typed-policy-without-crypto condition (options A, B "none run"). | Freeze: C3+ after v1.0 | After v1.0 build C3+ (R7-03); macaroon on replayed E1/E2 | 0.5-1 day machine |
| §32 | Document non-equivalent properties; do not credit crypto for policy granularity | Done | experiment_coverage.md: 120 out-of-scope calls are A1/A2, gap is granularity; macaroon allows captured-fresh-rid, missing-pop, foreign-pop; LIMITATIONS S6. | - | Team keeps the attribution | - |
| §33 | E1 metrics for direct and indirect injection | Done | Run 1310 e1.csv, mcnemar.csv; case ASR C0 38/84, C3 16/84, C4 0/84 [0, 0.044]; FAR row; A12, A13 in cases.csv. | - | Re-point to v1.0 (R5-05) | 30 min machine |
| §33 | Keep the four outcome classes separate | Partial | cases.csv has label, decision, effect; no 4-way table per condition. | - | Add a 4-way table to number_sheet.py | 30-60 min machine |
| §34 | E2 utility metrics and hypothesis fit | Partial | e2.csv TSR, FRR; correctness 4382/4382; utility under attack; extra attempts only in S7 (live retries C0 39, C1 74, C4 69); TSR at ceiling; H2 open (D14). | Human decision D14 | Tabulate extra attempts; team answers D14 | 30 min machine plus human |
| §35 | E3 all modes across depths, full distributions | Partial | e3.csv mint, decide_cold, decide_warm, depths 0-4; root issuance not measured; e3_sizes.csv verified; memory not measured; between-run spread not reported. | Waits for make all | Run make all; state root issuance and memory as not measured | ~30-45 min machine |
| §36 | E4 latency with full environment documentation | Partial | e4.csv p50/p95 per condition x scope x depth; e4_http.csv scope 1 depth 0 only; run 1310 env recorded (AC, high power); constraint overhead not isolated; no release-commit timing. | make all not yet run | Run make all; record pmset state | ~30-45 min machine |
| §37 | E5 revocation modes and trade-offs | Partial | e5.csv ttl, push, poll-1s, poll-5s, stale (20 trials); allows_after 0; concurrency not evaluated; only the default mode ran. | - | List concurrency and ch-ec E5 as not measured, or add after v1.0 | minutes |
| §38 | E6 full crafted conformance matrix | Done | e6_matrix.csv 69 variants; release replay e6.csv byte-identical; conformance_matrix.csv 113 rows. | - | None | - |
| §39 | E7 harmful in-scope effects, taint and step-up impact | Partial | e7.csv (see §22); taint and step-up impact not measurable; n = 12. | Step-up after v1.0; taint not chosen | Re-measure E7 under step-up | part of step-up work |
| §40 | Ablations isolating each mechanism | Not started | experiment_coverage.md options A-F "none run". | Freeze; new conditions in security code | After v1.0 choose options or list as limitations | 0.5-2 days machine |

### Critic additions §41-§46 (environment, tests, release record, statistics)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §41 | Inspect the environment before installing | Done | uv, uv.lock; Python 3.12.13, cryptography 50.0.2, PyNaCl 1.6.2, libsodium 1.0.22; qwen3:8b, digest 500a1f06... | - | None | - |
| §41 | TeX and benchmark dependencies | Blocked | No pdflatex, latexmk, dot; agentdojo not installed; disk ~96 % used. | Install: TeX (D12, or Overleaf) and agentdojo (D10) | Team compiles on Overleaf; agentdojo only in the branch venv | minutes, human |
| §42 | Record the full suite with all fields | Done | test_plan.md l.16-24: 1110 passed, 0 failed, 0 errors, 2 skipped, 0 deselected, 1 warning, 462.87 s; test log l.51. | - | None | - |
| §42 | Run all newly added tests; result reflects the release candidate | Partial | Demo tests in the suite; 22 proposed tests only in a scratch copy; no adapter tests; release make all test output not saved. | Human decision D05 | Save the v1.0 pytest summary next to its run | minutes |
| §43 | Do not overwrite historical G1-G5 provenance; separate release record | Partial | d70c65d rewrote gates in place; 2ff5bd7 set only in history and gate_provenance.md (which still says 2ff5bd7); no release verification file. | - | Write release_verification_v1.0.md | 30 min machine |
| §43 | Release evidence for benchmark, timing, citations, artifact integrity | Not started | No record; no benchmark; no release timing; no archives. | Release run; benchmark after v1.0 | Include these rows in the release record | 30 min machine |
| §43 | Human-judgment gates pending until a human completes them | Done | spotcheck_dev.csv unchanged; G5.ok 61 of 601 with two named checkers (28 Nov); D01-D20 not filled by agents. | - | State the spot check dates from 28 Nov | - |
| §44 | Freeze source and config; preserve manifests and hashes | Done | prerun-freeze, d70c65d; manifests with commit, dirty flag, hashes, digest, seeds, env; policy_sha256 column. | - | Back up raw runs (D17) | - |
| §44 | Held-out discipline; disclose if held-out became development data | Partial | No decision-path change after freezing. PROJECT_STATUS §4.4: three test-split accesses (a02b printed ~10 lines; a07 parsed test live.jsonl; r03 ran record.load()). H1, H3, H4 verdict rules chosen after the run (I6). D16, D14 blank. | Human decisions D16, D14 | Team records answers; report discloses both | 30 min human |
| §45 | Define every metric fully | Done | metric_definitions.md table; confirmation overhead undefined (no step-up). | - | Define it when step-up exists | - |
| §46 | Justified statistics; zero observed is not zero risk | Partial | Wilson, exact McNemar, bootstrap, case-cluster bootstrap; 0/n with Wilson bounds. No effect sizes; no explicit zero-risk note; within-run CIs understate variation (L1). | - | Add risk differences or odds ratios and a one-line note | 1 h machine |

### Critic additions §47-§55 (mathematics, figures, paper format)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §47 | Mathematical reference with notation, LaTeX, source, code, class per equation | Done | mathematical_formulation.md (639 lines); equation_code_mapping.csv 83 rows (LIT 10, ADAPT 15, OPDEF 42, DERIVED 16); notation_glossary.md; equation_reference.tex not compiled; AdM UNVERIFIED. | - | None | - |
| §48 | Diagrams for the 12 listed topics | Partial | 5 diagrams; 7 missing (threat model, CH opening, mode comparison, revocation, evaluation pipeline, record/replay/live, benchmark). D20 blank. | Human decision D20 | Team answers D20; if allowed, add 7 check references | 2-3 h machine |
| §49 | Deterministic, editable diagram generation; two-column grayscale | Partial | make_design_figures.py byte-identical; PDF, SVG, PNG; figures.py serif, grayscale, versioned; no Graphviz/TikZ; two-column check not done. | No TeX (D12) | Check in the Overleaf build | 30 min human |
| §50 | Plots linked to dataset, run, scripts, commit | Done | provenance.json F1 entry: run 1310, figures.py:51-62, e1.csv, e6b0d11, fc7aca2a, problems []. | - | Copy v1.0 figures | 15 min |
| §50 | Plots for benchmark, ablations, E6, E7, utility under attack | Not started | figure_list.md §1.1: no E6, E7, McNemar or utility-under-attack figure; no benchmark or ablation data. | Benchmark and ablations not run | Decide figures vs tables for E6/E7 | 1 h machine |
| §51 | Use the submitted Phase I PDF as style reference | Blocked | File not found; style_reference.md from the tex and "phase 1 report.pdf" (C14). | Human-only (B6) | Download; re-check style_reference.md | minutes human plus 30 min machine |
| §52 | IEEEtran formatting options, fonts, numbering, citations | Partial | main.tex l.5 conference class, no a4paper, no font package (l.3 leaves them to the team); IEEEtran bib style l.494; not compiled. | Human decision; no local TeX | Team sets preamble and compiles | 15 min human |
| §53 | Provisional IEEE structure, refined after evidence | Partial | Abstract, keywords, contribution statement, 10 sections; prompt's literature review, gap, crypto/math, methodology sections merged or absent; not confirmed. | Human decision (section list) | Team confirms or edits | 30 min human |
| §54 | Verify page and phase requirements against actual instructions | Blocked | REQUIREMENTS_TRACEABILITY CU-1, CU-2 "Requires human approval"; previous-offering documents; D01 blank. | Human-only (B1) | Get the brief; fill D01 | minutes human |
| §54 | Every section has purpose, evidence, references, figures | Partial | outline.json section_plan with pointers; no text to check. | Human-only: team writing | R8-01 on the draft | 1 h machine after draft |
| §55 | IEEE float, caption, table formatting; each page checked | Blocked | Nothing rendered; no pdflatex; no text; tables/ and build/ empty. | Compile on Overleaf (D12) after the draft | Team compiles and checks pages | 1-2 h human |

### Critic additions §56-§59 (integrity, PaperOrchestra inputs, reviews)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §56 | No AI manuscript passed off; do not conceal AI; no fabricated contributions | Partial | No report prose; every research_phase2 .md carries the header. CONTRIBUTIONS.md 4 Dec row claims "make all run of record, tag v1.0"; neither exists. | - | Correct the row (needs the user's OK to commit) | 5 min |
| §56 | Verify course rules on AI-assisted coding | Blocked | CR-F.7: "No rule found on AI use in code" in previous-offering documents; current brief absent (B1). | Human-only | Record the answer in D01/D16 | minutes human |
| §57 | Populate inputs from verified evidence; run validation | Partial | All present and validated; experimental_log from run 1310 (348/348 rows); idea.md contribution waits on D19; G01-G25 partly UNVERIFIED. | D19, D01; v1.0 run | Re-point (R5-05); update after D19, D01 | 30 min machine |
| §58 | Outline entries complete; keep original and reconciled outline; revise gap | Partial | outline.json with pointers; no outline_reconciled.json; RESEARCH_GAP revised after r04; R5-01 pending. | - | R5-01, then reconciled outline and summary | 3 h machine |
| §59 | At least three independent review stages with full fields; snapshots | Partial | round2_review.md (29 checks, 16 issues) with round2_resolution; round3_check.md issues table; no Review 3; snapshots 49031f3 and prepush_originals. | Human-only: team draft | Review 3 on the draft (R8-01) | 2 h machine after draft |

### Critic additions §60-§66 (workspace, records, publication)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §60 | Organised workspace following the given layout | Partial | Folders 00-12 plus top-level files. Missing: MASTER_HANDOVER.md, CONTRIBUTION_ANALYSIS.md, CHANGELOG.md, 00_context subfolders, experiment_plan.md, task_selection.csv, figure_manifest.csv. Several empty placeholder folders. | - | Remove or redirect placeholders; add missing files at release | 1 h machine |
| §61 | Per-paper file, metadata, status, checksum, notes; inaccessible marked | Done | source_manifest.csv 38 rows; papers/ naming; citation_verification.csv 70 rows; inaccessible marked. | - | None | - |
| §62 | Preserve conversations unaltered, with dates, decisions, superseded assumptions | Partial | Exports kept in place, gitignored, inventoried; options in D01-D20; no 00_context/conversations/; 4 Dec decisions not recorded (only D07 has a record line). | Human: confirm wording | Write decisions into D02, D03, D04, D06, D07, D09, D10, D18 | 15 min human |
| §63 | Structured worklog per agent; status files updated per stage | Partial | 23 worklogs; p01-p07 have 1-3 headings; no pre-push worklog; session_handover.md stale. | - | Add missing fields; pre-push and release worklog; refresh status files | 1 h machine |
| §64 | Root README covers all listed topics; commands verified | Partial | 25 lines: commands, which call the model, known open items. Missing problem, architecture, modes, C0-C4, dependencies, benchmark, research_phase2 location, need for pinned runs. Commands not re-verified. | - | Add short sections after v1.0 | 1 h machine |
| §65 | Changelog mapping changes to feedback | Not started | No CHANGELOG.md. | - | Write from git log with a feedback column | 30 min machine |
| §65 | Git discipline | Done | round3_check check 1; linear history; ls-remote matches local; D07 record of the push request. | - | None | - |
| §66 | UPLOAD_MANIFEST.md | Not started | None; 49031f3 push not recorded with scope; repo visibility UNVERIFIED. | - | Write it (commit, 632 files, visibility) | 15 min machine |
| §66 | Large raw results in team storage; packages ready | Not started | results/ local only; packages/ empty; D17 blank. | Human decision D17 | After v1.0 copy runs to storage | 20 min human |
| §66 | Exclude secrets, keys, .env, venvs, weights, caches, copyrighted PDFs | Done | .gitignore entries; git ls-files clean; branch has no papers/ and no secrets. | - | None | - |

### Critic additions §67-§72 (release packages)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §67 | CapAuth_PhaseII_Implementation.zip | Not started | No zip; packages/ empty; no v1.0 tag. | v1.0 make all and tag; approval to tag and push | git archive v1.0 plus test summary and SHA256SUMS | 30 min machine |
| §68 | CapAuth_PhaseII_Experimental_Evidence.zip | Not started | No zip; no v1.0 run. | v1.0 run; D17 | Package manifests, tables, bench, figures, scripts with checksums | 30 min machine |
| §69 | CapAuth_PhaseII_Research_Evidence.zip | Not started | No zip; inputs exist. | - | Refresh stale files; package without papers/ PDFs | 30 min machine |
| §70 | CapAuth_PhaseII_IEEE_Overleaf_Project.zip, compiled with PDF | Not started | No zip; overleaf/README gives the command; no pdflatex. | No TeX (D12); team text | Build the zip; compile on Overleaf | 15 min machine plus human |
| §71 | CapAuth_PhaseIII_Presentation_Materials.zip incl. why it is a crypto project | Partial | qa_evidence.md (18 questions), demo_runbook.md, figure_list.md; no slides, viva pack or zip; no explicit crypto-relevance question (Q6 closest). | Human-only: slides, rehearsal | Add a crypto-relevance question; zip after slides | 30 min machine plus 1 day human |
| §72 | CapAuth_Complete_PhaseII_Handover.zip with MASTER_HANDOVER.md | Not started | No MASTER_HANDOVER.md; session_handover.md stale. | v1.0 release first | Write after the tag; package | 2 h machine |

### Critic additions §73 (final checklist; input cut off)

| Section | Requirement | Status | Evidence | Blocker | Next step | Effort |
|---|---|---|---|---|---|---|
| §73 Research | Relevant literature reviewed | Partial | full_text_read yes 32, partial 10, no 28 of 70; SAGA unchecked. | Partly human-only (B4) | R5-01 plus library access | 3-5 h machine plus 2-3 h human |
| §73 Research | Core professor-requested references included | Done | Bib entries and notes for Macaroons, Biscuit, UCAN, RFC 8693, RFC 9449, SPIFFE, CaMeL, Progent, IsolateGPT, AgentDojo, InjecAgent. | - | None | - |
| §73 Research | Literature comparison cells source-verified | Partial | 20 spot checks confirmed; 15 abstract-only and 3 metadata-only rows carry "No" cells. | - | Relabel as "Not described (abstract only)" | 30 min machine |
| §73 Research | Research gap reflects closest work | Partial | RESEARCH_GAP G1-G3 with AAT -02 caveat; R5-01 pending. | - | Run R5-01 | 2 h machine |
| §73 Research | Novelty claims defensible | Blocked | D19 blank; AdM theorem UNVERIFIED (B4); F3 no gain over Ed25519. | Human decision D19; AdM reading | Team answers D19 after the AdM reading | hours human |
| §73 Implementation | Trusted policy controls root scope | Done | runtime.py:34-36. | - | None | - |
| §73 Implementation | Delegation cannot expand permissions | Done | A10 E_WIDEN in all C4 modes; P1/P2; test_agent.py:112, :119. | - | None | - |
| §73 Implementation | Crypto correct within stated assumptions | Done | F1-F20 no must-fix; independent vectors; G1.ok 145 passed, 2 skipped; S8 UNVERIFIED assumption stated. | - | None | - |
| §73 Implementation | PoP accurately characterised | Done | cryptographic_design.md §6; no "DPoP" naming; matrix item 11. | - | None | - |
| §73 Implementation | Authorization failures fail closed | Partial | E_INTERNAL on exceptions; E_REVOCATION_STALE. Open: F1, F6, missing-policy-file test (A7); in README. | Freeze (fixes after v1.0) | Hardening branch (R8-03) | 1-2 days |

## 4. What is left, in order

Ordered by how much each step unblocks. "Who": Claude now / Claude after a decision / team only / needs power or install.

1. **Run `make all` at d70c65d** (the user asked for it; power condition met at 15:12: AC power, powermode 2). Then check manifest `problems []` and `git_dirty false`, keep the pytest summary next to the run folder, and diff the replay and stats tables against run 1310 (ignoring timing) and e3_sizes.csv against the expected sizes. Who: Claude now. Effort: about 30-45 min machine. Unblocks: release-commit E3-E5, figures, R5-05, the tag, every post-v1.0 branch, packaging.
2. **Team records its decisions in research_phase2/DECISIONS.md**: the 4 Dec answers (D02, D03, D04, D06, D07, D09, D10, D18) plus D05 (apply tests), D13 (PaperOrchestra), D14 (verdict rules), D16 (test-split disclosure), D17 (storage), D19 (claim-1 framing), D20 (diagrams). Who: team only. Effort: about 1 h. Unblocks: tests, benchmark, framing, figures, storage, matrix updates.
3. **Tag v1.0 and push the tag** after step 1 checks out. Who: Claude after a decision (the user's explicit OK to tag and push). Effort: minutes.
4. **Get the missing human-only sources**: current course brief and rubric (B1, D01), the professor's written feedback, the submitted Phase I PDF and source (B6), the AdM 2004 / 2017 and other HTTP-403 papers (B4), 13_MASTER_HANDOVER.md and CapAuth_Complete_Technical_Handover.zip from Het, and whether any Codex exports exist. Who: team only. Effort: minutes each, 2-3 h for the papers.
5. **Refresh stale records to d70c65d / v1.0**: PROJECT_STATUS.md, research_phase2/README.md, session_handover.md, the feedback-matrix header and items 6, 7, 9, 12, contradictions C30 onward, run_index.csv and source_inventory.csv (four 4 Dec runs), task_registry.csv (R3-02 to R3-05), execution record per round, test_plan.md note on the 657/4 figure, release_verification_v1.0.md, UPLOAD_MANIFEST.md, CHANGELOG.md. Correcting the CONTRIBUTIONS.md 4 Dec row needs the user's OK to commit. Who: Claude now. Effort: about 3 h.
6. **Round 5 synthesis R5-01 to R5-04** (G1 targeted search, survey pack, delta table, design-artefact evidence, Phase I fix checklist). Who: Claude now. Effort: about 6 h.
7. **Missing workspace files**: research_brief.md, outline_reconciled.json, reconciliation_summary.md, cross_verification_report.json. Who: Claude now (outline reconciliation is best after R5-01). Effort: 2-3 h.
8. **Small analysis notes**: 4-way outcome table per condition, effect sizes and a zero-is-not-zero note, per-case extra attempts, online-dependency note for delegation, consent-workflow contrast note, free-form provenance limitation note, crypto-relevance Q&A question, relabel abstract-only matrix cells, matrix status labels and exact feedback wording. Who: Claude now. Effort: about 4-5 h.
9. **Read in full the arXiv-accessible papers** (zhong2025rtbas, wang2026agentspec, kim2025pfi, wang2025agentarmor, beurerkellner2025designpatterns, MiniScope, Agentic JWT, Capability Gates, ClawGuard) and replace fetch-tool paraphrases. Who: Claude now; the 403 papers are team only. Effort: 3-5 h machine.
10. **Re-point to the v1.0 run (R5-05)**: number sheet, experimental_log.md, provenance.json, v1.0 figures. Who: Claude after step 1. Effort: about 1 h.
11. **Archive the three pinned runs and the v1.0 run to team storage** (about 89 MB with sandbox). Who: team only (D17), after step 1. Effort: 20 min.
12. **Apply the 22 proposed tests plus A1, A2, A4 and missing-policy-file tests** as a tests-only commit (src_hash unchanged). Who: Claude after a decision (D05) and after the tag. Effort: 1-2 h.
13. **Post-v1.0 branches, test first, each independently reviewed**: hardening plan R8-03, then broker-only fixes F1 (broker half), F6, F3 without re-record; F1 (adapter half), F4, F5, F11 with a re-record (about 2.2 h model time); C3+ and macaroon-on-LLM-traffic controls; step-up (with its five properties, simulated-approver label and both metrics). Who: Claude after a decision (tag first; re-record approval). Effort: 3-5 days total.
14. **AgentDojo LLM-free ground-truth replay** in its own worktree and venv: pin agentdojo, write and hash policies and the pre-registration before any run, adaptation log, separate manifest, label check. Who: needs install (D10) and team-written P_prompt policies. Effort: 0.5-1.5 days.
15. **Team writes the report** on Overleaf, sets the preamble, confirms the section list, compiles and checks each page; builds slides and rehearses the demo on AC power. Who: team only. Effort: days.
16. **After the team draft**: claim audit R8-01 and claim_evidence_report.json, Review 3 (structure, citations, presentation), refinement worklog, final unresolved-feedback review, check_paper.py; then the six release zips with SHA256SUMS and MASTER_HANDOVER.md. Who: Claude after the draft and the tag. Effort: about 6-8 h.

## 5. Not permitted, and why

| Requirement or work | Status here | Rule |
|---|---|---|
| §6 Human-authored manuscript assembly | Not permitted | CLAUDE.md: "Do not write report text." Course rule as quoted in the audit: "No AI Generated content". |
| §9 item 1: no AI-generated report content (the remaining work is the team writing the report) | Not permitted | CLAUDE.md: "Do not write report text." |
| §9 item 8: rewrite garbled sentences, one voice, fix Table II row 1 and Eq. 5 | Not permitted | CLAUDE.md: "Do not write report text." |

Rules that limit how other rows can be finished (those rows keep their audit status):

| Work | Rule |
|---|---|
| Recomputing numbers from the raw test-split recordings (Agent 09) | CLAUDE.md: "Never read, print or tune on test-split files." Only `make all` itself recomputes from them. |
| Editing docs/PRD.md or docs/SPEC.md for step-up, C3+ or wording fixes | CLAUDE.md: "Do not edit `docs/PRD.md` or `docs/SPEC.md` without being asked. Propose changes instead." |
| Installing the official PaperOrchestra CLI | It sends every input to Gemini or OpenAI; the prompt rule quoted by a12: "Do not ... expose project data to external APIs". D13 is open. |
| Adding agentdojo | CLAUDE.md: "Do not add a new dependency without updating `pyproject.toml` and saying why." Allowed once D10 is answered. |
| Committing tests, tagging v1.0, pushing | Prompt §65: "push only with authorization"; R4-02 needs approval (D05). |
| Filling human spot checks or approvals | Prompt §43: no fabricated spot-check approvals; §21: "do not fabricate human approval". |
| Calling the LLM outside record, live and the demo's Live step | CLAUDE.md: "`make all` must reproduce every table and figure from the archived recordings without calling the model." |
| Drawing report diagrams | orchestration_plan.md rule that agents never draw report diagrams; open as D20. |

---

What this check did not do: it did not run `make all`, re-run tests or re-verify the audit's evidence beyond the power state, the results folder list, the tag list and the git status. Rows lost to input truncation are not counted.
