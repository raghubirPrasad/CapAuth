> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Session handover: how to continue from research_phase2 (written 4 Dec 2026)

For a future Claude session or a team member picking up the Phase II research orchestration. Updated by r05-revise after the Round 2 independent review (`review_rounds/round2_review.md`; outcomes in `review_rounds/round2_resolution.md`).

## 1. Start of session (in order)

1. Read `CLAUDE.md`. Check that ponytail is active (`/ponytail`, `/ponytail-review` etc. available). Do not write or edit code until it is.
2. Read `research_phase2/README.md`, then `PROJECT_STATUS.md`, then `DECISIONS.md` (D01-D20; D18-D20 were added after the Round 2 review), then `11_agent_worklogs/review_rounds/round2_resolution.md`. Look for filled "Team answer" lines. An unanswered decision blocks every task that depends on it.
3. Open `11_agent_worklogs/task_registry.csv`. A task is ready when its `status` is `pending`, every id in `depends_on` is `done`, and, if `needs_human` is `yes`, a team member asked for it in their own message.
4. Re-check the state before trusting any number here. Run from the repo root:
   ```
   git rev-parse --short HEAD; git tag -l; git status --short
   .venv/bin/python -c "from capauth.eval import record, gates; print(record.CODE_SHA[:12], gates.src_hash()[:12])"
   ls gates/; df -h . | tail -1
   ```
   Expected on 4 Dec: HEAD `83c58b1`; only tag `prerun-freeze`; only `research_phase2/` untracked; `CODE_SHA dd4828b58c8d`, `src fc7aca2a64b9`; G1-G5 present (earned on `2ff5bd7`); about 36 GiB free.
   - If `CODE_SHA` differs from `dd4828b58c8d`, the pinned recordings no longer load and `make all` will fail. Stop and tell the team (DECISIONS D03).
   - If `src` differs, `capauth/` or `config.yaml` changed; find out by whom and why before quoting any result.

## 2. Rules that bind every task

- Write only the files the task names. Never edit `docs/PRD.md` or `docs/SPEC.md` unasked; write proposals in `research_phase2/07_proposals/`.
- Never call the model. `make all`, `capauth gate`, `capauth replay`, `stats`, `figures` and `bench` do not; `make record`, `make live`, `capauth record/live` and the demo's Live step do.
- Never read or print test-split corpus files (`capauth/eval/corpus/tasks/test/…`) or raw test recordings, and never parse test-split JSONL at all (the test recording, `live/live.jsonl`, or via `record.load()`/`live.load()`), not even for numeric fields. Use `results/<run>/tables/*.csv`, `bench/*.csv` and manifests. Three earlier accesses (a02b, a07, r03) are recorded in DECISIONS D16.
- No installs. No `git add/commit/tag/push` unless a team member asks for it in their own message.
- Every Markdown file starts with the internal-notes line used at the top of this file. Notes, tables and pointers only; never report prose, slide text or report diagrams. Nothing here is pasted or `\input` into the report (D20): describe C3 as a "tool-level scope-string bearer", give the "new vs OAuth" answer in two layers (core OAuth vs AAT -02), report crafted and LLM numbers separately, never pooled.
- Every claim needs a pointer (file:line, results/<run>/<file>, paper page or section, RFC section). Mark anything not checked as UNVERIFIED.
- Write a worklog to `11_agent_worklogs/agent_outputs/<agent-key>.md` covering: task, inputs, files read/written, commands, findings with evidence, uncertainty, recommendations, dependencies, status.
- After finishing, update the task's row in `task_registry.csv` (status `done`/`partial`/`blocked`) only if your task assigns you that file; otherwise report the change in your worklog.

## 3. Traps already found

| Trap | What happens | Pointer |
|---|---|---|
| Editing `capauth/agent/`, `tools/`, `policy.py`, `eval/llm.py`, `eval/sandbox.py` or fixtures | all pinned recordings and the live log are dropped; `make all` stops | `capauth/eval/record.py:41-54`; `live.py:51-58` |
| Adding crafted or protocol cases in `eval/gen_crafted.py` | C1 judge preflight stops replay; filling it calls the model and rewrites the pinned recording's manifest | `eval/replay.py:150-156`; `record.py:80` |
| Untracked files anywhere in the repo | new manifests record `git_dirty: true` | `eval/manifest.py:53` |
| `capauth gate n` | refuses if `capauth/`, `tests/` or `config.yaml` is uncommitted; then **deletes every `gates/G*.ok` before re-earning**; G3 serves the adapter on port 8701 (fails if the demo's bypass step or another adapter holds it); G5 needs `gates/spotcheck_dev.csv` to match exactly; writes 3 dev replay folders (≈ 270 MB). Pre-check: demo stopped, `lsof -i :8701` empty, AC power. Rollback: `git checkout -- gates/` | `eval/gates.py:72-73, 115-126`; `spotcheck.py:62-70`; `demo/bypass.py:58, 71` |
| `results/` | gitignored; exists on this machine only | `.gitignore` l.15 |
| `CAPAUTH_PROPERTY_EXAMPLES` set in the shell | property tests silently shrink | `tests/property/test_decisions.py:22` |
| Benchmarks | need AC power and Low Power Mode off; manifests record the power mode | Makefile `bench` comment; `manifest.py` |
| AgentCap | cite v2 (3 Dec 2026); v1 numbers changed | a02b `paper_notes/suresh2026agentcap.md` |

## 4. Where things are

- Status and limits: `PROJECT_STATUS.md`, `LIMITATIONS.md`.
- Decisions with options and recommendations: `DECISIONS.md` (D01-D20). The engineering log is the separate `docs/DECISIONS.md` (items 1-52).
- Plan: `11_agent_worklogs/orchestration_plan.md`. Registry: `task_registry.csv`.
- Round 1 agent worklogs: `11_agent_worklogs/agent_outputs/a*.md`. Each lists its blockers and human decisions; the consolidated view is in DECISIONS.md.
- Scratch from earlier rounds (outside the repo, may be wiped): `<scratchpad>/phase2/`.

## 5. If the team has not answered DECISIONS yet

- R3-02 to R3-05 and R5-02 to R5-04 need no decision and write only inside `research_phase2/`, but they are **not on the freeze path** (plan, r05 revision). Before the tag, the only work is R3-01, R4-03, R4-04 (incl. a `/ponytail-review` of `b2ddac6`), R4-05 and R4-06, plus R4-02 if the tests are already approved.
- Do not start any R4 item; each needs a team member's explicit go.
- The team's own report, slides and rehearsal (plan rows T-01 to T-03) need names and time; agents only supply evidence.
- Remind the team that D01 (presentation date) decides whether any optional R7 item is possible at all.
