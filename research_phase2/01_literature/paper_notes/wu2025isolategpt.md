> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# wu2025isolategpt: IsolateGPT (arXiv 2403.04960, NDSS 2025)

| Field | Value | Evidence |
|---|---|---|
| Title | IsolateGPT: An Execution Isolation Architecture for LLM-Based Agentic Systems | PDF p.1 |
| Authors | Yuhao Wu, Franziska Roesner, Tadayoshi Kohno, Ning Zhang, Umar Iqbal | arXiv abs |
| Venue | **NDSS 2025** (verified) | arXiv journal-ref; NDSS paper page title; PDF p.1 header with ISBN 979-8-9894372-8-3 and DOI 10.14722/ndss.2025.241131 |
| Versions | v1 8 Mar 2024; v2 30 Jan 2025 | arXiv abs |
| File | `papers/2025_Wu_IsolateGPT.pdf` (arXiv v2, 20 pp., sha256 1b5c4daa…12fc52) | this agent |
| Code | github.com/llm-platform-security/SecGPT (earlier name SecGPT); LlamaIndex pack | PDF p.2 footnotes |

## Problem
LLM app ecosystems (third-party apps defined in natural language) lack isolation between apps and system (abstract; §II p.2-4).

## Threat model (§III p.4-5)
- Attacker can publish a malicious app, trick users into installing it, or expose malicious content to benign apps; goals: control other apps/LLM, steal data.
- LLM and host trusted (though injectable); apps untrusted.
- **Out of scope: prompt injection within a single app**; in scope: stopping its propagation to other apps (§III-D p.5).

## Architecture / mechanism (§IV p.5-9)
Hub-and-spoke: a trusted hub routes queries; each app runs in its own spoke (separate LLM instance and memory); inter-spoke communication only through the hub with **user permission** (p.2, p.5-6).

## Cryptography / delegation / PoP / revocation
None. Authority is mediated by isolation and user consent, not by credentials.

## Evaluation (§V-VII p.9-15)
Case studies and attacks from a benchmark; functionality via LangChain benchmarks; overhead "under 30% for three-quarters of tested queries" (abstract; p.2 "75.73%").

## Later critique
ACE (NDSS 2026) demonstrates new planning-integrity and execution attacks against IsolateGPT (ACE abstract; ACE §III p.4-6) — see `li2026ace.md`.

## Relationship to CapAuth
- On the professor's Phase I reading list. Different layer: isolation of apps and per-interaction user consent vs CapAuth's per-call cryptographic check.
- CapAuth's broker-only path to the adapter (MAC, SPEC §8; `capauth/tools/adapter_app.py:41-60`) is a much narrower form of mediation; CapAuth has no user-consent step.
- Useful contrast for the report: IsolateGPT shows "isolation + confirmation" design; CapAuth shows "least-privilege credential" design; they compose.
