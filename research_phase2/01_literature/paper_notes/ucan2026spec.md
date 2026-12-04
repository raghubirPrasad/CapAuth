> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# ucan2026spec: User Controlled Authorization Network (UCAN) Specification v1.0.0 (with Delegation, Invocation, Revocation sub-specs)

## Bibliographic data (verified from the documents)
- Main spec: "User Controlled Authorization Network (UCAN) Specification", Version 1.0.0. Editor: Brooklyn Zelenka. Authors: Irakli Gozalishvili, Daniel Holmgren, Philipp Krüger, Brooklyn Zelenka (README header, L1-13). https://github.com/ucan-wg/spec ; pinned commit `8072f3f23f451eaa1271269fe763aebcf294f4db` (2026-10-22, "Require canonical signatures (#211)").
- Delegation sub-spec: "UCAN Delegation Specification", Version 1.0.0; authors Zelenka, Holmgren, Gozalishvili, Krüger, Hugo Dias (L1-16). https://github.com/ucan-wg/delegation ; commit `1cb32dbc9d4d15a23bf9844a02515d760b81e816` (2026-07-08).
- Invocation sub-spec: "UCAN Invocation Specification", Version 1.0.0. https://github.com/ucan-wg/invocation ; commit `0f4c11325af6aca298b565cc19e90009d10e0197` (2026-07-08).
- Revocation sub-spec: "UCAN Revocation Specification v1.0.0-rc.1" (release candidate). https://github.com/ucan-wg/revocation ; commit `1235679bef2d74b7be46a6295e40184936247649` (2025-07-14).
- Commit ids/dates from the GitHub API (`commits?path=README.md&per_page=1`, queried 2026-12-04).
- Status: community specification (UCAN Working Group); not an IETF/W3C standard.
- Archived (fetched 2026-12-04 from raw.githubusercontent.com, branch main):
  - `papers/2026_Zelenka_UCAN_Spec_v1.0.0.md` sha256 `b349eece561c6ea6025ea0413905e9c62214b5dab1cd59d530730ffdee8a2dd2`
  - `papers/2026_Zelenka_UCAN_Delegation_v1.0.0.md` sha256 `172fa500c6251bd59b07ce7d016189ca421b6ebc85031e48b1a0aa907d735b58`
  - `papers/2026_Zelenka_UCAN_Invocation_v1.0.0.md` sha256 `e8cf4f617653efce3a8767ae67ea52b26c205ba76bccd3e9849b7ae37c44053b`
  - `papers/2025_Zelenka_UCAN_Revocation_v1.0.0-rc.1.md` sha256 `3ee0a978f3e176a4859195e8d043c1ac0d481fc7a4814184241d2d6179892e1e`
- Locators: section headings; Main = main spec, Dlg = delegation, Inv = invocation, Rev = revocation.

## Problem
- "trustless, secure, local-first, user-originated, distributed authorization scheme" with public-key verifiable, delegable capabilities; principals are DIDs (Main §Abstract, §Introduction). Positions itself as making SPKI/SDSI usable for web/native apps (Main §Introduction; §Related Work).

## Threat model
- Stated in pieces: interception (Main §FAQ "What prevents an unauthorized party ..."), replay (Main §Replay Attack Prevention; §FAQ), PITM - "UCAN does not have any special protection against person-in-the-middle (PITM) attacks" (Main §FAQ), confused deputy via namespace collisions (Main §Subject), no confinement (Main §Security Considerations).

## Mechanism
- Envelope: signature over a SigPayload = Varsig header + token payload (Main §Envelope). DAG-CBOR canonical encoding for signing; canonical signatures required, validators MUST reject non-canonical signatures (Main §Encoding).
- Capability = `subject × command × policy` (Main §Capability). Commands are `/`-delimited paths; delegating a command covers all nested sub-commands; `/` = everything (Dlg §Command).
- Delegation payload: `iss`, `aud`, `sub`, `cmd`, `pol`, `nonce`, optional `meta`, optional `nbf`, `exp` (nullable) (Dlg §Delegation Payload).
- Policy language: array of predicates (implicit AND) with jq-like selectors that MUST constrain the eventual invocation `args`; comparisons, glob `like`, `and`/`or`/`not`, quantifiers `any`/`all` (Dlg §Policy, §Validation).
- Principal alignment: each proof's `aud` MUST equal the next UCAN's `iss`, forming a chain back to the subject (Dlg §Principal Alignment).
- Invocation: signed by the invoker (`iss`), with `sub`, optional `aud`, `cmd`, `args`, `prf` (CIDs of the full delegation chain from root to invoker), `nonce`, `exp`, optional `iat` (Inv §Invocation Payload; §Proof Chains). "The Arguments MUST pass validation of the Policies on all of the UCAN Delegations in the Proofs field" (Inv §Arguments).
- Powerline (`sub: null`) delegates all future authority of a principal; flagged as powerful (Dlg §Powerline).

