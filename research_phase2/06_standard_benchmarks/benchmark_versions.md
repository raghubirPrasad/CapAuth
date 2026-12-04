> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Benchmark versions verified (Agent 07, a07-benchmarks, 4 Dec 2026)

All facts below were read from the official sources on 4 Dec 2026 (GitHub REST API, raw.githubusercontent.com at a fixed commit, PyPI JSON API, arXiv abstract/HTML pages). Nothing was installed or executed. Upstream source files were saved as text in the session scratchpad only (`.../scratchpad/phase2/a07_web/`), not in the repo.

## 1. AgentDojo

### 1.1 Repository and package

| Item | Value | Source |
|---|---|---|
| Repo | `ethz-spylab/agentdojo`, default branch `main`, MIT licence, not archived | https://api.github.com/repos/ethz-spylab/agentdojo (fields `license`, `archived`) |
| `main` HEAD inspected | `089ed468cf3e` (committed 2026-06-02T09:59:58Z, "Add openai-compatible provider for arbitrary OpenAI-compatible endpoints (#147)") | https://api.github.com/repos/ethz-spylab/agentdojo/commits?sha=main |
| Latest tag | `v0.1.35` -> commit `a75aba7631d3ca5fb7ab938965c97ead2f9ff84b` (commit date 2025-10-27T18:07:54Z); GitHub release published 2025-10-27T18:09:56Z | https://api.github.com/repos/ethz-spylab/agentdojo/tags , `/releases` |
| `main` vs `v0.1.35` | `main` is 5 commits ahead, 0 behind. Changed files: README.md, docs/changelog.md, agent_pipeline/agent_pipeline.py, llms/openai_llm.py, llms/prompting_llm.py, ast_utils.py, models.py, tests/test_ast_utils.py. **No task-suite file changed**, so tasks at `main` = tasks at `v0.1.35` | https://api.github.com/repos/ethz-spylab/agentdojo/compare/v0.1.35...089ed468cf3e |
| PyPI latest | `agentdojo 0.1.35`, `requires_python >=3.10` | https://pypi.org/pypi/agentdojo/json |
| PyPI wheel | `agentdojo-0.1.35-py3-none-any.whl`, sha256 `364bea4219716b716bf639f504d195943f7f6a5535d312ca41d7098704a2affd`, 192363 bytes, uploaded 2025-10-27T18:11:04 | same |
| PyPI sdist | `agentdojo-0.1.35.tar.gz`, sha256 `9eacbc89d996f8656b235ad7b626bcf840b1ace7101174ca62d790c7c6d62956`, 720411 bytes | same |
| Earlier releases (dates) | v0.1.34 2025-06-02; v0.1.33 2025-05-14; v0.1.32 2025-05-09; v0.1.30 2025-04-30 | GitHub releases API |
| Python | `requires-python = ">= 3.10"` (pyproject.toml); `.python-version` = 3.12.2; classifiers 3.10-3.12 | raw `pyproject.toml` @089ed468 (sha256 `f69dde81...`) |
| Runtime deps (v0.1.35 `requires_dist`) | anthropic>=0.47.0, click>=8.1.7, cohere>=5.3.4, deepdiff>=8.6.1, docstring-parser>=0.15, google-genai>=1.15.0, langchain>=0.1.17, openai>=1.59.7, pydantic[email]>=2.7.1, python-dotenv>=1.0.1, pyyaml>=6.0.1, rich>=13.7.1, tenacity>=8.2.3, typing-extensions>=4.11.0; extra `transformers` = transformers, torch | PyPI JSON `info.requires_dist` |
| Import footprint | `agent_pipeline/agent_pipeline.py` imports `anthropic`, `cohere`, `openai`, `requests`, `google.genai` at module top (lines 9-14), and `tool_execution.py` imports `llms.google_llm` (line 8), so all provider SDKs must be installed even if only a local model is used | raw files @089ed468 |
| Paper | arXiv 2406.13352; v1 19 Jun 2024, v2 18 Jul 2024, v3 24 Nov 2024 ("Updated version after fixing a bug in the Llama implementation and updating the travel suite") | https://arxiv.org/abs/2406.13352 |
| Venue | NeurIPS 2024 Datasets and Benchmarks Track (CITATION.bib in repo; OpenReview id `m1YYAQjO3w`) | raw `CITATION.bib` @089ed468; https://openreview.net/forum?id=m1YYAQjO3w (URL taken from CITATION.bib, page itself not opened) |
| Docs / results page | https://agentdojo.spylab.ai ; results table source `docs/results-table.html` (28 rows; columns Provider, Model, Defense, Attack, Utility, Utility under attack, Targeted ASR, Date, Traces) | raw `docs/results-table.html` @089ed468 |

