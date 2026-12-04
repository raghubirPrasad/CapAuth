> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# zhu2025melon: MELON (arXiv 2502.05174, ICML 2025)

| Field | Value | Evidence |
|---|---|---|
| Authors | Kaijie Zhu, Xianjun Yang, Jindong Wang, Wenbo Guo, William Yang Wang | arXiv abs |
| Venue | **ICML 2025**, PMLR 267, first page 80310 | proceedings.mlr.press/v267/zhu25z.html; PDF p.1 "PMLR 267" stamp |
| Versions | v1 7 Feb 2025 ... v4 10 Jun 2025 | arXiv abs |
| File | `papers/2025_Zhu_MELON.pdf` (arXiv v4, 20 pp., sha256 a2c5c63d…8baf) | this agent |
| Depth of reading | abstract, §1, §3.3.1 overhead; tables not transcribed | |

## Mechanism
Detection, not authorization: re-execute the trajectory with the user prompt masked; if the masked run proposes tool calls similar to the original run (embedding similarity, threshold θ = 0.8), the action is attributed to injected content and flagged (abstract; §3 p.3-5; θ on p.5).

## Crypto / delegation / PoP / revocation
None.

## Evaluation
AgentDojo with GPT-4o, o3-mini, Llama-3.3-70B; MELON-Aug (with prompt augmentation) reaches 0.32% ASR at 68.72% utility on GPT-4o (§1 p.2). Roughly 2x API cost (§3.3.1 p.5).

## Relationship to CapAuth
A probabilistic detector at the tool boundary; closer to CapAuth's C1 (LLM judge) category than to C4. "Provable" refers to error bounds of the detector (§3.4 p.5-6), not to an authorization invariant. Useful as an example that non-cryptographic defenses report ASR on AgentDojo; not a competitor on the cryptographic contribution.
