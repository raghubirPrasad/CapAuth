> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# biscuit2025spec: Biscuit, a bearer token with offline attenuation and decentralized verification (specification)

## Bibliographic data (verified)
- Title (as in the document): "Biscuit, a bearer token with offline attenuation and decentralized verification". Specification file `SPECIFICATIONS.md` in the Eclipse Biscuit repository, https://github.com/eclipse-biscuit/biscuit/blob/main/SPECIFICATIONS.md. Format section: "This is the format for the 3.x version of Biscuit" (spec, "# Format" section). No author list is given in the file.
- Version pinned: last commit touching the file is `3bf6eb582aa8dc9a35b5bd650b0fbda60a8bb472`, committed 2025-10-21 ("backport fixes from biscuitsec.org") (GitHub API commits?path=SPECIFICATIONS.md, queried 2026-12-04). Permanent URL: https://github.com/eclipse-biscuit/biscuit/blob/3bf6eb582aa8dc9a35b5bd650b0fbda60a8bb472/SPECIFICATIONS.md
- Status: community specification of an open-source project (Eclipse Foundation hosting per the repository name); not an IETF/W3C standard. Formal standards status: Not applicable.
- Archived: `research_phase2/01_literature/papers/2025_EclipseBiscuit_Specification.md`, sha256 `7136e609db23fbe954594413b2c7f30b8f91dba1008950491da41a58aa9a69c7`, source https://raw.githubusercontent.com/eclipse-biscuit/biscuit/main/SPECIFICATIONS.md (fetched 2026-12-04; identical to the commit above at fetch time).
- Locators: section headings of the spec, with line numbers in the archived file (L<n>).

## Problem
- A bearer token that supports offline attenuation, can be verified by anyone with the root public key, and carries a logic-based authorization language; small enough for cookies (Introduction, L3-9).

## Threat model
- Not stated as a formal model. Implicit: token holders may try to widen rights by adding blocks (Scopes section, L251-272); tampering is detected by signatures (Overview, L35-46).

## Mechanism
- Token = list of blocks. Block 0 ("authority") states rights as Datalog facts/rules; later blocks add checks that must all succeed (Overview, L37-42; Checks, L303-322).
- Authorizer supplies ambient facts (resource, operation, time, IP, revocation lists), its own checks, and ordered allow/deny policies; no matching policy = deny (Authorizer L616-622; Allow/deny policies L403-413; Authorizing L658-676).
- Scopes: by default a block's rules see only authority-block facts, its own facts, and authorizer facts, so a later block cannot add rights (Scopes, L251-272); `trusting` annotations can widen trusted origins (Scope annotations, L274-301).
- Datalog without negation (Semantics, L57-63); `reject if` exists from v3.3 and `check all` from v3.1 (Checks, L318-320).
- Third-party blocks signed by an external key, bound to the previous block signature (Appending a third-party block, L1188-1231).

## Cryptography used
- Public-key signature chain: each block contains serialized Datalog, the next public key, and a signature by the previous key; the token carries the private key of the last public key (`nextSecret`) so a holder can append, or a final signature to seal (Cryptography, L798-805).
- Algorithms: Ed25519 (default, RFC 8032 encodings) and ECDSA P-256 with SHA-256 (Algorithms L807-847).
- Signed payload v1 uses ASCII domain labels ("\0BLOCK\0", "\0VERSION\0", "\0PAYLOAD\0", "\0ALGORITHM\0", "\0NEXTKEY\0", "\0PREVSIG\0", "\0EXTERNALSIG\0") (Version 1, L885-923).
- Serialization: Protocol Buffers (Introduction L7-8; Format L689).

## Authorization / authentication properties
- Decentralized verification with the root public key only (Introduction; Deserializing the token L624-634: authorizer must check the authority block key is the expected root key).
- Authentication of the bearer: none (bearer token by design, title and Introduction).

## Delegation / attenuation
- Implemented, offline: "The holder of a biscuit token can at any time create a new token by adding a block with more checks" and cannot remove blocks without invalidating signatures (Overview, L40-42). Ephemeral key pair per attenuation step (Overview, L47-48; Signature (appending) L951-986).
- Sealing prevents further attenuation (Overview L50; Signature (sealing) L1036-1062).
- Attenuation is enforced by evaluation (every check in every block must pass), not by a structural subset check between blocks.

## Proof of possession
- Not described. The token includes `nextSecret`, so possession of the token is sufficient to use and attenuate it (Cryptography L800-805; Signature (one block) token layout L925-949).

## Revocation
- Partial support: each block's signature is its revocation identifier, exposed to the authorizer as `revocation_id(index, bytes)` facts (Revocation identifiers, L651-656). Distribution of revocation lists is left to the deployment (Authorizer, L620 "revocation lists" as ambient data).

## Evaluation
- Not described in the spec (sample tokens for conformance at `samples/`, Test cases L1237-1240).

## Limitations
- Bearer: stolen token = full use, including further attenuation.
- Revocation distribution unspecified.
- Correctness of attenuation depends on the scope rules of the Datalog engine (Scopes) and on the authorizer supplying correct ambient facts.

## Relationship to CapAuth
- Closest public-key analogue of CapAuth's `ed25519` chains (SPEC §6.3): both are signature chains verifiable with only the issuer public key (Biscuit root key; CapAuth pinned `kid → pk_iss`, SPEC §6.2, §6.6).
- Key difference 1, holder binding: Biscuit hands the next private key to the holder inside the token (bearer); CapAuth puts the holder's public key `agt.pk` in the signed grant and keeps the private key in the runtime, then requires PoP per request (SPEC §4.3, §4.4, §6.3; D10). In E6 terms Biscuit would behave like `C4:macaroon` on the `missing-pop`/`foreign-pop` rows (our inference; Biscuit not run).
- Key difference 2, attenuation check: Biscuit enforces attenuation by evaluating all block checks at authorization time; CapAuth checks a structural subset relation between consecutive grants (Eq. 4′, SPEC §5.3, §7 D5; `capauth/delegate.py:13-28`) and then matches only the leaf scope (D6). Both are sound designs; CapAuth's gives a per-hop `E_WIDEN` reason code.
- Key difference 3, expressiveness: Biscuit's Datalog with authorizer-provided facts is far more expressive than CapAuth's six constraint types (SPEC §5.1). CapAuth's restricted language is what makes the conservative subset relation decidable and property-testable (P1).
- Domain separation: both use fixed ASCII labels in signed payloads (Biscuit v1 payload L885-923; CapAuth tags `capauth/encoding.py:6-15`).
- Revocation ids: Biscuit revokes by block signature; CapAuth by random `gid` per grant with ancestor-covers-descendant semantics (SPEC §4.3, D4).
- Use in the write-up: Biscuit is a direct answer to professor item 4 and evidence that offline public-key attenuation is established practice, so PRD §2.1 is right not to claim it.
