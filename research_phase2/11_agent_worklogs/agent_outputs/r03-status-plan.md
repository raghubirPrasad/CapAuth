> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: r03-status-plan (Round 2, 4 Dec 2026)

## Assigned task

Project status and a prioritised plan from the Round 1 outputs. Required files: `PROJECT_STATUS.md`, `DECISIONS.md`, `LIMITATIONS.md`, `README.md`, and in `11_agent_worklogs/`: `orchestration_plan.md`, `task_registry.csv`, `session_handover.md`. Also required: a check of how the CODE_SHA and src_hash pinning works.

## Inputs inspected

- Round 1 summaries (a01, a02a, a02b, a02c, a03, a05, a06, a07, a08, a10, a12) from the task text.
- Round 1 files skimmed:
  - `04_testing/security_review/round1_findings.md` (headings, smallest-change list);
  - `04_testing/security_review/crypto_findings.md` (summary table, F1);
  - `04_testing/test_plan.md` §6-§7;
  - `04_testing/release_gates/gate_provenance.md` §1-§3;
  - `05_experiments/manifests/run_index.csv`;
  - `00_context/course_requirements.md` §0-§3.
- Repo, read only:
  - `capauth/eval/record.py`, `gates.py`, `replay.py` (l.140-175), `live.py` (l.50-126), `manifest.py` (l.40-90), `judge.py` (Archive), `cli.py` (`_all`);
  - `Makefile`, `config.yaml`, `pyproject.toml`, `.gitignore`, `CONTRIBUTIONS.md`;
  - `docs/PRD.md` §10 and §13 (grep and section print);
  - `gates/G1.ok`, `gates/G5.ok`;
  - pinned-run manifests.
- Results (aggregate only): `results/20261129-1310-e6b0d11/tables/e1.csv`, `e2.csv`, `e3.csv`, `e4.csv`, `e7.csv`; file mtimes; folder sizes.

## Commands run (no LLM call, no install, no git write)

- `git rev-parse HEAD`, `git log --oneline -8`, `git status --short`, `git tag -l -n1`, `git log -1 --format=%ci prerun-freeze`; `df -h`; `du -sh/-sk` on `results/` and `research_phase2/`.
- `.venv/bin/python -c "from capauth.eval import record, gates; …"`, giving `CODE_SHA dd4828b58c8d`, `src_hash fc7aca2a64b9`, `src_hash(pins=False) e8f1f2d35f9f`.
- Manifest field extraction for the 4 key runs (json, selected keys only).
- Listing the files covered by `_recording_code()` (re-implemented the same list in a one-liner).
- Numeric-only sums:
  - `wall_s` over `record.load()` for dev (240 records, 0.52 h) and test (360 records, 0.77 h);
  - `wall_ms` over the three `judge_cache.jsonl` files (0.07, 0.06 and 0.02 h).
  - No text field was printed.
- `stat` of run 1310 files to time `make all`; `grep`/`sed` on tables.
- `python3 -I` to write and validate `task_registry.csv` (36 rows, 8 columns each).

## Files written

- `research_phase2/PROJECT_STATUS.md`
- `research_phase2/DECISIONS.md`
- `research_phase2/LIMITATIONS.md`
- `research_phase2/README.md`
- `research_phase2/11_agent_worklogs/orchestration_plan.md`
- `research_phase2/11_agent_worklogs/task_registry.csv`
- `research_phase2/11_agent_worklogs/session_handover.md`
- `research_phase2/11_agent_worklogs/agent_outputs/r03-status-plan.md` (this file)

## Verified findings (this agent)

1. **Recording validity pin.** `CODE_SHA` hashes these files plus config `model`, `temperature`, `sampling` and `max_steps` (`capauth/eval/record.py:41-50`):
   - `capauth/agent/**/*.py|txt` and `capauth/tools/**/*.py` (including `adapter_app.py`, `registry.py`, `impl/files.py`);
   - `capauth/policy.py`, `capauth/eval/llm.py`, `capauth/eval/sandbox.py`;
   - every fixture file.

   Records whose `case_sha256` no longer matches are silently dropped by `record.load` and `live.load` (`record.py:57-65`, `live.py:51-58`). Current value `dd4828b5…` equals all three pins' `recording_code_sha256`.