## Cryptography used
- Ed25519 (preferred), P-256, secp256k1; SHA-256; `did:key` (Main §Cryptosuite). CIDv1 with SHA-256 multihash over DAG-CBOR (Main §Content Identifiers).

## Authorization / authentication properties
- Self-certifying, no authorization server: "There is no Authorization Server (AS) that sits between requestors and resources" (Main §Inversion of Control).
- Holder binding via `aud` + signed invocation by the matching DID (Main §FAQ; Inv §Proof Chains).

## Delegation / attenuation
- Implemented, offline. "Each direct delegation MUST either directly restate or attenuate (diminish) its capabilities" (Main §Attenuation); "Every unique delegated capability MUST have equal or narrower capabilities from their delegator" (Main §Authority).
- Enforcement is by conjunction: all policies in the chain are evaluated against the invocation args (Inv §Arguments), and the chain's validity window is the intersection of all `nbf`/`exp` (Dlg §Time Bounds). We found no normative structural subset check between a delegation's `pol` and its parent's (our reading of Dlg §Policy and §Token Validation).
- Sub-delegation cannot be observed or prevented by the delegator: "UCANs do not offer confinement" (Main §Security Considerations).

## Proof of possession
- Implemented: the invocation is signed by the invoker whose DID must match the last delegation's `aud`, and it covers `cmd`, `args`, `nonce`, `exp`, `prf` (Inv §Invocation Payload). This binds the full arguments, like CapAuth's PoP.

## Revocation
- Implemented in an RC sub-spec, RECOMMENDED (not REQUIRED) in the lifecycle table (Main §Lifecycle). Revocation is an unforgeable message from an issuer in the chain that invalidates a specific delegation (path); block-list semantics; "SHOULD be considered the last line of defense", prefer expiry (Rev §Introduction, §Approach). Validators that learn of a revoked CID must invalidate it and its derivatives in memoized caches (Main §Memoized Validation).

## Replay
- Every UCAN must hash to a unique CID; executors track seen CIDs or monotonic nonces (Main §Replay Attack Prevention; §Nonce). Invocation `exp` "within a few minutes" RECOMMENDED (Inv §Expiration).

## Evaluation
- Not described (specification).

## Limitations (stated)
- No confinement; no PITM protection; revocation optional; powerline delegations; semantic validity requires the executor to check resource ownership at execution time (Main §Security Considerations, §FAQ; Dlg §Powerline).

## Relationship to CapAuth
- UCAN is the closest standards-track-like design to CapAuth's `ed25519` mode (our analysis):

  | UCAN | CapAuth |
  |---|---|
  | `iss`/`aud` DIDs, `aud(prev) = iss(next)` | parent holder key signs child grant; child carries `agt.pk` (SPEC §6.3) |
  | `sub` (resource owner) | `sub` principal id (SPEC §4.3); Eq. 4′ requires `sub(g′) = sub(g)` |
  | `cmd` path prefix | `tool`, `op` exact match (SPEC §5.2) |
  | `pol` predicates on args, all policies AND-ed at invocation | typed constraints; structural `⊑` checked per hop (D5), only leaf scope matched (D6) |
  | invocation signed by invoker, `prf` = full chain | `pop` over `enc(Req \ pop)` incl. chain (SPEC §4.4) |
  | CID uniqueness / nonce store | `rid` nonce cache + `ts` skew (D3, D7, D11) |
  | `nbf`/`exp` intersection | child window must lie inside parent's (Eq. 4′) and every link checked (D3) |
  | Revocation by issuer message, optional | Issuer-signed snapshots, mandatory and fail-closed (D4) |
  | DAG-CBOR canonical + canonical signatures | deterministic CBOR (RFC 8949 §4.2) + domain tags |
  | No AS | Issuer mints roots from the task policy (SPEC §4.1) |
- So the structure of CapAuth's Ed25519 chain mode is established practice (UCAN, Biscuit, AgentCap). Keep PRD §2.1's claim limited to the chameleon-hash hop mechanism and the controlled comparison.
- UCAN does not specify a maximum delegation depth field; CapAuth has `dmax` (SPEC §4.3, Eq. 4′). Small design difference (grep for "depth" and "chain length" in all four archived UCAN files found no match).
- Who sets scope (professor item 5): in UCAN the resource owner (subject DID) issues the root delegation. CapAuth's analogue is the issuer acting on the principal's task policy. In both, nothing in the token format stops an LLM-driven agent from requesting a broad delegation from a careless delegator; CapAuth closes this by deriving argument bounds from the policy and refusing widening (`capauth/policy.py:114`; `capauth/agent/delegation.py:7-8`).
