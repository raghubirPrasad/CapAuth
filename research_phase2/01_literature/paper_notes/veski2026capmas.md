> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# veski2026capmas: CAPMAS (arXiv 2609.06500)

| Field | Value | Evidence |
|---|---|---|
| Title | CAPMAS: Capability-Based Delegation of Privileges in Multi-Agent Systems | PDF p.1 |
| Authors | Rasmus Moorits Veski (EPFL / Swisscom), Rachid Guerraoui (EPFL), David Froelicher (Swisscom) | PDF p.1 |
| Version | v1, 6 Sep 2026, cs.MA | arXiv abs; PDF p.1 stamp |
| Venue | none stated | arXiv abs |
| File | `papers/2026_Veski_CAPMAS.pdf` (20 pp., sha256 fb807f76…73ef9) | this agent |
| Code | "All experiment code is publicly available, see §12" (p.9); link not copied | UNVERIFIED link |

Existence and match with PRD §1.1 (listed by name only): **confirmed**. Content: Macaroon-based delegation for multi-agent systems plus ML-based scoping; not a prompt-injection defense evaluated on agent benchmarks.

## Problem
Multi-agent workflows either pass the user's full token (over-privilege) or call the IAM for every hop (RFC 8693 latency) (§1 p.1-2, Fig. 1 p.2).

## Threat model (§5 p.5)
- Deterministic infrastructure (IAM, services, agent code) **honest-but-curious**; agents propagate tokens correctly and do not forge identities.
- Untrusted: LLM reasoning and external inputs; users may attempt prompt injection.
- Main threat: privilege escalation through non-deterministic execution (hallucination, injection).
- Malicious agents only discussed as extensions (§8 p.9).

## Mechanism
- **Who sets scope**: a contrastively trained text encoder maps the NL query to the top-k privileges by similarity, bounded by the user's existing privileges; these become root Macaroon caveats (§1 p.2; §6.4 p.8). So scope is set by an ML retriever, not by the user and not by a generative LLM.
- Macaroon caveats: deterministic (rid, iss, exp, aud, agent_id, permit) and traceability (query, reasoning) caveats (§6.1 p.5-6). Agents append `permit` caveats; effective privilege = intersection (§7 p.8).
- Final service call is verified by the IAM, which recomputes the HMAC chain, checks caveats, and runs a heuristic "semantic check" of intent vs request (§6.3 p.7-8, Steps 10.1-10.3).

## Cryptography
HMAC-SHA chained Macaroons (Birgisson et al.); only the IAM holds the root secret and can verify (§2.1 p.3; §8 p.9). Baselines: RFC 8693 and "Signed Nested" Ed25519 tokens (§8 p.9; §10.2 p.10).

## Delegation, PoP, revocation
- Offline attenuation by appending caveats (§2.1 p.3).
- **No PoP**: Macaroons are bearer tokens; impersonation and silent forwarding by malicious agents are acknowledged; mitigations proposed (sidecar proxy appending authenticated caveats; asymmetric chains such as Biscuit) but not built (§8 p.9).
- Revocation: IAM invalidates a token's `rid` because final execution routes through the IAM (§7 p.9).

## Evaluation
- Micro-benchmark vs RFC 8693 and Signed Nested: "30 times faster delegation operations, 2 times less delegation-oriented latency and up to 3 times lower bandwidth" (abstract; Table 1 p.10; Fig. 3 p.11). Root caveat 193 B, attenuation caveat ~119 B vs 221/139 B JWT (§10.2 p.10). Network cost simulated with a fixed 20 ms per hop (p.10).
- Semantic scoping on ASTRA and XLAM datasets: over 90% perfect privilege-bundle retrieval in ~17 ms on schemas with >3,100 endpoints; 99.5% fewer privileges than propagating all (abstract; §10.4 p.11-12).
- LangGraph prototype; no AgentDojo/InjecAgent attack evaluation found (grep: none).

## Limitations (authors §11 p.13)
Plaintext caveats leak query and reasoning; top-k threshold is a hard bound that trades utility for security; IAM is a single point of trust and failure.

## Relationship to CapAuth
- Same: attenuable delegation verified at a trusted point; HMAC chain = CapAuth's `macaroon` mode (SPEC §6.5, `capauth/chains/macaroon.py`); CAPMAS reports the same speed-vs-holder-binding trade-off CapAuth's E3/E6 are designed to measure.
- Different: CAPMAS derives the root scope from the NL query with a learned retriever; CapAuth takes it from a fixed task policy file (SPEC §4.1). CAPMAS caveats are strings (`permit:...`), not typed argument constraints. CAPMAS has no holder binding; CapAuth requires PoP in Ed25519 and chameleon modes (D10).
- Useful as related work for the professor's "who sets the scope" point: an example of automated scoping that is not a generative LLM.
