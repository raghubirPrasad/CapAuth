> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# wu2024fsecure: f-secure LLM system (arXiv 2409.19091)

| Field | Value | Evidence |
|---|---|---|
| Title | System-Level Defense against Indirect Prompt Injection Attacks: An Information Flow Control Perspective | arXiv abs |
| Authors | Fangzhou Wu, Ethan Cecchetti, Chaowei Xiao | arXiv abs |
| Versions | v1 27 Sep 2024; v2 10 Oct 2024 | arXiv abs |
| Venue | none on the arXiv page ("23 pages") | arXiv abs |
| File | `papers/2024_Wu_fsecure.pdf` (arXiv v2, 23 pp., sha256 d67c3a62…0c4f) | this agent |

## Mechanism
Planner/executor split: the LLM planner sees only trusted information and emits structured executable plans; a rule-based executor runs them and may touch untrusted data; a security monitor stops untrusted-influenced outputs from flowing back to the planner (§1 p.1-2; §4-5 p.5-9). Fine-grained security labels (§5.1 p.6). Formal noninterference-style guarantee (Theorem 6.2, §6 p.9).

## Crypto / delegation / PoP / revocation
None.

## Evaluation
InjecAgent with GPT-4 Turbo and other models: vanilla ReAct system vulnerable (e.g., GPT-4 Turbo 18.4%-56.0% across settings), f-secure system 0% ASR for all models (Table 2 and text, p.12); functionality on three tool-usage benchmarks with a comparison against SecGPT, IsolateGPT's code name (Table 3 p.12-13).

## Relationship to CapAuth
Information-flow isolation of the planner, cited by ACE as prior work. Complementary to CapAuth: CapAuth limits what a fooled planner can do; f-secure tries to keep the planner from being fooled by untrusted data.
