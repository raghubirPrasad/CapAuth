> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# south2025authdelegation: Authenticated Delegation and Authorized AI Agents (arXiv 2501.09674)

| Field | Value | Evidence |
|---|---|---|
| Authors | Tobin South, Samuele Marro, Thomas Hardjono, Robert Mahari, Cedric Deslandes Whitney, Dazza Greenwood, Alan Chan, Alex Pentland | arXiv abs page |
| Version | v1 only, 16 Jan 2025, cs.CY | arXiv abs; PDF p.1 stamp |
| Published version | "Position: AI Agents Need Authenticated Delegation", ICML 2025, PMLR 267, first page 82211 | proceedings.mlr.press/v267/south25a.html (title, conference, first page). Same work under a new title is an inference (same first author; AgentCap v2 ref [15] lists the PMLR version); the published text was NOT compared |
| File | `papers/2025_South_AuthenticatedDelegation.pdf` (arXiv v1, 23 pp., sha256 182c2697…1e6e) | this agent |

Bib keys: `south2025authdelegation_arxiv`, `south2025authdelegation_icml` in `refs_agents.bib`.

## Problem
Know on whose behalf an agent acts and limit what it may do; protect online services from scalable agent interaction (abstract; §2 p.2-4).

## Threat model
No formal threat model; a framework/position paper. Prompt injection is named as a reason natural-language scoping alone is insufficient (§4 p.8; §5.2 p.11).

## Mechanism (§3 p.5-7)
- Extend OpenID Connect / OAuth 2.0: user authenticates at the OpenID Provider, registers the agent, issues a delegation token (§3.2 p.6, Fig. 3).
- Three tokens: user ID-token (OP-signed); Agent-ID token (agent metadata, capabilities/limitations); **Delegation token signed by the human delegator**, referencing hashes of the other two, carrying scope, expiry/revocation endpoints, audit URLs (§3.3 p.7).
- W3C Verifiable Credentials as alternative or complement (§3.5 p.7).
- Scoping: prefer **resource scoping with structured permission languages** (e.g., XACML, SQL policies); an LLM may translate a natural-language instruction into a policy which **the user reviews and finalizes** (§4.4 p.9-10).
- Inter-agent scoping: agent B interprets agent A's scope statement and returns a structured interpretation for logging/approval (§4.4.1 p.10).

## Cryptography / delegation / PoP / revocation
Signatures by OP and by the user on the delegation token (§3.3 p.7); revocation endpoints mentioned as a token field; no PoP mechanism specified; multi-hop agent-to-agent attenuation is described informally (§4.4.1), not as a verifiable chain.

## Evaluation
None (no experiments). Appendix use-case sketches with delegation credential, enforcement and audit steps (pp. 21-22).

## Limitations (authors §5.1-5.2 p.10-11)
OIDC centralization; LLM translation of NL to policy can be wrong; prompt injection can push an LLM to produce over-broad policies; contextual drift; reliance on third parties to enforce.

## Relationship to CapAuth
- Supports CapAuth's design choice on the professor's point 5: the paper argues scope should be a structured, user-approved resource policy, with any LLM translation reviewed by the human (§4.4 p.9-10). CapAuth's per-task YAML policy (SPEC §4.1) is the "structured, auditable" artefact; CapAuth does not implement the user-review step (the corpus policies are authored by the team).
- Identity-centric (who acts for whom) where CapAuth is capability-centric (what the call may do); CapAuth's `sub` field and equal-`sub` rule in Eq. 4′ (`capauth/delegate.py:15`) is the only identity element.
