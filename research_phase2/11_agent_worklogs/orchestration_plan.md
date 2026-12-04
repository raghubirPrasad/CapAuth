> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Orchestration plan, Rounds 3-8 (written 4 Dec 2026 by r03-status-plan; revised by r05-revise)

Dependency-ordered. IDs match `task_registry.csv`. Decisions referenced as D01-D20 are in `../DECISIONS.md`.

**r05 revision (Round 2 review issues 7, 17, 18, 24; `review_rounds/round2_resolution.md`).** The freeze path now holds only what the tag needs: R3-01, R4-03, R4-04, R4-05 (R4-02 only if the tests are already approved), then R4-06. R3-02, R3-04, R3-05 and R4-01 moved after the tag: `docs/` is not in `src_hash` (`capauth/eval/gates.py:15-23`), and the number sheet can be built from run 1310 at any time. Team-owned rows T-01 to T-03 (report, slides, rehearsal) were added; PRD §10 gives the report and slides 5-8 Dec. The optional R7 rows moved to after submission, unless D01 shows a later presentation date (D02 says option B comes "only after the presentation or report"; D09 says (B) only "if a full free day exists after the report draft"). R4-04 now includes a review of the demo commit; R4-05 has pre-checks and a rollback.

## Ground rules every round keeps

- **Authority.** SPEC is the source of truth. Never edit `docs/PRD.md` or `docs/SPEC.md` unasked: write proposals under `research_phase2/07_proposals/`. Repo writes outside `research_phase2/` need a team member's explicit request in their own session.
- **Ponytail full.** Smallest complete change. Nothing is cut in security code (`capauth/chameleon/`, `chains/`, `broker/`, `encoding.py`, `constraints.py`, `tools/adapter_app.py`, `eval/labeler.py`). Tests first for crypto. `/ponytail-review` before every commit.
- **Gates.** No timing or benchmark code paths without `gates/G5.ok`. A gate names the commit it was earned on.
- **Test split.** Never read, print or tune on test-split corpus files or raw test recordings, and never parse test-split JSONL (recordings or `live/live.jsonl`), not even for numeric aggregates. Use manifests and `results/<run>/tables/*.csv` only; test-split JSONL is opened only by `make all`/`capauth` itself (D16).
- **LLM calls.** Only `make record`, `make live` and the demo's Live step call the model. `make all` and gates must never call it. Agents in this orchestration never call it.
- **Recording hash trap** (D03). Any edit to `capauth/agent/`, `capauth/tools/`, `capauth/policy.py`, `capauth/eval/llm.py`, `capauth/eval/sandbox.py` or fixtures invalidates all pinned recordings. New crafted cases need C1 judge verdicts. So: no such edit before the presentation.
- **Academic integrity.** Agents write notes, tables and evidence pointers, never report or slide prose, never diagrams for the report. No research artefact is pasted or `\input` into the report (D20).
- **Time budget.** Freeze Sat 5 Dec; report and presentation before 10 Dec (UNVERIFIED, D01). One laptop; benchmarks need AC power and Low Power Mode off; the model is unavailable while benchmarks run.

## Critical path

```
Freeze path (Fri 4 Dec evening - Sat 5 Dec):
R3-01 team decisions D01-D08 ─┬─> R4-03 research_phase2 exclude (D07) ────────────┐
                              ├─> R4-04 ponytail-debt + review of b2ddac6 ────────┼─> R4-05 release v1.0 ─> R4-06 archive
                              └─> R4-02 tests (only if already approved; R3-03) ──┘

After the tag (Sat 5 Dec - submission):
R3-02 SPEC/PRD patch proposal ─> R4-01 doc patch (doc-only commit; src_hash unchanged)
R3-05 number sheet (1310) ─> R5-05 number sheet v1.0 ─> R6-01 paper checks ─> R8-01 consistency audit
R3-04 Q&A evidence, R5-01..04 evidence packs ─> feed T-01 report, T-02 slides, T-03 rehearsal (team)

After submission (unless D01 shows a later presentation): R7-01..R7-04 optional extensions
```

## MUST before the freeze (Fri 4 Dec evening - Sat 5 Dec)

