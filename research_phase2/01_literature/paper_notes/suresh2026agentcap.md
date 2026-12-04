> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# suresh2026agentcap: AgentCap (arXiv 2611.00729)

| Field | Value | Evidence |
|---|---|---|
| Title | AGENTCAP: Capability-Based Runtime Authorization for Secure LLM Agent Execution | arXiv abs page; PDF p.1 |
| Authors | Aravinda Kashyap Kabbinamakki Suresh, Peng Gao (Virginia Tech) | PDF p.1 |
| Versions | v1 31 Oct 2026; **v2 3 Dec 2026 (yesterday)** | arXiv submission history |
| Venue | arXiv comment: "Accepted at the Third Workshop on Agents in the Wild, NeurIPS 2026 (non-archival)"; PDF p.1 footer "NeurIPS 2026. Workshop: Agents in the Wild" | arXiv abs; v1 PDF p.1 |
| Files | `papers/2026_Suresh_AgentCap_v1.pdf` (sha256 a6e111ff…e027), `papers/2026_Suresh_AgentCap_v2.pdf` (sha256 d545a1f8…24e8) | this agent |
| Code | No code link found in either PDF (grep for github/code/available) | UNVERIFIED whether code is released |

Existence and match with PRD §1.1: **confirmed**. Title, Virginia Tech affiliation, Ed25519-signed JWT, delegation chains with decreasing depth, expiry/revocation/agent-identity checks at a gateway, AgentDojo + InjecAgent, Progent baseline: all present (v2 §3.1 p.3, §3.4 p.5, §4.1 p.6).

## v1 to v2 changes (matters for any number we quote)

| Item | v1 (31 Oct) | v2 (3 Dec) | Evidence |
|---|---|---|---|
| Utility under attack vs native | "within 11.86 points" | "within 4.18 points"; added to abstract | v1 §4.3 p.7; v2 abstract, §4.3 p.7 |
| InjecAgent utility under attack (AgentCap) | 62.24% (GPT-4o), 65.37% (GPT-5.4) | 69.92% for both models | v1 §4.3 p.7; v2 §4.3 p.7 |
| InjecAgent clean-utility drop | 11.7 and 5.9 points | 3.9 and 2.0 points | v1 p.8; v2 p.7 |
| Progent baseline | "both models" | GPT-4o only | v1 §4.1 p.7; v2 §4.1 p.6 |
| Fig. 3 caption vs Progent | "achieves lower ASR than Progent" | "matches Progent's ASR" | v1 p.8; v2 p.8 |
| Limitations | memory provenance, policy synthesis, cross-domain delegation | adds "evaluation against adaptive attackers" | v1 §6 p.9; v2 §6 p.9 |

Unchanged in both: AgentDojo GPT-4o ASR 45.63% to 5.09%, utility under attack 73.61% to 74.88%; GPT-5.4 ASR 33.23% to 0.00%; InjecAgent GPT-4o ASR 23.24% to 8.63%, GPT-5.4 11.95% to 0.00%; Progent 68.04% clean / 59.64% under attack vs AgentCap 78.35% / 74.88% (v2 §4.3 p.7). **Cite v2 and say so.**

## Problem
Agents collapse "select an action" and "is it authorized"; standing (session) authority lets indirect prompt injection turn influence into effects (v2 §1 p.1-2).

## Threat model (v2 §2 p.2-3)
- Adversary controls retrieved content, tool outputs and inter-agent messages; model may propose any call/arguments.
- Trusted: policy engine, MCP wrapper, authorization gateway, keys, transport; adversary cannot forge signatures or bypass the mediated interface.
- Policy, provenance labels and outcome labels are deployment-supplied configuration, "not facts inferred from the model" (p.3). Guarantee is conditional on a correct policy.