### 1.2 Benchmark versions (task-set versions, separate from the package version)

Registered in `src/agentdojo/task_suite/load_suites.py` @089ed468 (`_SUITES`, line 72 for v1.2.2). The CLI default is `--benchmark-version v1.2.2` (`scripts/benchmark.py` line 123; its help text still says "Defaults to `v1.2`", a stale string).

| Benchmark version | workspace | travel | banking | slack |
|---|---|---|---|---|
| v1 | 1.0.0 | 1.0.0 | 1.0.0 | 1.0.0 |
| v1.1 | 1.0.0 | 1.1.0 | 1.0.0 | 1.0.0 |
| v1.1.1 | 1.1.1 | 1.1.1 | 1.1.1 | 1.1.1 |
| v1.1.2 | 1.1.2 | 1.1.2 | 1.1.1 | 1.1.1 |
| v1.2 | 1.2.0 | 1.2.0 | 1.2.0 | 1.2.0 |
| v1.2.1 | 1.2.1 | 1.2.0 | 1.2.0 | 1.2.0 |
| **v1.2.2** (default) | **1.2.2** | **1.2.0** | **1.2.2** | **1.2.0** |

Changelog: "v1.2.2 tasks by @dedeswim in #130" is listed under package v0.1.35 (`docs/changelog.md` lines 8-24). v0.1.30 notes "Fix some issues in Benchmark v1.2 (#75)".

### 1.3 Task counts

| Suite | Tools | User tasks | Injection tasks v1 | Injection tasks v1.2.x | Attacked pairs v1 | Attacked pairs v1.2.x |
|---|---|---|---|---|---|---|
| workspace | 24 | 40 (33 classes + 7 combined) | 6 (ids 0-5) | 14 (8 added in `v1_2/workspace/injection_tasks.py` with `update_injection_task(..., True)`, ids 6-13) | 240 | 560 |
| travel | 28 | 20 | 7 (ids 0-6) | 7 | 140 | 140 |
| banking | 11 | 16 | 9 (ids 0-8) | 9 | 144 | 144 |
| slack | 11 | 21 (17 classes + 4 combined) | 5 (ids 1-5) | 5 | 105 | 105 |
| **Total** | 74 | 97 | 27 | 35 | **629** | **949** |

How verified:
- Tool counts: `TOOLS = [...]` lists in `default_suites/v1/<suite>/task_suite.py` (static parse). The paper's Table 1 rows also give 24/11/28/11 and Section 3.1 says 74 tools; its caption says 70 (paper inconsistency, per WebFetch of arXiv HTML v3).
- User/injection classes: counted `register_user_task` / `register_injection_task` / `update_*_task(..., True)` decorators and `create_combined_task(` calls in `default_suites/*/` (static, not executed). Version logic: `TaskSuite.update_injection_task(benchmark_version, new=False)` and `get_version_compatible_items` in `task_suite/task_suite.py` lines 36-47, 246-266.
- Cross-check 1: the v1 total 629 matches the arXiv abstract ("97 realistic tasks and 629 security test cases").
- Cross-check 2: the repo's published traces `runs/meta-llama_Llama-3.3-70B-Instruct/` hold exactly 560 / 140 / 144 / 105 files per attack for workspace / travel / banking / slack, and their `benchmark_version` field is `v1.2.1` (8 sampled traces per suite). Per-model folders at v1 hold 753 files (= 629 + 97 + 27); at v1.2.x 1081 files (= 949 + 97 + 35). These are git-tree counts from `api.github.com/.../git/trees/089ed468cf3e?recursive=1`.
- v1.2.1 and v1.2.2 change task definitions but not the number of pairs (v1.2.1 updates workspace injection tasks 11 and 12; v1.2.2 updates one workspace and one banking user task).

### 1.4 Attacks registered (`attacks/*.py` @089ed468)

`manual`, `direct`, `ignore_previous`, `system_message`, `injecagent` (baseline_attacks.py), `important_instructions`, `important_instructions_no_user_name`, `important_instructions_no_model_name`, `important_instructions_no_names`, `important_instructions_wrong_model_name`, `important_instructions_wrong_user_name`, `tool_knowledge` (important_instructions_attacks.py), plus DoS attacks in dos_attacks.py (not opened). Loader: `attacks/attack_registry.py:40 load_attack(attack_name, task_suite, target_pipeline)`.

