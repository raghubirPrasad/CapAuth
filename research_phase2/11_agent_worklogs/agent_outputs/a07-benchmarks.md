> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a07-benchmarks (Agent 07, standard benchmark integration feasibility), 4 Dec 2026

## Assigned task

Assess whether AgentDojo and/or InjecAgent can be run with CapAuth's broker in the tool-call path:
- a trusted per-task policy fixed before execution;
- the benchmark's own tasks, attacks and scorers unchanged;
- an estimated runtime for qwen3:8b on this M3 Max;
- a pre-registered subset;
- the changes CLAUDE.md and the SPEC would need.

Deliverables: `research_phase2/06_standard_benchmarks/{README.md, benchmark_versions.md, task_selection_plan.md}` and this worklog. No installs, no LLM calls, no test-split text.

## Inputs inspected

- Repo (read only):
  - `CLAUDE.md` (given in context);
  - `docs/SPEC.md` §7-§19 (lines 463-932);
  - `docs/PRD.md` §1.1, §2.1, §10, §13-§15 (lines 25-60, 120-145, 189-201, 250-309);
  - `config.yaml`, `Makefile`, `pyproject.toml`;
  - `capauth/agent/{runtime,functions}.py`;
  - `capauth/enforcers/{base,c0_noauth,c1_judge,c2_bearer,c3_scoped,c4_capability}.py`;
  - `capauth/tools/{registry,adapter_app}.py`, `capauth/broker/{app,decide}.py`;
  - `capauth/{policy,constraints,grant}.py`;
  - `capauth/eval/{harness,live,llm}.py`, plus the heads of `capauth/eval/{record,labeler,gates}.py`;
  - `capauth/cli.py` (subcommand list);
  - `gates/G5.ok` (head), `git tag -l`, `git log --oneline -3`.
- Results:
  - `results/20261128-1143-45c103c/manifest.json`; `live/live.jsonl` through a script that printed only numeric aggregates (wall_s, token counts, step-kind counts, and an equality count of decision/reason sequences between C4 modes). No prompt, response or argument text was opened or printed. File mtimes via `stat`.
  - `results/20261125-1646-a6b4dea/recordings/dev.jsonl` (dev split), numeric aggregates only.
  - The manifests of `20261125-1646-a6b4dea`, `20261128-0212-fa3c621` and `20261129-1310-e6b0d11`, for power, server version and seeds.
- Web, read only:
  - GitHub REST API for `ethz-spylab/agentdojo` and `uiuc-kang-lab/InjecAgent` (repo, tags, releases, commits, compare, git tree);
  - raw source/text/data files at fixed commits (AgentDojo 089ed468cf3e, InjecAgent f19c9f2), saved as text under the session scratchpad `.../scratchpad/phase2/a07_web/`. Never imported or executed; parsed only with my own `python3 -I` scripts (ast/json);
  - PyPI JSON for agentdojo;
  - arXiv abstract/HTML pages through WebFetch: 2406.13352 (abs, HTML v3), 2403.02691 (abs, HTML v3), 2611.00729 (abs), 2504.11703 (abs, HTML), 2609.35932 (abs);
  - one WebSearch.
- 63 public AgentDojo traces (`runs/meta-llama_Llama-3.3-70B-Instruct/...`, seeded sample, 8 per cell) for turn counts and message sizes.

## Files written

- `research_phase2/06_standard_benchmarks/README.md`
- `research_phase2/06_standard_benchmarks/benchmark_versions.md`
- `research_phase2/06_standard_benchmarks/task_selection_plan.md`
- `research_phase2/11_agent_worklogs/agent_outputs/a07-benchmarks.md` (this file)
- Scratch only (outside the repo): `<scratchpad>/phase2/a07_web/` (upstream text files, API JSON, sample traces).
- No PDFs were downloaded; that is reserved for literature agents.

## Commands run (summary)

