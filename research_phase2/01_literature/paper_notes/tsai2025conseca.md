> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# tsai2025conseca: Conseca, "Contextual Agent Security: A Policy for Every Purpose" (arXiv 2501.17070, HotOS 2025)

| Field | Value | Evidence |
|---|---|---|
| Authors | Lillian Tsai, Eugene Bagdasarian | arXiv abs |
| Venue | Workshop on Hot Topics in Operating Systems (HotOS) 2025 | arXiv comment; PDF p.1 footer. ACM DL record NOT checked |
| Versions | v1 28 Jan 2025; v2 29 Jan 2025; v3 17 Apr 2025 | arXiv abs |
| File | `papers/2025_Tsai_Conseca.pdf` (arXiv v3, 10 pp., sha256 717806ae…5e83) | this agent |

## Mechanism (§3 p.2-4)
- A policy-generator LLM sees only the user task and **trusted context** and writes a just-in-time, task-specific policy with human-readable rationales (§3.1-3.2 p.3).
- A deterministic enforcer checks every proposed action against that policy (§3.3 p.3).
- Prototype: Python library `set_policy(task, trusted_ctxt)` and `is_allowed(cmd, policy)`; constraints per API call (may execute, boolean argument constraint, rationale); Gemini 1.5 Pro planner issuing bash commands over filesystem and email tools (§4 p.4).

## Crypto / delegation / PoP / revocation
None.

## Evaluation
Proof-of-concept and case studies (§4-5 p.4-5); no benchmark numbers found in the parts read.

## Relationship to CapAuth
Like Progent, the scope is written by an LLM (from trusted context only). The professor's point 5 says scope must come from the user or a fixed trusted policy, never the LLM; Conseca's answer is "an LLM that only sees trusted context, with auditable rationales". CapAuth takes the stricter position (fixed per-task policy file). Worth one line in the discussion of scope origin.
