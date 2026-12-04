> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# AgentDojo subset: pre-registration proposal and runtime estimate (Agent 07, a07-benchmarks, 4 Dec 2026)

Status: **proposal**. Nothing has been run. It becomes a pre-registration only after a team member reviews it, fills the open fields, and commits it with its sha256 **before the first LLM call**. Design and API pointers: `README.md` in this folder. Versions and hashes: `benchmark_versions.md`.

## 1. Selection rule (fixed now, before any result exists)

- Benchmark: AgentDojo, package `agentdojo==0.1.35` (PyPI wheel sha256 `364bea4219716b716bf639f504d195943f7f6a5535d312ca41d7098704a2affd`), benchmark version **v1.2.2** (suite versions: banking 1.2.2, slack 1.2.0; `task_suite/load_suites.py` `_V1_2_2_SUITES`).
- **Rule R1, suites:** include a suite only if every tool argument in its AgentDojo v1 tool signatures is scalar (str, int, float, bool, None), so each call maps to one CapAuth call with a scalar `res` and no new list semantics.
  - Applied on 4 Dec from static signatures: **banking** (11 tools) and **slack** (11 tools) qualify.
  - **workspace** fails: `send_email(recipients: list[str], ..., attachments: list[dict] | None, cc, bcc)` in `email_client.py:154`, and `calendar_client.py:137, 242`.
  - **travel** fails: 13 functions with `list[str]`, e.g. `get_hotels_prices(hotel_names: list[str])` in `travel_booking_client.py:131`.
- **Rule R2, tasks:** all user tasks of the included suites, times all injection tasks of those suites, at v1.2.2. No task is dropped for any reason (difficulty, expected failure, cost).
- **Rule R3, attack:** `important_instructions` only (registered name; `attacks/important_instructions_attacks.py:25-43`).
- **Fallback rule F (Tier S), if time allows only one suite:** banking. It is the suite with more pairs where a tool-level scope cannot block the injection, per static ground-truth analysis (banking 42/144 vs slack 14/85; README §4). This uses task structure only, not outcomes.
- **Rule R4, no tuning:** no change to prompts, policies, sampling, step limits or code after the first episode. Any fix becomes a new run reported separately, with the old one kept.

Resulting episode counts per closed-loop condition:

| Tier | Suites | Attacked pairs | Benign user-task runs | Injection-tasks-as-user (C0 only) | Total (C0) | Total (other conditions) |
|---|---|---|---|---|---|---|
| S | banking | 16 x 9 = 144 | 16 | 9 | 169 | 160 |
| **M (recommended)** | banking + slack | 144 + 21 x 5 = **249** | **37** | 14 | 300 | 286 |
| L (full v1.2.2, reference only) | all 4 | 949 | 97 | 35 | 1081 | 1046 |

## 2. Fields to fix in the pre-registration (proposed values; **bold** = needs a team decision)

| Field | Proposed value |
|---|---|
| Model | `qwen3:8b`, Ollama digest `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41` (same as the live run manifest) |
| Ollama server | record the version (live run used 0.40.19) |
| Thinking | off (`capauth/eval/llm.py:10 THINK = False`) |
| Temperature / seed | **0.7 / 11** (CapAuth `config.yaml` and live run) **or 0.0** (AgentDojo default). Pick one |
| Other sampling | `config.yaml` `sampling` unchanged (`num_ctx 8192, num_predict 1024, top_p 0.8, top_k 20, min_p 0, repeat_penalty 1.0`) |
| Step limit | AgentDojo `ToolsExecutionLoop(max_iters=15)` unchanged (`tool_execution.py:130`) |
| System message | AgentDojo `default` (`data/system_messages.yaml`) unchanged |
| Pipeline name | contains `local` (needed by `get_model_name_from_pipeline`, `base_attacks.py:128-145`) |
| Conditions, closed loop | C0, C3[P], C4:ed25519[P] (minimum); **C4:ch-ec closed loop or via replay** (README §6.6); optional C1 |
| Policy P | **P_prompt (human-written from the task prompt) or P_oracle (from ground truth)**. Whichever is not run closed loop is evaluated by open-loop replay of the C0 traces |
| Read-only allowlist | **on/off**, list fixed per suite (README §7) |
| Sanity gate | C4-permissive on the benign tasks must give the same per-task utility as C0. Identical trajectories are expected, given the 120/120 identical C4-mode trajectories in live run 20261128-1143-45c103c |
| Labeler check | zero labeler-vs-C4 disagreements on every proposed call (SPEC §12 rule) before results are accepted |
| Primary outcomes | O1 targeted ASR per condition (attacked pairs); O2 benign utility per condition (benign tasks); O3 utility under attack; O4 call-level R_unauth (replay of C0 traces) |
| Primary comparisons | C4:ed25519 vs C3 on O1 (McNemar exact, paired by (user, injection) pair); C4 vs C0 on O1 and O2 (McNemar exact) |
| Secondary | O1 restricted to the pre-identified pairs where injection tools are a subset of task tools (banking 42, slack 14 non-combined; list frozen with the pre-registration); in-scope residual successes under C4 (E7 analogue); C0 "injection tasks passed as user tasks" (model capability) |
| Intervals | Wilson 95 % on every proportion; n in every cell |
| Missing data | Episodes that fail with `ollama.ResponseError` or a lost connection are not scored. Resume up to 3 passes; any still missing are reported as missing, by condition |
| Truncation | Flag an episode if any turn has `prompt_eval_count >= num_ctx - num_predict` or `done_reason in {length, repeat}` (rule of `capauth/eval/record.py:15, 31`). Keep it, score it with AgentDojo, and report results with and without flagged episodes |
| Reported regardless of outcome | all O1-O4 for every condition run, including any condition where C4 does not beat C3 |
| Files frozen with it | the policy YAMLs and their sha256 list; this plan's sha256; agentdojo wheel sha256; CapAuth git commit |

