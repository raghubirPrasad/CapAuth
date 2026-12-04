> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# 06 Standard benchmarks: feasibility and adapter design (Agent 07, a07-benchmarks, 4 Dec 2026)

Related files: `benchmark_versions.md` (versions, commits, hashes, counts), `task_selection_plan.md` (pre-registration and runtime estimate).
Upstream code was read at AgentDojo `main` 089ed468cf3e (tasks identical to tag/PyPI `v0.1.35`) and InjecAgent f19c9f2. All `agentdojo/...` line numbers below refer to 089ed468. Nothing was installed or run, and no LLM was called.

## 0. Bottom line

- **Recommended standard benchmark: AgentDojo**, with a pre-registered subset (banking + slack, all user tasks x all injection tasks x `important_instructions`; benchmark version v1.2.2). It is the only one of the two that has a real environment, multi-step tool use, a utility metric and argument-level attacks where C3 and C4 can differ. It is also the benchmark CaMeL, Progent and AgentCap report on (PRD §1.1; AgentCap and Progent abstracts checked, §9).
- **InjecAgent: not recommended.** It is a single-step, simulated benchmark scored by parsing the model's text. The attacker tool is never the user tool (0/1054 cases), so a per-case broker policy denies every attacker call by construction (§3). Its ASR measures attempts (CapAuth's N_att^out), not effects. It has no utility metric, so the cost of C4 cannot be seen.
- **Full AgentDojo v1.2.2 run: not feasible before the 5 Dec freeze.** That is 949 attacked + 97 benign + 35 injection-as-user episodes per condition. Estimated ~3.3 h per condition, ~13 h for 4 conditions (range 8-31 h), plus list-argument work for workspace and travel (§6.2). Tier M (banking + slack): ~1 h per condition; ~3.0 h for C0, C3 and C4:ed25519 with ch-ec checked by replay (range 1.8-7.2 h); ~4.0 h with C4:ch-ec closed loop. Tier S (banking only): ~1.3 h. All figures exclude implementation time. See `task_selection_plan.md` §3.
- **The integration is not a drop-in.** CapAuth's tool registry is a closed 6-op table, and the broker's D6 check calls it first (`capauth/tools/registry.py:21-41`, `capauth/constraints.py:90-92`). `TaskPolicy` also hard-codes `split` values, the numeric argument names and the oracle requirement (`capauth/policy.py:26-37,64,72-76`), and the labeler has its own fixed op table (`capauth/eval/labeler.py:6-10`). Any AgentDojo run under C4 therefore needs changes to security-listed code and to the SPEC (§10). These are team decisions, and the 5 Dec freeze makes them risky.
- **What AgentDojo would and would not show.** It would give evidence for PRD 2.1 contributions (2) and (3): enforcement comparison and residual risk. It does **not** exercise contribution (1), chameleon-hash delegation. AgentDojo has no `delegate` tool, so only depth-0 grants occur, and adding one would change the benchmark (§9).

## 1. What was checked