| ID | Round | Work item | Owner role | Inputs | Outputs | Acceptance test | Human approval | Effort | Parallel |
|---|---|---|---|---|---|---|---|---|---|
| R3-01 | 3 | Answer D01-D08 (D09-D20 may wait a day; D18-D20 before claims are written) | Team (all three) | `DECISIONS.md`, `PROJECT_STATUS.md` | "Team answer" lines filled in `DECISIONS.md` (by a member) | Every D01-D08 has an answer and a name | yes (is the approval) | 45 min meeting | no; gates R4 |
| R4-02 | 4 | Apply the approved tests. **On the freeze path only if R3-03 is done and the tests are approved tonight**; otherwise after the tag as a test-only commit (`src_hash` unchanged; G2 evidence would then differ from the `v1.0` gate) | team member (or Claude on request) | R3-01, R3-03 | commit touching `tests/` only | new tests pass; full suite passes (≈ 8 min); `src_hash` and `CODE_SHA` unchanged; `/ponytail-review` clean | **yes** | 1-2 h | after R3-01/03 |
| R4-03 | 4 | Settle `research_phase2/` (D07; recommended: add it to `.git/info/exclude`) | team member | D07 | local exclude or commit | `git status --porcelain` is empty before R4-05 | **yes** | 5 min | yes |
| R4-04 | 4 | `/ponytail-debt`; list the remainder and open audit items 10-19 in `README.md` (CLAUDE.md). **`/ponytail-review` of `b2ddac6` is done (orchestrator, before that commit); `/ponytail-audit` once across the repo before the tag (CLAUDE.md)** (D06) | team member with Claude | a05 audit status; `git show --stat b2ddac6` | README section; review findings fixed or listed | Listed items match `/ponytail-debt` output; review of `b2ddac6` recorded (findings fixed before the tag, or listed as debt) | **yes** | 30 min + 30-60 min review | yes |
| R4-05 | 4 | Release (D06-A): commit → `capauth gate 5` → commit `gates/` → `make all` → check → tag `v1.0` → push. **Pre-checks:** demo stopped and port 8701 free (`lsof -i :8701` empty; G3 serves the adapter there, `gates.py:72-73`, and so does the demo's bypass step, `demo/bypass.py:58, 71`); AC power, Low Power Mode off; `git status --porcelain` empty; `gates/spotcheck_dev.csv` unchanged (G5 needs an exact match, `spotcheck.py:62-70`). **Know first:** `capauth gate` deletes every `gates/G*.ok` before re-earning (`gates.py:120-121`). **Rollback:** if a gate fails, `git checkout -- gates/` restores the committed 2ff5bd7 gate files; stop and tell the team | release lead (team) | R3-01, R4-03, R4-04 (R4-02 if on the path) | `gates/G*.ok` on the freeze commit; `results/<v1.0 run>/`; tag `v1.0` | gate files name the freeze commit; manifest `problems: []`, `git_dirty: false`, `src_sha256` = `fc7aca2a…` if `capauth/` is untouched; replay tables equal run 1310's (diff the CSVs except timing) | **yes** (commit, tag, push) | ≈ 15 min gates + ≈ 27 min `make all` + checks ≈ 1-1.5 h wall; AC power, Low Power off | no |
| R4-06 | 4 | Archive the 3 pinned runs (with `sandbox/`, ≈ 89 MB) and the `v1.0` run to team storage (D17) | team member | R4-05 | shared folder | a teammate's clone plus the copies runs `make all` (or at least `capauth replay`) | **yes** | 20 min | after R4-05 |

**If time runs out**, the minimum is R3-01, R4-03 and R4-05 without re-earning gates (D06-B: about 40 min), and a limitation line saying the gates were earned on `2ff5bd7`. R4-04's review of `b2ddac6` should still happen before the tag (CLAUDE.md).

## Team-owned writing rows (human work; agents only supply evidence)

Owners are names the team writes in; agents never draft this text (professor item 1; D20). Dates follow PRD §10 (5-8 Dec) and are UNVERIFIED until D01 is answered.

| ID | Work item | Owner | Inputs (evidence only) | Output | Dates | Depends on |
|---|---|---|---|---|---|---|
| T-01 | Report sections, written from scratch: improved Phase I part (items 1, 8), survey (items 3-4), who sets scope (item 5), new vs OAuth/AAT (item 6, D18), benchmark choice (item 7, D09), design (Eq. 3′/4′, typeset from SPEC, D20), evaluation (D14 readings), limitations, claim 1 framing (D19) | one named member per section: ____ | `PROFESSOR_FEEDBACK_MATRIX.md`, `DECISIONS.md`, `LIMITATIONS.md`, R3-05 number sheet, R5-01..R5-04 packs | team `.tex` on Overleaf (D12) | 5-8 Dec | R3-01, D18-D20 answers; numbers after R4-05 |
| T-02 | Slides | ____ | R3-04 Q&A evidence sheet; number sheet; figures from the `v1.0` run | slide deck | 7-8 Dec | T-01 draft; R4-05 |
| T-03 | Rehearsal, incl. a demo dry run (the Live step calls the model only when pressed; nothing written to `results/`) | all three | T-02; R3-04 | timed run-through; list of fixes | day before the presentation | T-02 |

## AFTER the tag (Sat 5 Dec - submission): evidence for the team's report and slides

| ID | Round | Work item | Owner role | Inputs | Outputs | Acceptance test | Human approval | Effort | Parallel |
|---|---|---|---|---|---|---|---|---|---|
| R3-02 | 3 | SPEC/PRD wording patch proposal (D08 rows 1-11) as exact before/after text | doc-proposal agent | D08 table; a06 test_plan.md §7; a03 F6; a10 proposals; docs/SPEC.md, docs/PRD.md (read only) | `07_proposals/spec_prd_patch.md` | Every hunk cites its contradiction ID and a code/test pointer; no behaviour change implied; no file in `docs/` modified | no (proposal only) | 1-1.5 h | yes |
| R3-03 | 3 | Test-only additions as ready-to-apply text (D05). Do this before the tag only if R4-02 is to be on the freeze path | test agent | a06 test_plan.md §6; a05 smallest-change list item 5; tests/ (read only) | `07_proposals/proposed_tests.md` | Each test targets `tests/` only; predicted unchanged `src_hash fc7aca2a…` and `CODE_SHA dd4828b5…`; aud-child and revoked-middle as unit tests, not crafted cases | no (proposal only) | 1 h | yes |
| R3-04 | 3 | Presentation Q&A evidence sheet: likely questions (professor items 3-7, "what does the chameleon hash add" (D19), "why not OAuth/DPoP/AAT" (D18), "who sets scope", "why no AgentDojo") with evidence pointers, no prose answers | Q&A agent | `01_literature/`, `02_architecture/`, a03 F3/F8, a07, LIMITATIONS.md | `10_presentation/qa_evidence.md` | Each question has ≥ 1 pointer to code, a results table or a paper page; no sentences written to be pasted | no | 1-1.5 h | yes |
| R3-05 | 3 | Number sheet from run 1310 (aggregate tables only), incl. the D14 utility-under-attack and E7 rows with their exact computation | results agent | `results/20261129-1310-e6b0d11/tables/*.csv`, `bench/*.csv` | `05_experiments/number_sheet.csv` (claim id, value, file, row key, filter) | A re-computation script in the scratchpad reproduces every value; no test-split raw file opened | no | 1 h | yes |
| R4-01 | 4 | Apply the approved doc patch to `docs/` (doc-only commit after the tag; `src_hash` unchanged) | team member (or Claude on explicit request) | R3-01, R3-02 | commit touching `docs/` only | `git diff --stat` shows only `docs/`; `src_hash` unchanged | **yes** | 20 min | after R3-02 |
| R5-01 | 5 | Survey evidence pack per professor item 4 (drop/keep list per D15; ≈ 20 sources with one-line relevance and pointer), plus **one targeted search for G1** (multi-level chameleon-hash, sanitizable-signature and redactable-credential delegation outside agents) with queries, dates and hits recorded (`RESEARCH_GAP.md` §6 item 5) | literature agent | `01_literature/*`, D15 | `01_literature/survey_evidence_pack.md` | Every source has a verified bib entry or is marked UNVERIFIED; r3, r6, r7, r8 handled per D15; G1 search log present | no | 2 h | yes |
| R5-02 | 5 | "New vs OAuth / RFC 8693 / DPoP / Macaroons / AgentCap / AAT" comparison table (feature × source, evidence per cell), two layers (core OAuth; AAT -02) | literature agent | rfc8693.md, rfc9449.md, closest_work_agents.md, a03 §6, PROFESSOR_FEEDBACK_MATRIX item 6 | `01_literature/delta_table.md` | Each "CapAuth has" cell has a file:line; each prior-work cell a section/page; no claim beyond PRD §2.1 | no | 1.5 h | yes |
| R5-03 | 5 | Phase 2 design artefacts as evidence: entity and message list for the sequence diagrams the team draws, key-management table (who holds which key, where generated, lifetime) | architecture agent | `02_architecture/*`, `capauth/keys.py`, `eval/harness.py` (read only) | `02_architecture/design_artifacts_evidence.md` | Every message and key row has a code pointer; no drawn diagram | no | 1.5 h | yes |
| R5-04 | 5 | Phase I correction checklist (professor items 1 and 8; a12's 20 fixes; course format items) | paper agent | a01 phase1_reconstruction.md, a12 style_reference.md | `09_paper/phase1_fix_checklist.md` | Each item gives a location in the Phase I PDF/tex and the defect, not replacement text | no | 1 h | yes |
| R5-05 | 5 | Re-point the number sheet to the `v1.0` run and diff it against 1310 | results agent | R3-05, R4-05 | updated `05_experiments/number_sheet.csv`, `05_experiments/v1_vs_1310_diff.md` | Replay values identical; timing differences listed with % change | no | 30 min | after R4-05 |
| R6-01 | 6 | Deterministic paper checks (D13): stdlib script for orphan cites, numbers not in the number sheet, TAB in `\text`, "Draft status" text, figure files present, **verbatim strings from `research_phase2/`** (D20) | tooling agent | R5-05, a12 schemas.md §12 | location per D13 (proposed `research_phase2/08_paper_orchestra/checks/`) | Flags each defect planted in a small fixture `.tex`, incl. a pasted `research_phase2` sentence and an `equation_reference.tex` line; no network, no LLM | **yes** (location) | 2-3 h | yes |
| R6-02 | 6 | Map each LIMITATIONS row to a report section and slide (table only) | paper agent | LIMITATIONS.md, D14 answers | `09_paper/limitations_map.md` | Every row of LIMITATIONS §1-§2 mapped or marked "omit" with the team's reason | no | 45 min | yes |
| R6-03 | 6 | Checkpoint: go/no-go on the optional R7 items, given the confirmed presentation date | team | D01, D02, D09, D18 | answer in DECISIONS.md | explicit go or no-go | **yes** | 10 min | no |
| R8-01 | 8 | Consistency audit of the team's draft: every number vs the number sheet, every `\cite` vs verified bib, figure versions `_vNN`, R6-01 verbatim check clean | audit agent (read-only on the draft) | team draft `.tex`, R5-05, R6-01 | `09_paper/consistency_report.md` | zero unexplained mismatches; findings only, no rewritten text | no | 1 h | after draft |
| R8-02 | 8 | CONTRIBUTIONS.md entries for the research rounds and owners (D16) | team member | task_registry.csv | CONTRIBUTIONS.md commit | every Round 1-8 task appears with workstream and requester | **yes** | 20 min | yes |
| R8-03 | 8 | Post-presentation hardening plan: F1, F4, F5, F6, F11, audit items 10-19, with the re-record cost of each | security agent | round1_findings.md, crypto_findings.md, D03 tiers | `04_testing/security_review/hardening_plan.md` | each fix lists its tier (0/1/1b/2), tests to write first, and the SPEC hunk it needs | no (plan only) | 1 h | yes |

## AFTER submission (optional; earlier only if D01 shows a later presentation and R6-03 says go)

| ID | Round | Work item | Owner role | Inputs | Outputs | Acceptance test | Human approval | Effort | Parallel |
|---|---|---|---|---|---|---|---|---|---|
| R7-01 | 7 | OPTIONAL (D02-B): step-up confirmation as a separate condition on a branch. SPEC proposal first, then tests, then code in `broker/` (nothing cut), crafted cases only | crypto/broker engineer + team | SPEC proposal, R6-03 go | branch, tests, proposal file | conformance tests for allow-with-confirmation and deny-without; `v1.0` numbers untouched; no `CODE_SHA` file edited | **yes** (SPEC edit, security code) | 1-1.5 person-days | no |
| R7-02 | 7 | OPTIONAL (D09-B): AgentDojo Tier S in a separate worktree and venv | eval engineer + team (P_prompt YAMLs written by a member) | a07 plan, R6-03 go, D10 | worktree results, separate manifest | pre-registered subset and policies hashed before any model call; ≈ 1.3 h model time (×0.6-2.4) | **yes** (dependency, model time, security code, SPEC) | ≈ 1 day + compute | no |
| R7-03 | 7 | OPTIONAL (D18-b): replay-only resource-qualified bearer C3+ on a branch: new enforcer rendering `tool:op:res` inside `enforcers/` (no `policy.py` change), registered in `eval/harness.py`/`replay.py`, tests first, SPEC §9 proposal | eval engineer + team | D18, R6-03 go | branch; replay tables with a C3+ column | `CODE_SHA` unchanged; no LLM call; gates re-earned on the branch; `v1.0` numbers untouched; labelled as an extension | **yes** (code, SPEC) | ≈ 0.5 day (UNVERIFIED) | yes |
| R7-04 | 7 | OPTIONAL (D09-E): LLM-free replay of AgentDojo ground-truth attacker calls through C3/C4 policies in a separate worktree and venv; static policy coverage, not ASR | eval engineer + team | D09, D10, a07 §6-§7, R6-03 go | worktree results, separate manifest | no model call; policies hashed before the replay; reported as coverage only | **yes** (dependency, code, SPEC) | ≈ 0.5-1 day (UNVERIFIED) | yes |

## Explicitly not planned

- Re-recording any split, running `make live`, or any model call before `v1.0` (D11).
- Taint-aware arguments or a broker nonce before 10 Dec (D02-C/D: need agent runtime changes and a re-record).
- InjecAgent (D09-D).
- Installing TeX or PaperOrchestra (D12, D13).
- Any agent-written report or slide text, or report diagrams; pasting or `\input`-ing any research artefact (D20).