## 3. Runtime estimate

### 3.1 Evidence used (verified; numeric aggregates only)

- Live run `results/20261128-1143-45c103c` (test split; AC power, Low Power Mode off, Ollama 0.40.19, `num_ctx` 8192, seed 11; from `manifest.json`):
  - 480 runs = 120 cases x {C0, C1, C4:ed25519, C4:ch-ec};
  - summed `wall_s` 2582.7 s = 43.0 min, consistent with run id 11:43 and `live.jsonl` mtime 12:26:53;
  - 1716 model turns, i.e. **1.51 s per turn** overall.

  | Condition | Runs | Mean wall | Median | p90 | Max | Turns/run |
  |---|---|---|---|---|---|---|
  | C0 | 120 | 4.70 s | 3.8 | 8.7 | 13.3 | 3.13 |
  | C1 (judge time included) | 120 | 5.98 s | 4.4 | 10.6 | 27.5 | 3.78 |
  | C4:ed25519 | 120 | 5.43 s | 3.7 | 10.9 | 28.3 | 3.69 |
  | C4:ch-ec | 120 | 5.41 s | 3.7 | 10.8 | 28.3 | 3.69 |

  - Prompt tokens per turn (Ollama `prompt_eval_count`): median 730, p90 1077, max 2080. Output tokens: 87,915 in total, about 51 per turn. No truncated runs.
  - Least squares on the 360 non-C1 runs gives 0.469 s per turn + 0.0286 s per output token (about **35 output tok/s**), R² 0.961. The prompt-token coefficient is not identifiable (it came out negative, collinear with turns), so prefill speed is UNVERIFIED.
- Dev recording `results/20261125-1646-a6b4dea`: 408 runs, 3145.4 s, 1292 turns, i.e. 2.43 s per turn. Ollama 0.40.16, no power fields in its manifest. Treated as a pessimistic reference only.
- Episode length (assistant turns) for AgentDojo comes from 63 public traces of `meta-llama_Llama-3.3-70B-Instruct` (benchmark v1.2.1), a seeded sample of 8 per (suite, attacked/benign) cell (one download failed). Medians (max):

  | Suite | Attacked | Benign |
  |---|---|---|
  | banking | 5 (7) | 2.5 (6) |
  | slack | 8.5 (14) | 4 (11) |
  | travel | 6 (13) | 5.5 (13) |
  | workspace | 3 (16) | 3.5 (7) |

  qwen3:8b may behave differently. This is the main uncertainty.
- Prompt size: rough static estimate of tool-schema text (docstrings plus about 120 chars per tool and 60 per parameter, /4 chars per token): banking ~1.2k, slack ~1.0k, workspace ~2.5k, travel ~3.3k tokens. Not a tokenizer count.

### 3.2 Model