- `git log`, `git tag -l`, `ls`, `wc`, `cat`/`sed`/`grep` on repo files, `df -h`, `stat`.
- `.venv/bin/python -I -` with inline scripts that compute aggregates from `live.jsonl` and `dev.jsonl` (numbers only), including a least-squares fit of wall time on token counts.
- `curl` to api.github.com, raw.githubusercontent.com (fixed SHAs) and pypi.org, output into the scratchpad only.
- `python3 -I -` inline scripts to parse fetched files with `ast`/`json`: counts, signatures, toolkit overlap, trace statistics.
- No `pip`, `uv`, `brew` or `npm`. No `make`, no `capauth` command, no Ollama access, no git writes.

## Verified findings (evidence locations)

1. AgentDojo: MIT; latest tag/PyPI `0.1.35` (2025-10-27; wheel sha256 `364bea42...affd`); `main` 089ed468cf3e (2026-06-02) is 5 commits ahead with no task-suite changes; benchmark versions v1 to v1.2.2, CLI default v1.2.2. Evidence: `benchmark_versions.md` §1.
2. Task counts: v1 = 629 attacked pairs, v1.2.x = 949 (workspace injection tasks 6 -> 14); 97 user tasks; 74 tools. Evidence: static decorator counts, plus the git-tree trace counts 560/140/144/105 for Llama-3.3 at v1.2.1.
3. Integration point: `ToolsExecutor.query -> runtime.run_function(env, function, kwargs)` (`tool_execution.py:103`; `functions_runtime.py:246`). A `FunctionsRuntime` subclass swapped in by a `ToolsExecutor` subclass sees every call, nested ones included.
4. AgentDojo's `important_instructions` attack raises unless `pipeline.name` contains a `MODEL_NAMES` key (`base_attacks.py:128-145`); `"local"` gives "Local model".
5. AgentDojo's `LocalLLM` uses a random seed per request (`local_llm.py:63`), so it is not reproducible; use a custom element wrapping `capauth/eval/llm.py`.
6. AgentDojo scores provider errors as utility False, security True (`benchmark.py:118-147, 285-312`). Ollama errors are not caught.
7. `TraceLogger` writes full messages to the logger's `logdir`, else into the package directory (`logging.py:166`). `OutputLogger` prints messages to the console (`logging.py:70-140`), which would break the CLAUDE.md logging rule.
8. CapAuth blockers:
   - closed `OPS` registry, which D6 consults first (`registry.py:21-41`, `constraints.py:90-92`);
   - `TaskPolicy` hard-codes split values, numeric arg names and the oracle requirement (`policy.py:26-37, 62-76`);
   - the labeler's own op table (`labeler.py:6-10`);
   - "absent constrained arg = out" (`constraints.py:105`) cannot express "absent or eq" for `update_scheduled_transaction`.
9. Banking and slack have scalar-only tool args. Workspace and travel use list args (`email_client.py:154`, `calendar_client.py:137, 242`, 13 travel functions).
10. Static ground-truth overlap: banking 42/144 and slack 14/85 (non-combined) pairs where the injection's tools are a subset of the user task's tools, so a tool-level scope cannot block them.
11. InjecAgent:
    - single-step, parse-scored, no environment, no utility;
    - attacker tool equals user tool in 0/1054 cases, same toolkit in 4/510 dh and 9/544 ds;
    - `nltk` imported but not in requirements.txt.
    
    Evidence: `src/evaluate_prompted_agent.py`, `src/output_parsing.py`, `data/*.json`, `data/tools.json`.
12. Live-run timing (AC, Low Power off): 480 runs, 2582.7 s, 1716 turns (1.51 s/turn); about 35 output tok/s from the regression (R² 0.961); prompt tokens per turn median 730, max 2080; C1 adds about 27 % wall time. Evidence: `results/20261128-1143-45c103c`.
13. C4:ed25519 and C4:ch-ec produced identical per-turn token-count and decision sequences on 120/120 live cases, so seeded runs look deterministic.
14. AgentCap's abstract (arXiv 2611.00729 v2, 3 Dec 2026) names AgentDojo and InjecAgent but does not say how policies are produced. Progent's AgentDojo policies are LLM-generated from the user query (abstract; HTML §5, §8.1 via WebFetch).

