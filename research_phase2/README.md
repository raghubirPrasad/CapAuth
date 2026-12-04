> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# research_phase2/

**What this is.** Internal research notes, audits and plans for CapAuth's Phase II report and Phase III presentation (BITS F463). They were produced by an AI-assisted orchestration starting 4 Dec 2026. Agents read the repo, ran the tests and wrote notes; they changed no code, SPEC, PRD, results or gates.

**What it is not.** It is not report text, slide text or report diagrams. The course forbids AI-generated report content, so the team writes the report from these notes and checks every pointer itself.

**Git status.** Untracked. This makes new run manifests record `git_dirty: true`; whether to exclude or commit the folder is decision D07 in `DECISIONS.md`.

## Start here

1. `PROJECT_STATUS.md`: what exists and is verified, open findings by severity, blockers.
2. `DECISIONS.md`: 20 team decisions with options and recommendations (D01-D08 are urgent; D18-D20 were added after the Round 2 review, see `11_agent_worklogs/review_rounds/round2_resolution.md`).
3. `LIMITATIONS.md`: known limitations with evidence.
4. `11_agent_worklogs/orchestration_plan.md` and `task_registry.csv`: what happens next and in what order.
5. `11_agent_worklogs/session_handover.md`: how a new session continues.

## Folder map

| Folder | Contents | Agent(s) | State |
|---|---|---|---|
| `00_context/` | course requirements (previous offering), Phase I reconstruction, contradictions C01-C29, source inventory | a01 | done; course facts for the current offering UNVERIFIED |
| `01_literature/` | paper notes (standards, agent defenses, chameleon-hash crypto), three `.bib` files, matrices, closest-work comparison, Phase I reference classification; `papers/` holds downloaded sources (PDFs are gitignored by `*.pdf`) | a02a, a02b, a02c | done; AdM 2004 and some classics not readable (UNVERIFIED) |
| `02_architecture/` | system architecture, threat model, security invariants, cryptographic design | a03, a05 | done |
| `03_mathematics/` | formulation, notation glossary, 83-row equation-to-code map, `equation_reference.tex` (pandoc-parsed, not compiled) | a10 | done |
| `04_testing/` | test plan, conformance matrix, gate provenance, full-suite log at 83c58b1 (the junit XML is kept locally, not published: it holds the hostname and home paths), security and crypto findings | a03, a05, a06 | done |
| `05_experiments/` | run index of all 16 results folders, historical vs current, metric definitions, coverage | a08 | done |
| `06_standard_benchmarks/` | AgentDojo/InjecAgent versions, subset design, runtime estimates | a07 | design only; nothing run |
| `07_proposals/` | reserved: SPEC/PRD patch and test proposals (plan R3-02, R3-03) | — | not created yet |
| `08_paper_orchestra/` | PaperOrchestra analysis and schemas; future deterministic checks (plan R6-01) | a12 | analysis done |
| `09_paper/` | Phase I style reference; future fix checklist, limitations map, consistency report | a12 | partial |
| `10_presentation/` | reserved: Q&A evidence sheet (plan R3-04) | — | not created yet |
| `11_agent_worklogs/` | per-agent worklogs, plan, registry, handover | all | current |

## Verified vs pending (as of 4 Dec 2026)

Verified (with evidence in the files above):
- Full suite at HEAD `83c58b1`: 1110 passed, 2 skipped (a06).
- HEAD code reproduces the latest `make all` run `results/20261129-1310-e6b0d11` (`src fc7aca2a`, `problems: []`). Pinned recordings load under the current recording hash `dd4828b5` (a08; r03).
- No High or must-fix security or crypto defect (a03, a05). The chameleon hash matches SPEC §6.4 and [1] §3.2.1 (a03, a10).
- Root scope comes from the team-written policy, never the model (professor item 5) (a01, a05, a10).
- All historical gate and size claims re-confirmed (a08).

Pending or unverified:
- No `v1.0` tag. Gates certify `2ff5bd7`, not HEAD.
- Course brief for this offering (deadline, page limit, presentation date).
- Standard benchmark not run (design only).
- AdM 2004 security theorem not read.
- SPEC/PRD wording fixes proposed, not applied.
- Team answers to `DECISIONS.md`. Contribution statement and owners.

## Conventions

- First line of every Markdown file: the internal-notes line above.
- Evidence pointers: `file:line`, `results/<run>/<file>`, paper page or section, RFC section. Unchecked items are marked UNVERIFIED.
- No test-split corpus text and no raw test recordings appear anywhere in this folder. Only aggregate tables and manifests were used.