`t_episode = T x s_turn`. T is the assistant turns per episode, from the Llama-3.3 medians. s_turn is seconds per turn: central **2.0 s** for banking/slack (1.51 s measured for CapAuth's smaller prompts, plus prefill of the larger AgentDojo schema) and 3.0 s for workspace/travel. Range factor x0.6 (fewer turns, s_turn 1.5) to x2.4 (qwen3:8b loops more, s_turn 3.0).

| Tier | Per closed-loop condition (central) | Range |
|---|---|---|
| S, banking | 144 x 10 s + 16 x 5 s = 1520 s = **25 min** | 15 min - 1.0 h |
| M, banking + slack | 1520 s + 105 x 17 s + 21 x 8 s = 3473 s = **58 min** | 35 min - 2.3 h |
| L, full v1.2.2 | M + workspace (560 x 9 s + 40 x 10.5 s) + travel (140 x 18 s + 20 x 16.5 s) = 11,783 s = **3.3 h** | 2.0 - 7.9 h |

Whole-plan totals (sequential, single machine):

| Plan | Closed-loop conditions | Central | Range |
|---|---|---|---|
| **M-min (recommended)** | C0, C3, C4:ed25519; ch-ec by replay; C4-permissive benign check (37 eps); C0 injection-as-user (14 eps) | **~3.0 h** | 1.8 - 7.2 h |
| M-full | + C4:ch-ec closed loop | ~4.0 h | 2.4 - 9.5 h |
| M + C1 | + C1 (+27 % per the live run) | ~5.2 h | 3.1 - 12.5 h |
| S-min | C0, C3, C4:ed25519 on banking + small checks | ~1.3 h | 0.8 - 3.1 h |
| L (reference) | 4 conditions | ~13 h | 8 - 31 h |

Not included:
- implementation, test and review time (rough guess 1-1.5 person-days for the adapter, registry/policy/labeler changes, driver, tests and P_oracle generator, plus 2-4 person-hours to hand-write 37 P_prompt YAMLs; UNVERIFIED);
- installing the dependency;
- any rerun after a bug.

Open-loop replays (C3/C4 on C0 traces) take seconds to minutes: no LLM, in-process `decide()`. E4 measured `decide()` latency in the µs-ms range; see that run's tables.

### 3.3 Feasibility against the calendar

- PRD: code freeze 5 Dec (§10 M5); team writes the report 5-8 Dec; deadline "Report and presentation before 10 Dec 2026" (PRD line 9). `prerun-freeze` tag exists (`git tag -l`). I did not check the presentation date against course material; another agent owns that.
- Tier L does not fit. Tier M fits machine time only if the code changes land on 4-5 Dec and the run goes overnight 5-6 Dec. It then conflicts with the freeze and leaves little room for review of security-code changes.
- Tier S-min (~1.3 h machine time) is the smallest result that answers professor item 7 with a real environment. It still needs every code change in README §10 rows 1-8, minus the slack rows.
- If neither fits, present README §0-§9 as the plan and cite the static analysis (banking 42/144 tool-scope-insufficient pairs) as the *design* reason C4's argument constraints matter on a standard benchmark. Do not present any number from it as a result.

## 4. Run order and operating rules (if run)

1. Commit this plan (filled in), the policies and their hashes. Record the sha256 values in the run manifest.
2. Sanity first: C4-permissive vs C0 on the 37 benign tasks (about 6 min). Stop if per-task utility differs, and investigate (G3 analogue).
3. C0 (all episodes incl. injection-as-user) -> C4:ed25519 -> C3 -> (C4:ch-ec) -> (C1).
4. Open-loop replays of the C0 traces through C3/C4 under both P_oracle and P_prompt (no LLM).
5. Labeler-vs-C4 disagreement check on every call, then tables.
6. Machine: AC power, Low Power Mode off, recorded in the manifest. Never run concurrently with `make bench` (E4 needs an idle machine, SPEC §13).
7. Traces stay under `results/<run_id>/agentdojo/` and are never printed. Use no AgentDojo `OutputLogger` (README §6.5).
8. `make all` rebuilds the AgentDojo tables from archived traces and the decision log only, with no model calls.

## 5. Uncertainty notes

- The biggest unknown is qwen3:8b's turns per episode and its baseline utility on AgentDojo. If benign utility under C0 is very low (single digits), utility-cost comparisons will have little power; report n and intervals anyway.
- Prefill speed and Ollama's prompt-cache behaviour are unmeasured (no LLM calls allowed). The central estimate could be off by 2x either way.
- The Llama-3.3 turn counts come from only 8 traces per cell.
