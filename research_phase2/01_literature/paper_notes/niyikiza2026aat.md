> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# niyikiza2026aat: Attenuating Authorization Tokens (AATs), IETF Internet-Draft

| Field | Value | Evidence |
|---|---|---|
| Name and revision | **draft-niyikiza-oauth-attenuating-agent-tokens-02** | datatracker API `doc/document/?name__contains=niyikiza` (rev 02, 2026-10-27) |
| Status | Internet-Draft, individual submission (group "none"), "Intended status: Standards Track", "Work in Progress". **Not an RFC; not an OAuth WG document.** | draft header lines 1-12; datatracker states `active`, `I-D Exists` |
| Date / expiry | 26 Oct 2026 / 29 Apr 2027 | draft header |
| Author | N. A. Niyikiza (Tenuo) | draft header |
| Length | 73 pages | datatracker `pages` |
| File | `papers/2026_Niyikiza_AttenuatingAgentTokens_draft02.txt` (sha256 a7e23c35…f0f2), from https://www.ietf.org/archive/id/draft-niyikiza-oauth-attenuating-agent-tokens-02.txt | this agent |

Line numbers below ("L") refer to that .txt file. PRD §1.1 description ("JWT tokens for agent delegation chains with a typed vocabulary for tool-argument constraints"): **confirmed** (abstract L14-28; §3.4 L957-1145).

## Problem
Multi-step agent workflows carry more authority than each step needs; prompt injection, hallucination or compromise can use the excess; RFC 8693 token exchange needs the AS at every hop and its `act` claim is informational only (§1 L176-200; §1.1 L317-330).

## Mechanism (four parts, §1 L241-262)
1. Capabilities as claims: RAR `authorization_details` entry of type `attenuating_agent_token`, mapping tool identifiers to argument constraint maps (§3.3).
2. Attenuation invariants I1-I6 (§4): I1 child `iss` = JWK thumbprint URI of parent `cnf.jwk` (L1419-1430); I2 depth monotonicity (L1431-1480); I3 TTL monotonicity; I4 capability monotonicity with structural subsumption (L1530-1698); I5 `par_hash` = SHA-256 of the parent's JWS signing input (L1699-1726); I6 PoP under leaf `cnf.jwk` (L1727-1744).
3. Chain linkage: each child signed by the parent's holder key and carries the parent hash.
4. Holder binding: every token names a holder key; each invocation carries a PoP JWT over tool and exact arguments.

## Cryptography
- MUST support Ed25519 (JWS alg "Ed25519", OKP JWKs); others MAY (L740-745). JWS compact JWTs; JCS (RFC 8785) for comparing argument values (L1069-1090).
- Algorithm allowlist and anti-confusion rules (§9.11 L3046-3084).
- CBOR encoding left to a companion (§1, Appendix D).

## Constraint vocabulary (§3.4, Table 2)
exact, range (with inclusive flags), one_of, not_one_of, contains, subset, wildcard, all, any. Path/URI normalization is **deliberately not core**; it must be a registered extension type (L966-972). Unknown constraint type -> deny (fail closed) (L1126-1131). Conservative subsumption: some semantically valid narrowings are rejected (§4.1 L1379-1384).

## Delegation
Offline derivation by any holder while `del_depth < del_max_depth`; implementations MUST accept MAX_DELEGATION_DEPTH ≥ 8 (L1469-1480). No `sub` claim: binding a key to a person is deployment-specific (L776-790).

## Proof of possession (§7)
PoP JWT signed by leaf holder: `jti`, `iat`, `aat_id`, `aat_hash` (binds to leaf), `aat_tool`, `hta` (arguments), optional `aat_aud`, `nonce` (§7.2 table, from L2077). jti tracking REQUIRED for side-effecting tools; replay window about twice the clock tolerance otherwise (§9.5 L2866-2900).

## Revocation
**None defined** (§9.8 L2973-2993): offline model trades revocation for verifiability; short lifetimes recommended; status list for root tokens possible; a companion may define enforcement-point revocation.

## Threats (§9.1)
- Mitigated: prompt injection leading to out-of-scope tools, hallucinated out-of-range arguments, confused deputy, escalation by sub-agents, replay of parent/intermediate tokens, grant-context substitution, PoP replay (L2646-2720).
- Not mitigated: malicious root issuer, compromised enforcement point, actions within authorized constraints, compromised holder key, **data exfiltration through authorized invocations** (L2722-2770). Prompt-injection mitigation holds "only while the holder private key is out of the model's reach" (L2652-2655).
- "Who sets scope": how a user's authority is reflected in a root token is left to deployments (L313-316); Mission-Bound Authorization is one profile for this (L465-476).

## Evaluation
None (protocol specification). Appendix E lists implementations: Tenuo (Rust, CBOR envelope, JWS of -02 in progress), Warden (Go, implements -01), Mission-Bound reference architecture (TypeScript, uses DPoP instead of the PoP JWT); byte-exact JWS test vectors published (Appendix E-F). Not checked independently.

## Relationship to prior work (as the draft states it, §1.3 L376-485)
Contrasts with Macaroons (HMAC, root secret, no holder key), SPKI/SDSI, Biscuit (public-key blocks, Datalog), UCAN, Transaction Tokens, identity chaining, draft-li delegated authorization (DPoP), draft-asor agent delegation chain, Mission-Bound Authorization; cites CaMeL for tool-boundary capability controls (L478-480; reference [CAMEL25] L3712).

## Relationship to CapAuth
Structurally the closest design to CapAuth's Ed25519 mode: Ed25519 holder-signed hops, depth and lifetime monotonicity, typed argument constraints with conservative subsumption, PoP over the exact call, audience checks, fail closed on unknown constraints. Differences: JSON/JWS vs deterministic CBOR; parent hash vs parent gid; no revocation vs CapAuth's fail-closed revocation view; no `sub`; depth ≥ 8 vs CapAuth chain ≤ 5. Point-by-point table in `closest_work_agents.md`.

Version caution: -02 "makes normative changes that break -01 implementations" (Appendix F). Any comparison must name -02.