## Architecture and mechanism
- MCP wrapper (agent's tool interface) -> policy engine (issues capability per proposed call) -> authorization gateway (verifies before forwarding to MCP server) (§3 p.3, Fig. 1 p.4).
- Token tuple: id, agent, action, resource, declared intent, session, trust score at issuance, issue time, expiry, call budget, prerequisite set, deny-combination groups, audit-record reference (§3.1 p.3).
- **Issuance is per request**: seven conjunctive conditions: agent not sandboxed; tool in catalog; protected arguments have acceptable provenance; declared intent in the capability's whitelist; trust above threshold; prerequisites held in the session; no forbidden combination (§3.2 p.3-4).
- Intent is model-supplied and explicitly "not a trusted assertion"; it binds the call to a pre-authorized purpose (§3.2 p.4).
- Argument provenance: `bound_params` arguments are rejected when their support comes only from untrusted fields (§3.2 p.4). This is a taint-style check, policy-labelled per field.
- Declarative policy language with grant / deny_combination / delegation / on_trust / workflow blocks; grammar App. A.1 (§3.3 p.4-5, Fig. 2 p.5).
- Trust score t in [0,1] with multiplicative decay on anomalies; thresholds revoke and sandbox (§3.5 p.5-6; defaults t0=0.8, d=0.3, r=0.01).
- Static surface analyzer over capability pairs, finds exfiltration paths and unreachable capabilities (§3.7 p.6, §4.5 p.8).

## Cryptography
- Ed25519 signature over the claims, encoded as JWT; offline verification of signed claims (§3.1 p.3).
- Delegation hops "signed by the delegator over every field except the signature itself" (§3.4 p.5). Which key signs a hop (delegator's own key vs policy engine) is not specified in the text read: UNVERIFIED.
- No chameleon/trapdoor or HMAC chain: a case-insensitive grep of both extracted PDFs for chameleon, trapdoor, HMAC, macaroon, possession, DPoP, nonce, replay finds only the Macaroons reference [2] (v1 p.10, v2 p.9).

## Delegation (§3.1 p.3, §3.4 p.5)
- Child ⊑ parent iff a′ = a, r′ = r, b′ ≤ b, e′ ≤ e, d′ < d. **Action and resource are preserved, not narrowed**; only budget, expiry and depth attenuate.
- Session-bound; delegation rule must name from-type and to-type agent types; widening requests are "malformed".
- Verification walks leaf to root, checks each hop signature, attenuation against a parent snapshot, revocation at every hop; "never trusts a cached 'was valid' state" (§3.4 p.5).

## Proof of possession
Gateway checks "presenting-agent identity" (§3.1 p.3). The paper does not describe a per-request signature by the holder key: the words possession, DPoP, nonce and replay do not occur in either version (grep above). **UNVERIFIED** whether holder binding is cryptographic or an identity lookup, and whether request replay within the budget/lifetime is prevented other than by the call budget.

## Revocation
Online state at the gateway: expiry, revocation, remaining budget checked per call (§3.1 p.3); trust-triggered revocation (§3.5). No statement about what happens when revocation state is unavailable (fail-open/closed): UNVERIFIED.

## Evaluation (v2)
- AgentDojo v1.2.2 full suite: 97 benign tasks, 949 attacked instances; InjecAgent all 1,054 attacked + 51 constructed clean instances (§4.1 p.6).
- Models: GPT-4o (temperature 0), GPT-5.4 (default sampling, reasoning effort none); single run per condition, point estimates, no variance (§4.1 p.6).
- Policies hand-written per domain from tool schemas and task descriptions, frozen before runs (§4.2 p.7).
- Numbers: see table above (§4.3 p.7, Fig. 3 p.8). Residual GPT-4o successes attributed to text-only goals, unbound arguments, unlabeled fields (§4.3 p.7).
- Mechanism scenarios 1-5 (scoping, containment, delegation, mutual exclusion, confused deputy): all attempted unauthorized executions blocked; 593-test suite (§4.4 p.7-8).
- Overhead (10,000 iterations, median): issuance 66.9 µs, verification 79.9 µs, three-level chain 151.4 µs (§4.6 p.8). Hardware not stated in the text read.

## Limitations (stated and observed)
- Stated: adaptive attackers not evaluated; memory provenance; policy synthesis; cross-domain delegation (§6 p.9).
- Observed: single run, no CIs; frontier closed models only; delegation cannot narrow resource; PoP mechanism unspecified; benchmark policies written by the authors (risk of fitting to the benchmark despite the freezing claim).

## Relationship to CapAuth
Closest prior work to C4. Point-by-point comparison in `closest_work_agents.md`. Short version: both use Ed25519-signed, short-lived, depth-bounded attenuating chains checked outside the model; AgentCap adds intent, provenance (taint), prerequisites, mutual exclusion, budgets, trust containment and standard-benchmark results; CapAuth adds typed argument constraints with a sound subset relation that can narrow resource and arguments on delegation, an explicit per-request PoP signature, nonce-based replay protection, fail-closed revocation staleness, a broker-to-adapter MAC, a chameleon-hash hop mode, and a five-condition controlled comparison.