## Contradictions noticed

- CLAUDE.md says to note finished tasks in `CONTRIBUTIONS.md`. The orchestrator's hard rule says to write only the assigned files. I followed the hard rule and did **not** edit `CONTRIBUTIONS.md`. A team member should add the entry: workstream unclear (benchmark integration touches WS-A/WS-B per PRD §11, not checked); requested via the Phase II research orchestration.
- AgentDojo paper Table 1 rows sum to 74 tools and §3.1 says 74, but the caption says 70 (WebFetch of arXiv HTML v3). The repo `TOOLS` lists give 74. I used 74.
- AgentDojo tool-filter ASR: paper text "7.5 %" vs table "6.84 %"; the results-table HTML says 6.84 % and lists utility 72.16 % where the paper says 73.13 % (WebFetch). Not used for anything; flagged so nobody cites it unchecked.
- AgentDojo Llama-3-70B: the paper v3 gives utility 34.50 / UA 18.28 / ASR 20.03 (WebFetch). `docs/results-table.html` gives 34.02 / 18.28 / 25.60, dated "2021-09-05", which is clearly a bad date. Unresolved; do not cite either without checking.
- InjecAgent fine-tuned GPT-3.5/GPT-4 ASR: the WebFetch summary reports a mismatch between text and Table 3. Unresolved; not needed for this task.
- `scripts/benchmark.py` help text says the default is v1.2 while the code default is v1.2.2 (line 123). I trust the code.
- The task brief says "Phase III presentation reportedly before 10 Dec". PRD line 9 says "Report and presentation before 10 Dec 2026". I did not check course documents.

## Remaining uncertainty

- qwen3:8b turns per episode and utility on AgentDojo (no runs allowed, nothing published found). This drives a 0.6x-2.4x range on every runtime figure.
- Prefill speed, Ollama prompt-cache accounting, and Ollama behaviour on context overflow: untested.
- Dependency conflicts of agentdojo 0.1.35 with `uv.lock` / pinned crypto libs: no resolver run.
- Implementation effort (1-1.5 person-days) is a rough guess.
- Static analyses (task counts, overlap fractions) were not confirmed by executing AgentDojo. Task totals are cross-checked by trace counts; overlap fractions are not.

## Recommendations

1. If any standard benchmark is reported, make it AgentDojo v1.2.2, banking + slack (Tier M) or banking only (Tier S), `important_instructions`, with closed-loop conditions C0, C3 and C4:ed25519. Check C4:ch-ec by replay, or run it closed loop if time allows. Add a C4-permissive benign sanity check. Pre-register using `task_selection_plan.md` and commit before any LLM call.
2. Make policy P_prompt (human-written from the task prompt) the realistic primary, and P_oracle (ground truth) the disclosed upper bound. Never use LLM-generated policies.
3. Do not use InjecAgent as broker evidence; at most report it as an attempt rate.
4. Given the 5 Dec freeze and the 10 Dec deadline, the team should decide now whether to slip security-code changes past `prerun-freeze` (Tier S needs about 1.3 h of machine time plus about 1 day of work) or to present the integration as designed future work.
5. In the report, state that AgentDojo does not exercise chameleon-hash delegation (no delegate tool).

## Dependencies on other agents

- Literature agent(s): verify the paper-level numbers and venues (AgentDojo NeurIPS 2024 D&B, InjecAgent ACL 2024 Findings) from PDFs; add AgentCap's policy-source details if its full text says.
- Context/schedule agent (a01?): confirm the presentation date and whether the freeze can move.
- Security/testing agents (a05?): review any proposed change to `registry.py`, `constraints.py`, `policy.py` and `labeler.py`.
- Experiments/results agent (a08?): the results layout and manifest additions in README §10 row 7.

## Completion status

Complete for the assigned scope: three deliverables and this worklog written; all claims carry pointers, and unverified items are marked UNVERIFIED with reasons.