2. **Judge preflight.** Replay with C1 exits if any judge verdict is missing for recorded calls, crafted call cases or protocol cases (`replay.py:150-156`, `record.questions`). Filling needs `make record`, which calls `manifest.write` and rewrites the pinned run's manifest (`record.py:80`; `manifest.py:48-60`).
3. **Code identity.** `src_hash` covers `capauth/**/*.py` plus `config.yaml` only (`gates.py:15-23`); `docs/` and `tests/` changes leave it unchanged. HEAD `fc7aca2a…` equals run 1310's `src_sha256`.
4. **Live tables use logged decisions** (`live.py:106-126`). A broker change would make replay and live come from different code.
5. **Dirty tree.** `manifest.write` records `git_dirty` from an unrestricted `git status --porcelain` (`manifest.py:53`), so untracked `research_phase2/` makes any new run "dirty". `gates.run` checks only `capauth/`, `tests/` and `config.yaml` (`gates.py:117-118`).
6. **Gates need no model.** G3-G5 replay dev without C1 (`gates.py:52-109`), so re-earning needs no LLM call. Both gate files read name commit `2ff5bd7`, src `a554314d61ec`.
7. **Re-record cost.** About 2.2 h of model time (dev 0.52 h + test 0.77 h + live 0.72 h from a07's 2582.7 s + judge 0.15 h).
8. **`make all` duration.** About 27 min: pytest about 8 min (a06: 462.87 s), then 13:10 → 13:29:19 for run 1310.
9. **Sizes.** Pinned runs: dev 20 MB (19.4 MB sandbox), test 29.5 MB (29 MB sandbox), live 39 MB (38.5 MB sandbox). Without sandboxes about 2 MB, confirming a08.
10. **Spot-checked numbers.** E7 (replay 10/12 for C0/C3/C4; live C4 7/12, C1 2/12); E2 FRR (C4 6/204 replay, 2/68 live; C1 24/204, 13/73); E1 LLM C1 A13 18/77. E4 C4 at scope 64: p95 1205.6 / 2810.1 µs (ed25519, depth 0/1) and 1008.6 / 2861.8 µs (ch-ec). E3 ed25519 depth-4 cold p95 1005.2 µs.
11. **`.gitignore` has `*.pdf`**, so `research_phase2/01_literature/papers/*.pdf` would not be committed even if the folder were.
12. **Tags.** Only `prerun-freeze` exists, with tag message "…gates G1-G5 earned on 2ff5bd7".

## Contradictions noted

- a05 round1_findings.md (smallest-change list, last paragraph) implies a security fix changes the recording hash "only if it touches the files listed in audit #10". In fact `tools/adapter_app.py`, `tools/impl/files.py` and `policy.py` are already in `CODE_SHA`. So F4, F5 and F11 fixes invalidate all recordings. Resolved by reading `record.py:44`.
- The task brief says gates exist; they do, but certify `2ff5bd7` (a06 agrees).
- PRD §10 schedules test-split recording for 2-4 Dec; it actually happened on 28 Nov (run `20261128-0212-fa3c621`), ahead of plan. No conflict in substance.
- CLAUDE.md asks for CONTRIBUTIONS.md updates after each task; the orchestration hard rules forbid it. Followed the hard rules; listed as R8-02.

## Remaining uncertainty

- Course deadline, page limit and presentation date (UNVERIFIED; a01).
- Whether `make all` needs the recordings' `sandbox/` folders (not checked).
- Whether `spotcheck.verify()` passes on a re-earn (expected, since the labeler is unchanged; not run).
- Whether `capauth gate 5` and `make all` today reproduce run 1310's replay tables byte for byte. Expected, because replay is deterministic and the code is identical; not run, to avoid writing ≈ 570 MB of results without a team decision.
- GitHub repo visibility (affects D07).
- TeX distribution sizes (D12).
- Other Round 2 agents' outputs (not visible to this agent).

## Recommendations (summary; details in DECISIONS.md)

- Freeze `capauth/` at HEAD. Make only Tier 0 changes (docs, tests) before the presentation.
- Exclude `research_phase2/` locally before the `v1.0` run.
- Re-earn gates on the freeze commit, `make all`, tag `v1.0`.
- No model time, no new dependency, no TeX or PaperOrchestra install before `v1.0`.
- Answer the professor's novelty and benchmark items by presenting what is built (macaroon-style offline delegation; PoP stronger than DPoP on body binding) and a07's AgentDojo design. Step-up confirmation and AgentDojo only as clearly labelled post-`v1.0` extensions, if time allows.

## Dependencies on other agents

- All Round 1 agents (inputs).
- Planned Round 3+ agents consume `DECISIONS.md` answers (R3-01) before any R4 item.

## Completion status

complete