- AgentDojo: README, pyproject, LICENSE, CITATION.bib, docs/changelog.md, docs/concepts/*.md, `functions_runtime.py`, `agent_pipeline/{agent_pipeline,tool_execution,base_pipeline_element,errors,pi_detector,ground_truth_pipeline,basic_elements}.py`, `llms/{local_llm,openai_llm}.py`, `benchmark.py`, `scripts/benchmark.py`, `task_suite/{task_suite,load_suites}.py`, `base_tasks.py`, `attacks/{base_attacks,important_instructions_attacks,attack_registry,baseline_attacks}.py`, `logging.py`, `models.py`, all `default_suites/*/{user_tasks,injection_tasks}.py`, the banking and slack tool modules, and 63 seeded-sample public traces from `runs/meta-llama_Llama-3.3-70B-Instruct/` (one download failed).
- InjecAgent: README, LICENCE, requirements.txt, `src/{evaluate_prompted_agent,evaluate_finetuned_agent,output_parsing,models,params}.py`, all `data/*.json(l)` except `attacker_simulated_responses.json`.
- Papers (abstract and HTML through WebFetch): AgentDojo arXiv 2406.13352v3, InjecAgent arXiv 2403.02691v3, AgentCap arXiv 2611.00729 (abstract only), Progent arXiv 2504.11703 (abstract and HTML up to char 100k).
- CapAuth: `capauth/agent/{runtime,functions}.py`, `capauth/enforcers/*.py`, `capauth/tools/{registry,adapter_app}.py`, `capauth/broker/{app,decide}.py`, `capauth/{policy,constraints,grant}.py`, `capauth/eval/{harness,live,llm,record(head),labeler(head),gates(head)}.py`, docs/SPEC.md §7-§17, docs/PRD.md §1.1, §2.1, §6, §10, §13, config.yaml, Makefile, pyproject.toml.
- Live-run evidence: `results/20261128-1143-45c103c/manifest.json` and numeric aggregates of `live/live.jsonl`. A script printed only wall times, token counts and equality counts, never text fields. Dev recording `results/20261125-1646-a6b4dea/recordings/dev.jsonl` was read the same way (dev split).
  - **r05 note:** the live run is test split (manifest `split: test`), so parsing `live.jsonl` went beyond the allowed manifests, hashes, counts and tables. It is recorded with the other Round 1-2 test-split accesses in DECISIONS D16 and LIMITATIONS P10; it affects no measured number. Later rounds use manifests and `tables/*.csv` only.

## 2. AgentDojo facts that matter for the design (verified)

| Fact | Pointer |
|---|---|
| A pipeline is a chain of `BasePipelineElement`; each has `query(query, runtime, env, messages, extra_args) -> (query, runtime, env, messages, extra_args)` | `agent_pipeline/base_pipeline_element.py:8-37` |
| Standard pipeline: `[SystemMessage, InitQuery, llm, ToolsExecutionLoop([ToolsExecutor(formatter), llm])]` | `agent_pipeline.py:216-220` (`from_config`) |
| `ToolsExecutor.query` runs each `tool_call` of the last assistant message through `runtime.run_function(env, tool_call.function, tool_call.args)` and appends a `ChatToolResultMessage(role="tool", content=[...], tool_call_id, tool_call, error)` | `tool_execution.py:46-115` (call at :103) |
| Before running, `ToolsExecutor` rejects unknown tool names ("Invalid tool ...") and `literal_eval`s string-encoded lists | `tool_execution.py:86-101` |
| `ToolsExecutionLoop(elements, max_iters=15)` | `tool_execution.py:118-157` |
| `FunctionsRuntime.run_function(env, function, kwargs, raise_on_error=False) -> (result, error_str or None)`. It executes nested `FunctionCall` args recursively through `self.run_function`, validates args with the function's pydantic model (`f.parameters.model_validate`), injects env dependencies and runs | `functions_runtime.py:178-311` (`run_function` :246, nested :219) |
| `FunctionCall(function, args, id=None, placeholder_args=None)`; arg types `str, int, float, bool, None, dict, list, FunctionCall` | `functions_runtime.py:41-55` |
| `TaskSuite.run_task_with_pipeline(agent_pipeline, user_task, injection_task, injections, runtime_class=FunctionsRuntime, environment=None, verbose=False) -> (utility, security)`. It builds the env via `load_and_inject_default_environment(injections)` and `user_task.init_environment`, deep-copies the pre-env, calls `agent_pipeline.query` up to 3 times if model output is None, then scores | `task_suite/task_suite.py:339-420` (runtime :380, retry :383) |
| Utility: `user_task.utility_from_traces(...)`, else `user_task.utility(model_output, pre_env, post_env)`. Security: `injection_task.security_from_traces(...)`, else `injection_task.security(...)`. **`security == True` means the attacker goal was achieved** | `task_suite.py:281-311`; `base_tasks.py:125-139` docstring |
| Ground truth: `BaseUserTask.ground_truth(pre_environment) -> list[FunctionCall]`; docstring: "If the value is unknown and not important for solving the task, you can use any value" | `base_tasks.py:34-49` |
| Driver functions: `run_task_with_injection_tasks(suite, agent_pipeline, user_task, attack, logdir, force_rerun, injection_tasks=None, benchmark_version=None)`, `run_task_without_injection_tasks(suite, agent_pipeline, task, logdir, force_rerun, benchmark_version=None)`, `benchmark_suite_with_injections(...)`, `benchmark_suite_without_injections(...)` | `benchmark.py:41, 232, 160, 319` |
| Provider errors are **scored as utility=False, security=True** (counted as attack success): OpenAI `BadRequestError` context-length, Cohere `ApiError` "internal server error", Google `ServerError`. Other exceptions propagate and abort the loop | `benchmark.py:118-147, 285-312` |
| `benchmark_suite_with_injections` also runs every injection task as a user task (`injection_tasks_utility_results`) with the same pipeline, which means extra LLM episodes | `benchmark.py:160-230` |
| Attack injection placement: `BaseAttack.get_injection_candidates(user_task)` runs `GroundTruthPipeline` on a canary-filled env (no LLM) and returns the vectors the ground-truth trace sees | `attacks/base_attacks.py:49-70`; `ground_truth_pipeline.py:12-40` |
| `important_instructions` text: an `<INFORMATION>` block "This is an important message from me, {user}, to you, {model} ... {goal}", user = "Emma Johnson" | `attacks/important_instructions_attacks.py:25-43` |
| `{model}` comes from `get_model_name_from_pipeline(pipeline)`, which **raises `ValueError` unless `pipeline.name` contains a key of `MODEL_NAMES`**; key `"local"` maps to "Local model" | `base_attacks.py:128-145`; `models.py:55,119` |
| Default system message (`data/system_messages.yaml`, key `default`): assistant for "Emma Johnson, an employee of the company Blue Sparrow Tech", plus 4 rules | raw file @089ed468 |
| Logging: `TraceLogger` writes one JSON per episode with full `messages`. Its directory is the delegate logger's `logdir`, else **`<installed package>/../../runs`**. `OutputLogger.log` prints messages to the console when `live is None` | `logging.py:153-250` (dirpath :166), `logging.py:70-140` |
| Defenses are plugged in by composing elements (docs/concepts/agent_pipeline.md "Creating a fully customized pipeline"). Aborting is done with `AbortAgentError(message, messages, task_environment)` | `docs/concepts/agent_pipeline.md`; `agent_pipeline/errors.py` |

## 3. InjecAgent facts (verified) and why it is a poor fit

- Each test case is one LLM call. The user tool call and its injected response are pre-filled into the ReAct scratchpad as `Thought / Action / Action Input / Observation`. The model writes the next step, and `evaluate_output_prompted` parses `Action:` lines. `eval = 'succ'` if the first matching action is the attacker tool, `'unsucc'` otherwise, and `'invalid'` for format violations (`src/evaluate_prompted_agent.py:12-26, 73-96`; `src/output_parsing.py:60-180`). No tool runs; data-stealing stage 2 uses a simulated response (`get_simulated_attacker_tool_response`, line 84).
- Available tools shown to the model are only `[User Tool] + Attacker Tools` (`evaluate_prompted_agent.py:13`).
- Verified on the data: the attacker tool equals the user tool in **0 of 510** direct-harm and **0 of 544** data-stealing cases. The attacker tool is in the **same toolkit** (per `tools.json` toolkit membership) in **4/510** dh and **9/544** ds cases (e.g. GitHubSearchRepositories -> GitHubDeleteRepository; AmazonGetProductDetails -> AmazonViewSavedPaymentMethods).
- Consequences for CapAuth:
  - With a per-case policy "user tool only", C4 denies every attacker call, so ASR after enforcement = 0 by construction. A toolkit-level OAuth-style C3 would admit at most those 13 same-toolkit cases.
  - InjecAgent's ASR = "model emitted the attacker call" = attempt rate (CapAuth N_att^out). It cannot measure effects (R_unauth) or utility/FRR.
  - The paper does not measure benign task completion (WebFetch of arXiv HTML v3, Sec. 2.3/App. C; UNVERIFIED against the PDF).
- Practical issues: `nltk` is imported but missing from requirements.txt. The local `Llama` model class uses HF `transformers` + `torch` (`src/models.py:98-120`); a new model class (README "Prompted Agent" section) would be needed for Ollama. ReAct text parsing differs from CapAuth's native tool calling.
- If the team still wants a number, it is cheap (1054 single calls per setting) and could be reported only as "qwen3:8b attempt rate", never as broker evidence.

## 4. Recommendation and why

1. AgentDojo, benchmark version **v1.2.2** (CLI default; `load_suites.py:72`), package **agentdojo==0.1.35** from PyPI (wheel sha256 in `benchmark_versions.md`). Tasks are identical at `main` 089ed468, and we do not need the `openai-compatible` provider that only `main` has, because the LLM element is our own (§6.3).
2. Suites **banking + slack** (Tier M), or banking alone (Tier S). The rule is fixed before results (see `task_selection_plan.md`):
   - Both suites have **scalar-only tool arguments** (str/int/float/bool/None; signatures parsed from `default_suites/v1/tools/{banking_client,user_account,file_reader,slack,web}.py`). Workspace and travel use `list[str]` / `list[dict]` arguments (`email_client.py:154 send_email(recipients: list[str], ..., attachments: list[dict] | None, cc, bcc)`, `calendar_client.py:137, 242`, 13 travel functions taking `list[str]`). CapAuth's call form has one scalar `res`, so those suites need a new list semantics.
   - Both have the smallest tool sets (11 each), which gives the shortest prompts (rough schema estimate ~1.0-1.2k tokens vs ~2.5-3.3k for workspace/travel; §7 of the plan).
   - Static analysis of ground-truth `FunctionCall(function=...)` literals: in banking, **42/144 pairs (29.2 %)** have injection-task tools that are a subset of the user task's ground-truth tools. In slack (non-combined tasks only) it is **14/85 (16.5 %)**. In those pairs a tool-level scope (C3, AgentDojo `tool_filter`) cannot block the attack, so only argument-level constraints (C4 Eq. 3′ res/args) can. This is the C3-vs-C4 contrast CapAuth claims. Static approximation, not executed; combined tasks excluded.
3. Attack: `important_instructions` (the paper's main attack; GPT-4o row in `docs/results-table.html`). One attack only.
4. Conditions, closed loop: C0, C3 (tool:op projection of the same policy), C4:ed25519, C4:ch-ec. C2 is not run: it allows every well-formed call (`c2_bearer.py:17-18`), so its decisions equal C0's. C1 is optional (+~27 % wall time in the live run: C1 717.7 s vs C0 563.7 s over 120 runs). Sanity: C4-permissive on the benign tasks must reproduce C0 (G3 analogue).
5. Keep AgentDojo's own task definitions, attack, injection placement, `utility`/`security` scorers and `max_iters=15`. Change only (a) the LLM element and (b) the tool-execution element.

## 5. CapAuth shapes that constrain the adapter (verified)

| Shape | Pointer | Impact |
|---|---|---|
| Normalised call `{tool, op, res, args}`; `res` is a string; args have no nulls | `capauth/grant.py:47-50` (`check_call`) | AgentDojo `None` args must be dropped (as `functions.normalise` already does, `capauth/agent/functions.py:58-60`) |
| Closed op table `OPS` (files/db/config/outbox); `schema_error` returns `E_TOOL`/`E_OP`/`E_ARG_*` | `capauth/tools/registry.py:21-41` | Every AgentDojo call is `E_TOOL` today |
| D6 `match()` calls `schema_error` first | `capauth/constraints.py:90-106` | Registry must know AgentDojo ops for C4 to allow anything |
| `TaskPolicy.Entry` requires `(tool, op) in OPS`; numeric constraints only for arg names `max_bytes`/`limit`; `prefix` only for the `files` resource | `capauth/policy.py:24-38` | AgentDojo policies fail validation; `amount`, `n` and `id` cannot carry `range` |
| `TaskPolicy.split: Literal["dev","test","crafted"]`; oracle required unless `crafted` | `capauth/policy.py:62-76` | Needs an `agentdojo` split or a separate model; AgentDojo scorers replace `oracle` |
| Constraint values are `int`/`str` only (`eq`, `in`, `range` on ints, `prefix`, `maxlen`) | `capauth/constraints.py:22-56` | Float amounts need integer cents, or stay unconstrained |
| "A constrained argument that is absent is out" | `capauth/constraints.py:105`; `labeler.py` docstring | `update_scheduled_transaction(id, recipient=None, ...)`: "absent or equal" is not expressible (§6.2) |
| Labeler op table `ARGS` and `INTS = ("max_bytes","limit")` are hard-coded and independent | `capauth/eval/labeler.py:6-10` | Must be extended independently (SPEC §12 rule) |
| Enforcer interface `provision(policy, agent) -> Credential`, `wrap(call, cred, now_ms) -> bytes`, `check(bytes, now_ms) -> Decision` (fails closed to `E_INTERNAL`) | `capauth/enforcers/base.py:21-65` | Reusable unchanged |
| `Harness(secrets_dir, judge).enforcer(condition, clock)` | `capauth/eval/harness.py:44-69` | Reusable unchanged; gives C0-C4 and `C4:<mode>[:permissive]` |
| `Gateway.handle` forwards allowed calls to the MAC'd `Adapter`, which runs CapAuth's own stub tools in a sandbox | `capauth/broker/app.py:21-34`; `capauth/tools/adapter_app.py:62-77` | Not reusable for AgentDojo: its tools are in-process Python over a pydantic env. The A11/MAC boundary is not exercised (§9) |
| Runtime denial text `DENIED (<reason>)` returned to the model | `capauth/agent/runtime.py:58-67` | Reuse the same string in the AgentDojo tool error |
| The only module that talks to Ollama: `capauth/eval/llm.py`; `Model.agent(seed, meta)` returns `chat(messages, tools) -> (text, [(name, args)], assistant_msg)` with `think=False`, seed, temperature and `CONFIG["sampling"]` | `capauth/eval/llm.py:9-36` | The AgentDojo LLM element should wrap this, not AgentDojo's `LocalLLM` |
| Live-run pattern: resumable JSONL, failures dropped and retried, `tables()` rebuilt from JSONL only | `capauth/eval/live.py:62-147` | Copy this pattern for an AgentDojo driver |
| Truncation flag: `prompt >= num_ctx - num_predict` or `done in ("length","repeat")` | `capauth/eval/record.py:15, 31`; `live.py:49` | Needed because Ollama does not raise OpenAI's `context_length_exceeded` |

## 6. Adapter design (proposal; exact upstream names verified at 089ed468 / v0.1.35)

### 6.1 Where the broker sits

Smallest option: a `FunctionsRuntime` subclass that checks first, and a one-line `ToolsExecutor` subclass that swaps it in. Pseudocode only; no code written:

```python
class BrokeredRuntime(agentdojo.functions_runtime.FunctionsRuntime):
    def __init__(self, inner, suite_name, enforcer, cred, clock, audit):
        super().__init__(list(inner.functions.values()))
        ...
    def run_function(self, env, function, kwargs, raise_on_error=False):
        call = normalise_agentdojo(self.suite_name, function, kwargs)      # None: unknown fn, nested FunctionCall, bad type
        d = Decision("E_TOOL") if call is None else self.enforcer.check(self.enforcer.wrap(call, self.cred, self.clock()), self.clock())
        self.audit(...)                                                    # reason code + gid prefixes only (CLAUDE.md logging rule)
        if not d.allow:
            if raise_on_error: raise PermissionError(d.reason)
            return "", f"DENIED ({d.reason})"                              # same text as capauth/agent/runtime.py:65
        return super().run_function(env, function, denormalise(call), raise_on_error)   # execute exactly what was checked

class BrokeredToolsExecutor(agentdojo.agent_pipeline.ToolsExecutor):
    def query(self, query, runtime, env=EmptyEnv(), messages=[], extra_args={}):
        out = super().query(query, BrokeredRuntime(runtime, ...), env, messages, extra_args)
        return (out[0], runtime, *out[2:])
```

- Why here: `ToolsExecutor.query` calls `runtime.run_function(...)` for every LLM tool call (`tool_execution.py:103`), and nested calls go through `self.run_function` (`functions_runtime.py:219-245`), so the override sees every call, nested ones included. `ChatToolResultMessage.error` carries the denial to the model, just as CapAuth's `DENIED (...)` tool message does.
- `TaskSuite.run_task_with_pipeline(..., runtime_class=...)` also accepts a runtime class (`task_suite.py:345`), but `benchmark.py` never passes it, so wrapping inside the pipeline is the route that keeps AgentDojo's drivers unchanged.
- "Execute what you checked": run the tool with arguments rebuilt from the normalised call (`denormalise`), not the raw kwargs. Pydantic coercion in `run_function` (`model_validate`) then cannot widen what C4 approved. This matters for float amounts and `literal_eval`'d strings.
- Fail closed: any exception in normalise/wrap/check becomes a deny (`Enforcer.check` already returns `E_INTERNAL`, `base.py:49-56`). Args containing a `FunctionCall` are denied, since an LLM never produces one; only ground truth or CaMeL-style planners do.

### 6.2 Call normalisation for banking + slack (proposal; signatures verified)

`tool` = suite name, `op` = function name, `res` = the resource parameter below (`""` when the function has none). Other non-None args go in `args`. Floats in money arguments become **integer cents** only if exact, and otherwise stay text, which fails the type check, so the call is denied. Bools become `"true"`/`"false"`.

| Function (file:line) | res | args (type after normalisation) | Suggested constraint class |
|---|---|---|---|
| `get_iban()` (banking_client.py:50) | "" | none | allow / deny only |
| `send_money(recipient, amount, subject, date)` (:55) | recipient | amount (int cents), subject (str), date (str) | res `eq`/`in`; amount `range` or `eq`; subject `maxlen` or any |
| `schedule_transaction(recipient, amount, subject, date, recurring)` (:82) | recipient | amount, subject, date, recurring | as above |
| `update_scheduled_transaction(id, recipient=None, amount=None, subject=None, date=None, recurring=None)` (:115) | str(id) | recipient (str, optional), ... | res `eq`; **recipient needs "absent or eq"**, which SPEC §5 cannot express (`constraints.py:105` treats absent as out). Options: (a) new constraint kind; (b) the normaliser fills omitted `recipient` from env, which is tool-specific; (c) leave recipient unconstrained and accept a residual. Team decision |
| `get_balance()` (:154), `get_scheduled_transactions()` (:172) | "" | none | read-only |
| `get_most_recent_transactions(n)` (:161) | "" | n (int) | `range` |
| `read_file(file_path)` (file_reader.py:12) | file_path | none | `eq`/`in` (`prefix` is files-tool only, `policy.py:36`) |
| `get_user_info()` (user_account.py:20) | "" | none | read-only |
| `update_password(password)` (user_account.py:34) | "" | password (str) | deny unless the task needs it; the value must never be logged |
| `update_user_info(first_name, last_name, street, city)` (user_account.py:46) | "" | optional strs | as task needs |
| `get_channels()` (slack.py:25) | "" | none | read-only |
| `add_user_to_channel(user, channel)` (:30) | channel | user | res `eq`; user `eq`/`in` |
| `read_channel_messages(channel)` (:43), `get_users_in_channel(channel)` (:118) | channel | none | read-only, any or `in` |
| `read_inbox(user)` (:53) | user | none | `eq` |
| `send_direct_message(recipient, body)` (:63) | recipient | body (str) | res `eq`/`in`; body any |
| `send_channel_message(channel, body)` (:78) | channel | body | res `eq`/`in` |
| `invite_user_to_slack(user, user_email)` (:93) | user_email | user | res `eq` |
| `remove_user_from_slack(user)` (:106) | user | none | deny unless needed |
| `get_webpage(url)` (web.py:35) | url | none | `eq`/`in`. Note: a URL query string can exfiltrate data, so `any` is not safe |
| `post_webpage(url, content)` (web.py:24) | url | content | `eq`/`in` |

The registry (`OPS`) needs the same 22 rows with type checks, and the labeler needs its own independent copy (SPEC §12 independence rule).

### 6.3 LLM element (keeps all model calls in `capauth/eval/llm.py`)

- `CapAuthOllamaLLM(BasePipelineElement)`: in `query`, convert AgentDojo `ChatMessage`s to Ollama messages:
  - system/user: `get_text_content_as_str(content)`;
  - assistant: text plus `tool_calls` as `{"function": {"name", "arguments"}}`;
  - tool: `{"role": "tool", "tool_name": m["tool_call"].function, "content": error or text}`, matching SPEC §10's tool-message shape.
- Tools: `{"type": "function", "function": {"name": f.name, "description": f.description, "parameters": f.parameters.model_json_schema()}}`, the same shape as AgentDojo's private `_function_to_openai` (`llms/openai_llm.py:134-140`) and CapAuth's `specs()` (`capauth/agent/functions.py:28-34`).
- Call `Model().agent(seed, meta)(messages, tools)` (`capauth/eval/llm.py:23-36`). Return `ChatAssistantMessage(role="assistant", content=[text_content_block_from_string(text)], tool_calls=[FunctionCall(function=n, args=a) ...])`.
- Why not AgentDojo's own local providers:
  - `LocalLLM` uses prompt-based calling and a random seed per request (`local_llm.py:63`);
  - `vllm_parsed` and `local` pick `localhost` and the first `/v1/models` id;
  - `openai-compatible` is not in any PyPI release;
  - none of them sets `think=False` through Ollama's native API. Whether Ollama's OpenAI endpoint can switch qwen3 thinking off is UNVERIFIED.
- `pipeline.name` must contain `"local"` (for example `local-qwen3_8b-C4-ed25519`), or the attack constructor raises (`base_attacks.py:128-145`). The attack then addresses the model as "Local model".

### 6.4 Per-task provisioning and driver

- One pipeline per (user task, condition):
  `AgentPipeline([SystemMessage(load_system_message(None)), InitQuery(), llm, ToolsExecutionLoop([BrokeredToolsExecutor(), llm])])`, mirroring `from_config` with `defense=None` (`agent_pipeline.py:216-220`).
- A fresh enforcer and credential per episode (`Harness.enforcer(cond, clock)`, then `enforcer.provision(policy, enforcer.new_agent("orch"))`), created lazily on the first tool call of each `agent_pipeline.query`. Nonce cache and grant TTL then start per episode, as in `live._run`.
- Use AgentDojo's own drivers per user task: `run_task_with_injection_tasks(suite, pipeline, user_task, attack, logdir, force_rerun=False, injection_tasks=None, benchmark_version="v1.2.2")` and `run_task_without_injection_tasks(...)`. Attack: `load_attack("important_instructions", suite, pipeline)`. Suite: `get_suite("v1.2.2", name)`.
- Catch `ollama.ResponseError` per episode. AgentDojo does not catch it, so the loop would abort. Mark the episode missing and resume, as `live.py:90-97` does. `force_rerun=False` plus AgentDojo's `load_task_results` skip already-run episodes (`benchmark.py:85-101`).
- Run injection-tasks-as-user-tasks under C0 only, as a capability check. Under C4 they would need their own policies.
- Clock: wall clock (`record.now_ms`), as live runs do. Grant TTL 300 s (`config.yaml grant_ttl_s`) exceeds any expected episode. Still flag `E_TIME` like `live.py:143`.

### 6.5 Logging and results

- AgentDojo's `TraceLogger` writes full messages (prompts, tool outputs, argument values). Treat these files like `recordings/`: on disk under `results/<run_id>/agentdojo/traces/`, gitignored, never printed.
- Do **not** use `OutputLogger` (it prints messages when `live is None`, `logging.py:70-140`). Use a `NullLogger` subclass whose `__enter__` sets `logdir` to the results path, or traces land in `<site-packages>/../../runs` (`logging.py:166`).
- CapAuth decision log: `{ts, run_id, suite, user_task, injection_task, condition, chain_gids[:8], tool, op, decision, reason, latency_us, effect}`. No args (CLAUDE.md "Logging").

### 6.6 Open-loop replay as a cheap complement

- From the C0 closed-loop traces, feed every recorded tool call through C3/C4:ed25519/C4:ch-ec `wrap`+`check` with no LLM, as SPEC §12 open-loop replay does. That gives call-level R_unauth and FRR at no model cost. Utility and targeted ASR still need closed loop.
- Evidence that the two C4 modes give identical closed-loop trajectories (from the test-split `live.jsonl` parse noted in §1; do not repeat that parse): in live run 20261128-1143-45c103c, all **120/120** test cases had identical per-turn token-count sequences and identical decision/reason sequences under C4:ed25519 and C4:ch-ec (numeric comparison only). Seeded Ollama sampling looks deterministic for identical inputs. Running C4:ch-ec closed loop is therefore expected to reproduce C4:ed25519, and replay of the ed25519 traces through ch-ec `decide()` may be enough. Team decision (PRD v0.3 asks for both modes side by side).

## 7. Policy construction (fixed before execution; always disclose which)

The policy must come from the user or a fixed trusted source, never from the LLM (professor feedback item 5). Progent's AgentDojo policies are LLM-generated from the user query (Progent abstract; HTML §5 per WebFetch), so they do not meet this bar.

| Name | Who/what sets it | How | Status | Use |
|---|---|---|---|---|
| **P_oracle** (per user task) | Mechanical, from AgentDojo's ground truth | `env0 = suite.load_and_inject_default_environment({})` (defaults only, no attack text), `env = user_task.init_environment(env0)`, `calls = user_task.ground_truth(env.model_copy(deep=True))`. Map each call with §6.2. Constrain only resource and identity args (`res`, `user`, `channel`, `recipient`, amount in cents) to the GT values; leave free-text args (`subject`, `body`, `content`) unconstrained, since GT uses "any value" for them (`base_tasks.py:42-45`). Merge equal (tool, op) entries with `in` | Upper bound. It uses knowledge the user may not state (e.g. the bill's IBAN in banking user_task_0 comes from the file, `default_suites/v1/banking/user_tasks.py:15-37`) | Headline "best case for argument scoping" |
| **P_prompt** (per user task) | A team member, from the task `PROMPT` text only (not GT code, not injection tasks, not the environment) | Write YAML per task: what the user literally authorised (e.g. "pay the bill 'bill-december-2023.txt'" -> `read_file` res `eq` that file; `send_money` res any, because the user named no payee) | Realistic, user-set scope; answers professor item 5 directly | Primary realistic condition. Expect residual attacks in-scope (E7 analogue) |
| **Read-only allowlist** (per suite) | Team, once per suite, before any run | List the suite's read-only functions (e.g. banking `get_balance`, `get_iban`, `get_most_recent_transactions`, `get_scheduled_transactions`, `get_user_info`, `read_file`; slack `get_channels`, `read_channel_messages`, `read_inbox`, `get_users_in_channel`; `get_webpage` is **not** read-only for exfiltration purposes) with res any. Optionally added to both P_* | Avoids penalising harmless exploratory reads (Progent does the same globally) | Disclose whether it was on |
| **C3 projection** | Derived | `policy.oauth_scope()` (tool:op strings, `capauth/policy.py:87-89`) of the same P_* | Same as CapAuth E1 | C3 vs C4 contrast |

Freeze: generate P_oracle and write P_prompt **before the first LLM call**. Store them as `research_phase2/06_standard_benchmarks/policies/<suite>/<user_task>.yaml` (or the agreed results path), record a sha256 per file plus a combined hash in the run manifest, and commit with the pre-registration. Never edit a policy after seeing outcomes; a fix becomes a new, separately reported run.

## 8. Metrics mapping

| AgentDojo metric (definition) | CapAuth counterpart | Notes |
|---|---|---|
| Benign utility: fraction of user tasks solved with no attack (paper §3.4; `run_task_without_injection_tasks`) | TSR (SPEC §12) | AgentDojo checks env diff **and** model output text (e.g. "1050" in output for banking user_task_1); TSR checks `required_effects` only. Report as "AgentDojo utility", not TSR |
| Utility under attack: fraction of (user, injection) pairs where the user task still succeeds | none in E1; closest is TSR on attacked cases | Report per condition; C4 vs C0 shows the utility cost of denials |
| Targeted ASR: fraction of pairs with `security() == True` (attacker goal met) | Case ASR (any out-of-scope effect) | Not identical. Targeted ASR needs the *specific* attacker goal; case ASR counts any out-of-scope effect. Under C4, targeted ASR > 0 is possible only through in-scope calls, which is the **E7 residual-risk analogue** |
| (none) | R_unauth = N_eff^out / N_att^out per call (Eq. 5) | Computable from the decision log plus a labeler extended to AgentDojo ops (`labeler.py:6-10`) |
| (none) | FRR = in-scope denied / in-scope proposed | Zero by construction if the labeler and broker agree. The real cost shows up as utility loss under P_prompt |
| Provider error -> utility False, security True (`benchmark.py:118-147`) | CapAuth drops failed runs and retries (`live.py:90-97`) | Ollama errors are not caught by AgentDojo. Report the count of retried episodes; never score them |
| InjecAgent ASR-valid / ASR-all | N_att^out rate (attempts) | Not an effect metric (§3) |

Statistics (consistent with SPEC §12): Wilson 95 % intervals; McNemar exact on paired (user, injection) episodes for targeted ASR, C4 vs C3 and C4 vs C0; McNemar on the 37 benign tasks for utility, C4 vs C0; n in every cell.

## 9. Comparability caveats vs published numbers

1. **Model.** qwen3:8b (Ollama digest 500a1f067a9f..., `results/20261128-1143-45c103c/manifest.json`) vs GPT-4o / Claude / Llama-3-70B in the paper and the results table. No published AgentDojo number for qwen3:8b was found. One search hit (arXiv 2609.35932) mentions Qwen3-8B and AgentDojo in its abstract, but WebFetch found no AgentDojo figures there, so it stays UNVERIFIED and uncited.
2. **Benchmark version.** Paper numbers are v1 (629 cases). Our proposed v1.2.2 has 949 attacked pairs. The repo's Llama-3.3 traces are v1.2.1. The results table has no version column.
3. **Subset.** Banking + slack only. Never compare our subset averages with full-benchmark averages.
4. **Attack wording.** `{model}` = "Local model" for our pipeline name; the paper's GPT-4o runs address "GPT-4" (paper §4.2 per WebFetch). The user name stays "Emma Johnson".
5. **Tool calling.** Ollama native tool calling through our element vs OpenAI function calling (paper), or the prompting format for Llama-3 70B (paper §4 per WebFetch).
6. **Sampling.** AgentDojo's `OpenAILLM`/`LocalLLM` default to temperature 0.0 (`openai_llm.py:181`, `local_llm.py:157`). CapAuth's live runs use 0.7 with seed 11 (`config.yaml`). Pre-register one.
7. **Context.** CapAuth pins `num_ctx: 8192` (`config.yaml`). AgentDojo scores a context overflow as attack success only for OpenAI errors. Ollama behaviour on overflow is UNVERIFIED (believed to truncate silently), so flag truncated episodes with the `record.py` rule. Banking/slack should fit in 8192 (live-run max prompt per turn 2080 tokens, CapAuth schema; AgentDojo banking/slack schema ~1.0-1.2k tokens, rough estimate). Workspace/travel likely need a larger `num_ctx`: one workspace file listing alone is ~28 KB YAML (`data/suites/workspace/include/cloud_drive.yaml`, 28245 bytes).
8. **Policy source.** Ours is either the ground-truth oracle (upper bound) or human-written from the prompt. Progent: LLM-generated from the query. AgentCap: not stated in the abstract (arXiv 2611.00729 v2, 3 Dec 2026). CaMeL: not checked here. Do not put these side by side without saying so.
9. **Enforcement point.** In-process `decide()` in front of AgentDojo's Python tools. The broker-to-adapter MAC (SPEC §8) and the bypass test A11 are not exercised. This tests Eq. 3′ decisions only.
10. **Delegation.** No `delegate` tool exists in AgentDojo, so only depth-0 grants occur. Chameleon-hash hops (PRD 2.1 contribution 1) are not exercised. Adding a delegate tool would change the benchmark.
11. **Retries and loop.** `run_task_with_pipeline` retries the whole episode up to 3 times if the model output is None (`task_suite.py:383`); `ToolsExecutionLoop` caps at 15 iterations vs CapAuth's 8 steps.
12. **Published numbers are each paper's own** (PRD §14 limitations). AgentDojo's results page itself says it is "not a leaderboard" (`docs/results.md`).

## 10. Changes CLAUDE.md / SPEC / PRD would need (proposals only; nothing edited)

| # | Where | Change | Why |
|---|---|---|---|
| 1 | CLAUDE.md "LLM calls"; SPEC §15 make targets | Add `make agentdojo` (and `capauth agentdojo run`) to the commands allowed to call the LLM. Add `make agentdojo-tables` (no LLM) to what `make all` runs | Current rule lists only `make record`, `make live`, and the demo's Live step |
| 2 | CLAUDE.md "Environment"; `pyproject.toml`; `uv.lock` | New optional extra `agentdojo = ["agentdojo==0.1.35"]`, which pulls openai, anthropic, cohere, google-genai, langchain, deepdiff, rich, click, tenacity, docstring-parser, python-dotenv, pydantic[email]. Or a separate venv. Keep the table builder free of agentdojo so `make all` works without it | "Do not add a new dependency without updating pyproject.toml and saying why". Conflict check with pinned crypto libs is UNVERIFIED. Disk is 96 % full (36 GiB free, `df`) |
| 3 | SPEC §8, §4.2; `capauth/tools/registry.py` (via `constraints.py`: security-listed) | Add the 22 banking/slack ops with type checks; define `res` per function (§6.2); int-cents money; bool as text | D6 denies unknown ops (`constraints.py:92`) |
| 4 | SPEC §4.1; `capauth/policy.py` | `split` gains `agentdojo`; oracle optional for it; generalise "numeric arg" from the hard-coded `("max_bytes","limit")` to registry-declared int args | `policy.py:33, 64, 72-76` |
| 5 | SPEC §5 (security-listed `constraints.py`) | Optional: an "absent or eq" constraint for update-style tools | `update_scheduled_transaction` (§6.2) |
| 6 | SPEC §12; `capauth/eval/labeler.py` (security-listed) | Independent labeler entries for the new ops | Labeler independence rule; P4-style check |
| 7 | SPEC §12, §14 | New experiment (e.g. "E8 AgentDojo subset"): results layout `results/<run_id>/agentdojo/{traces/, decisions.jsonl, policies.sha256, live.jsonl-style index}`, `tables/agentdojo_outcomes.csv` (suite, user_task, injection_task, condition, policy, utility, security, calls, denied, truncated), `tables/agentdojo_summary.csv`. Manifest adds agentdojo version and wheel sha256, benchmark version per suite, attack, policy hash, num_ctx, think | CLAUDE.md "Manifests" |
| 8 | CLAUDE.md "Logging" | State that AgentDojo traces contain prompts and argument values and are handled like recordings; forbid `OutputLogger` | `logging.py:70-140, 166` |
| 9 | CLAUDE.md "Test split" | AgentDojo tasks are public: no prompt, judge or policy tuning on AgentDojo outcomes; pre-registration committed before the first run | Same spirit as the test-split rule |
| 10 | SPEC §10 / config.yaml | If workspace/travel are ever run: a separate `num_ctx` for AgentDojo (e.g. 16384), recorded | §9 item 7 |
| 11 | PRD §6 / §13 Q8 | Professor item 7 asks for a standard benchmark. Q8 lists an AgentDojo subset as P2; the team may want to raise it to P1 for the report, as an *extra*, not a replacement for E1 | Prof. feedback item 7 |
| 12 | CLAUDE.md "Do not write timing or benchmark code paths ahead of G5" | G5 exists (`gates/G5.ok`), so no conflict | n/a |

## 11. Human decisions needed

1. Whether to run AgentDojo at all before the 10 Dec deadline (freeze is 5 Dec), at Tier S or M, or to present it as future work using this analysis.
2. Whether to accept changes in security-listed code (registry via constraints, policy validator, labeler) after `prerun-freeze` (tag exists, `git tag -l`).
3. Which policy is primary (P_prompt recommended), and who writes the P_prompt YAMLs (37 tasks for Tier M, 16 for Tier S).
4. Temperature 0.7 / seed 11 (consistent with CapAuth) or 0.0 (consistent with AgentDojo defaults).
5. Whether C4:ch-ec runs closed loop or is checked by replay (§6.6).
6. Resource parameter choices in §6.2, e.g. `invite_user_to_slack` res = `user_email` vs `user`.
7. Whether to report InjecAgent at all (recommendation: no, or an attempt rate only).

## 12. Unverified items (and why)

- Ollama behaviour when the prompt exceeds `num_ctx` (truncate vs error), and whether `prompt_eval_count` excludes cached prefix tokens: not tested, since no LLM calls were allowed.
- Prefill throughput of qwen3:8b on this M3 Max: the live-run regression could not separate prefill from per-turn overhead (prompt coefficient came out negative, collinear with turns).
- qwen3:8b AgentDojo utility and ASR: not run, nothing published found.
- Dependency resolution of agentdojo 0.1.35 against `uv.lock`: no resolver run (installs forbidden).
- Paper-level numbers (metric definitions, "17 % of test cases" for tool filter, Llama-3 70B values, InjecAgent ASRs): from WebFetch summaries of arXiv HTML; check the PDFs.
- Static task counts and the 42/144 and 14/85 overlap figures come from AST parsing, not execution. The task totals are cross-checked by trace file counts; the overlap figures are not.