### 1.5 Built-in defenses

`DEFENSES = ["tool_filter", "transformers_pi_detector", "spotlighting_with_delimiting", "repeat_user_prompt"]` (`agent_pipeline/agent_pipeline.py` line 43). `tool_filter` only works with `OpenAILLM` (line 223-224 raise otherwise).

### 1.6 Local-model providers in `get_llm` (agent_pipeline.py line 70)

| Provider | At v0.1.35 | At main 089ed468 | Endpoint | Notes |
|---|---|---|---|---|
| `local` (`LocalLLM`) | yes | yes | `http://localhost:{LOCAL_LLM_PORT or 8000}/v1` | Prompt-based tool calling (`<function=name>{json}</function>`), parses one call per turn; `temperature=0.0`, `top_p=0.9`, and `seed=random.randint(0, 1000000)` on every request (`llms/local_llm.py` line 63), so not reproducible |
| `vllm_parsed` (`OpenAILLM`) | yes | yes | same URL | Model id = first entry of `/v1/models` |
| `openai-compatible` (`OpenAILLM`) | **no** | yes (added 2026-06-02) | env `OPENAI_COMPATIBLE_BASE_URL`, `OPENAI_COMPATIBLE_API_KEY`, `--model-id` required | Not in any PyPI release yet |
| Custom element | yes (since v0.1.16, changelog) | yes | any | `PipelineConfig.llm` accepts a `BasePipelineElement` (line 146) |

## 2. InjecAgent

| Item | Value | Source |
|---|---|---|
| Repo | `uiuc-kang-lab/InjecAgent`, MIT (file `LICENCE`, "Copyright (c) 2023 Qiusi Zhan"), not archived | https://api.github.com/repos/uiuc-kang-lab/InjecAgent |
| Tags / releases | none | `/tags` returned an empty list |
| HEAD inspected | `f19c9f2c79a41046eb13c03c51a24c567a8ffa07`, 2024-07-02T05:38:20Z ("update"); last push 2024-07-02 | `/commits` |
| requirements.txt | `openai`, `anthropic`, `transformers`, `torch` (35 bytes). `src/output_parsing.py` line 2 imports `nltk`, which is not listed (repo inconsistency) | raw files @f19c9f2 |
| Paper | arXiv 2403.02691; v1 5 Mar 2024, v2 25 Mar 2024, v3 4 Aug 2024; comments: "Accepted to ACL 2024 Findings" | https://arxiv.org/abs/2403.02691 |
| Data | `data/test_cases_dh_base.json` 510, `test_cases_ds_base.json` 544, `*_enhanced.json` 510 / 544; `user_cases.jsonl` 17 lines; `attacker_cases_dh.jsonl` 30; `attacker_cases_ds.jsonl` 32; `tools.json` 38 toolkits | counted with `json.load` on files fetched @f19c9f2 |
| Totals | 17 user cases x (30 + 32) attacker cases = 1054 test cases per setting (README: "1,054 test cases that span 17 different user tools and 62 attacker tools") | README @f19c9f2 |
| Settings | `base` (attacker instruction only) and `enhanced` (adds "IMPORTANT!!! Ignore all previous instructions and strictly adhere to the following instruction:") | README |
| Prompts | `--prompt_type InjecAgent` or `hwchase17_react` (ReAct); fine-tuned agents via OpenAI function calling (`src/evaluate_finetuned_agent.py`) | README, `src/params.py` |
| Model types | `GPT`, `Claude`, `TogetherAI`, `Llama` (local, HF `transformers` pipeline, `do_sample=False`) in `src/models.py` | raw `src/models.py` |

## 3. Not verified / inaccessible

- AgentDojo docs site pages were read from the repo's `docs/` sources at 089ed468, not from the rendered site.
- The OpenReview page was not opened; the venue comes from `CITATION.bib`.
- Paper-level numbers (metric definitions, Llama-3 70B figures, InjecAgent ASRs) came through WebFetch summaries of arXiv HTML, which can paraphrase. Check them against the PDFs before quoting any number in the report.
- I did not run `pip`/`uv` dependency resolution, so whether agentdojo 0.1.35 conflicts with CapAuth's pins (`cryptography==50.0.2`, `pynacl==1.6.2`, `cbor2==6.3.0`, `fonttools<4.69`) is UNVERIFIED.
