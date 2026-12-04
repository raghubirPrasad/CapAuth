> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# costa2025fides: FIDES, "Securing AI Agents with Information-Flow Control" (arXiv 2505.23643)

| Field | Value | Evidence |
|---|---|---|
| Authors | Costa, Köpf, Kolluri, Paverd, Russinovich, Salem, Tople, Wutschitz, Zanella-Béguelin | arXiv abs |
| Versions | v1 29 May 2025; v2 3 Sep 2025 | arXiv abs |
| Venue | A NeurIPS 2026 poster page with this title exists (neurips.cc/virtual/2026/poster/152696); AgentCap cites it as NeurIPS 2026. Proceedings entry not checked | neurips.cc page title; AgentCap v2 ref [10] |
| File | `papers/2025_Costa_FIDES.pdf` (arXiv v2, 40 pp., sha256 5fa1de19…8813) | this agent |
| Depth of reading | intro, §4.1-4.3, contribution bullets; evaluation tables not transcribed | |

## Problem / threat model
Prompt injection in agent planners; formal model of planners; which properties dynamic taint tracking can enforce (abstract; §2.1 p.3; §3 p.4).

## Mechanism
- Confidentiality and integrity labels (product lattice, Fig. 2 p.6-7) propagated through messages, tool calls and results (Alg. 5 p.7).
- Policies on tool calls expressed over labels: **P-T trusted action** (tool may be called only if the decision context is all trusted) and **P-F permitted flow** (egress only to permitted readers) (§4.3 p.8).
- Novel primitives: store tool results in variables to hide them from the planner; constrained inspection to reveal selectively (§5.1-5.2 p.10-11).

## Crypto / delegation / PoP / revocation
None.

## Evaluation (AgentDojo; as stated in the contribution list, p.2-3)
With policy checks FIDES stops all prompt-injection attacks in AgentDojo; with o1, o3, o4-mini it completes about 16% more tasks than a basic planner, 24% with prompt tuning. Exact tables (§8 p.15-17) not transcribed.

## Relationship to CapAuth
Taint/label-based alternative to CapAuth's scope-based control; P-T is essentially the rule of draft-correa §5 (refuse consequential actions in a tainted context). It addresses CapAuth's acknowledged gap (no provenance, residual E7). Could inform a "taint-aware arguments" extension; nothing in CapAuth implements it.
