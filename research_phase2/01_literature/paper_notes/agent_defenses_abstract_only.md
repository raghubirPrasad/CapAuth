> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Agent defenses verified at abstract level only

Existence, title, authors, version dates and abstract were checked on the arXiv abstract page on 4 Dec 2026. **Full texts were not read; no PDF downloaded.** Do not cite any detail beyond what is listed here without reading the paper.

| Citekey | arXiv / venue | What the abstract says | Relation to CapAuth |
|---|---|---|---|
| zhong2025rtbas | 2502.08966 (v2 14 Feb 2025); no venue on page | RTBAS adapts information-flow control to tool-based agents; two dependency screeners (LM-as-a-judge, attention saliency); asks the user only when integrity/confidentiality cannot be ensured; on AgentDojo "prevents all targeted attacks with only a 2% loss of task utility when under attack". | IFC + selective user confirmation; cited by AgentCap and DelegateGuard as label-flow prior work. CapAuth has neither. |
| beurerkellner2025designpatterns | 2506.08837 (v3 27 Jun 2025); no venue on page | Set of design patterns for agents with provable resistance to prompt injection, trade-off analysis and case studies. | Pattern catalogue that includes the plan-then-execute and dual-LLM family; CapAuth is closest to a least-privilege/tool-boundary pattern (the specific pattern names are not verified here). |
| wang2026agentspec | 2503.18666; journal-ref "Proc. ICSE'26, pages 2938-2950. ACM, 2026" | DSL of triggers, predicates and enforcement actions for runtime constraints on agents (code, embodied, autonomous driving); >90% unsafe code-agent executions prevented; rules can be LLM-generated (o1). | Runtime rule enforcement without credentials; safety rather than authorization. |
| kim2025pfi | 2503.15547 (v2 21 Apr 2025); no venue on page | Prompt Flow Integrity: agent isolation, secure untrusted-data processing, privilege-escalation guardrails. | Same problem framing (privilege escalation through prompts); no cryptographic credential in the abstract. |
| wang2025agentarmor | 2508.01249 (v3 18 Nov 2025); no venue on page | Converts agent runtime traces to CFG/DFG/PDG and enforces policies with a type system; AgentDojo ASR reduced to 3% with 1% utility drop. | Program-analysis IFC over traces; complementary to CapAuth. |

Cited by the papers read but not verified by this agent (do not cite from these notes): MiniScope (arXiv 2512.11147), ClawGuard (2604.11790), ScopeGate / "Capability Gates Are Not Authorization" (2606.28679), Agentic JWT (2509.13597), SAGA (NDSS 2026), Agent Security Bench (ICLR 2025), MCP Security Bench, MCPTox. Source: AgentCap v2 reference list p.9-11; CAPMAS §3 p.4. These are leads for the next literature round.
