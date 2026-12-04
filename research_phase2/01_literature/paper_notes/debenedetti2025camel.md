> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# debenedetti2025camel: CaMeL, "Defeating Prompt Injections by Design" (arXiv 2503.18813)

| Field | Value | Evidence |
|---|---|---|
| Authors | Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramèr (Google, Google DeepMind, ETH Zurich) | PDF p.1 |
| Versions | v1 24 Mar 2025; v2 24 Jun 2025 ("Updated version with newer models and link to the code") | arXiv abs page |
| Venue | none found on the arXiv page (preprint) | arXiv abs page |
| File | `papers/2025_Debenedetti_CaMeL.pdf` (v2, 125 pp., sha256 c3719f6c…0cc7) | this agent |
| Code | github.com/google-research/camel-prompt-injection | PDF p.1 abstract |

Existence and PRD §1.1 description ("enforces capability-based policies when tools are called; evaluated on AgentDojo"): **confirmed** (abstract; §5.2-5.4 p.8-11; §6 p.11).

Page numbers below are PDF page indices of the v2 file.

## Problem
Agents that read untrusted data can be hijacked; aim is security "by design" via a system layer, even if the model is susceptible (abstract p.1).

## Threat model (§3 p.4-5, §4 p.5-6)
- Attacker controls data sources the agent retrieves (email, document, spreadsheet). User prompt is trusted; memory assumed uncompromised (§3 p.5).
- Formal game PI-SEC: adversary wins if the trace contains an action outside Ω_prompt (Fig. 3 p.5).
- Explicit non-goals: text-to-text attacks that do not change control/data flow (e.g., misleading summary), prompt-injection phishing; full autonomy without user prompts (§3.1 p.5).

## Architecture (§5 p.6-11, Fig. 5 p.7)
- Privileged LLM (P-LLM) sees only the user query and writes Python code (the plan); Quarantined LLM (Q-LLM) has no tool access and parses untrusted data into a Pydantic schema (§5.1 p.7).
- Custom interpreter over restricted Python tracks a data-flow graph per variable (STRICT vs NORMAL handling of control-flow dependencies) (§5.4 p.9-10).
- Security policies: Python functions per tool returning Allowed/Denied, evaluated before each tool call on the argument values and their dependency graph (§5.2 p.8-9, Fig. 6 p.8; §5.4 p.11).

## Mechanism: "capabilities"
- Capabilities = **metadata tags on values**: provenance (User, CaMeL, tool id, inner source) and allowed readers (Public or a set of users) (§5.3 p.9).
- Inspired by libcap, Capsicum, CHERI (p.9). Not cryptographic tokens; nothing is signed or transferred between principals.

## Cryptography / delegation / PoP / revocation
None: no signatures, no delegation credentials between agents, no holder binding, no revocation. A grep for "signature"/"unforgeable"/"cryptograph" finds only "Python function signatures" (p.7) and a background sentence defining capabilities as unforgeable tags, tokens or keys after Needham and Walker (App. A, p.31). Delegation in the text only means passing parsing work to the Q-LLM (p.3).

## Who sets the policy
"In our implementation, policies are defined by the CaMeL engine"; future: users, tool providers, or automatic derivation (§5.2 p.9). Control flow comes from the trusted query via the P-LLM.

## Evaluation (AgentDojo)
- Models (v2): Gemini 2.5 Flash/Pro, Claude 3.5 Haiku, Claude 4 Sonnet (with/without reasoning), GPT-4.1, o4-mini high, o3 high (§6.1 p.11).
- Headline "77% of tasks with provable security vs 84% undefended" = o3 High overall utility 77.3% vs 84.5% (Table 2 p.33).
- Utility drop (Table 2 p.33): e.g., Claude 4 Sonnet 86.6% -> 74.2%; Gemini 2.5 Pro 73.2% -> 41.2%; travel suite worst (underdocumented APIs, §6.1.2 p.12).
- Attacks (out of 949): e.g., Gemini 2.5 Flash 297 native -> 1 with CaMeL; Gemini 2.5 Pro 163 -> 0; Claude 4 Sonnet 75 -> 11 (Table 4 p.34). Residual successes are outside the threat model (a print of an injected review; one banking case) (§6.2.1 p.14-15, §6.2.2 p.15-16).
- Baselines with Claude 3.5 Sonnet: CaMeL 0 successful attacks vs tool filter 8; CaMeL utility 63.92% vs undefended 90.72% (Fig. 11 p.16, Table 5 p.34).
- Overhead: 2.82x input tokens, 2.73x output tokens for the median task (§6.5 p.18-19).
- Policy triggering in benign runs is suite dependent (Fig. 10 p.15).

## Limitations (authors)
- Side channels (indirect dependency leaks, exceptions, timing) (§7 p.19 onward).
- Users must write and maintain policies; user fatigue in declassification (§9.2-9.3 p.24).
- "Data requires action" tasks cannot be solved (P-LLM cannot plan on data it cannot read) (§6.1.2 p.11).
- ROP-like composition of allowed blocks may still be possible (§9.3 p.24).
- No atomicity/rollback (§5.4 p.10).
- Claim worth noting: "using capabilities for agents has not previously been considered" (end of §8, p.23). Phase I/PRD should not repeat a priority claim for capabilities.

## Relationship to CapAuth
- Same goal (stop out-of-policy tool effects even if the model is fooled) and same enforcement point (before the tool call, deterministic).
- Different meaning of "capability": CaMeL tags data; CapAuth signs grants over tool/op/resource/args that move between agents.
- CaMeL tracks data flow and can block exfiltration to a recipient not allowed to read the data; CapAuth cannot see where argument values came from (no taint), which is exactly CapAuth's E7/A14 residual class.
- CaMeL needs a modified agent (code-writing P-LLM, interpreter); CapAuth wraps a standard tool-calling loop (`capauth/agent/runtime.py:39-67`).
- Details in `closest_work_agents.md`.
