> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# birgisson2014macaroons: Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud

## Bibliographic data (verified)
- Arnar Birgisson, Joe Gibbs Politz, Úlfar Erlingsson, Ankur Taly, Michael Vrable, Mark Lentczner. "Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud". Proceedings of the 2014 Network and Distributed System Security Symposium (NDSS '14), San Diego, CA, USA, 23-26 February 2014. Internet Society. ISBN 1-891562-35-5. DOI 10.14722/ndss.2014.23212.
- Evidence: Crossref record for DOI 10.14722/ndss.2014.23212 (title, six authors, container "Proceedings 2014 Network and Distributed System Security Symposium", publisher Internet Society, year 2014; queried 2026-12-04); PDF p. 1 footer ("NDSS '14, 23-26 February 2014, San Diego, CA, USA", "ISBN 1-891562-35-5"). The PDF footer prints a placeholder "http://dx.doi.org/OETT"; use the Crossref DOI instead.
- Archived: `research_phase2/01_literature/papers/2014_Birgisson_Macaroons.pdf` (16 pages per pypdf), sha256 `faea0d28bc33a27d625aee6ba6111c464419abf161ba3a09f9d82db4e6245c59`, source https://www.ndss-symposium.org/wp-content/uploads/2017/09/04_3_1.pdf
- Page numbers below are the printed page numbers (they match the PDF page index).

## Problem
- Cloud sharing relies on pure bearer tokens (cookies, API keys, OAuth tokens, unlisted URLs) that grant unconditional authority; public-key credential systems (SPKI/SDSI etc.) are expressive but costly and rarely deployed (pp. 1-2, §I-§II).
- Goal: bearer-token efficiency plus decentralized attenuation, delegation and contextual confinement (p. 1, §I last paragraph).

## Threat model
- Eavesdropping and token theft on the Web; credentials passed between protection domains (p. 1-2). Security stated symbolically: verifiable integrity, secrecy of intermediate keys, inability to remove caveats (§IV-D, p. 8).
- Protocol-level analysis is left to deployments; target services learn intermediate signatures and discharge root keys during verification (§IV-D, p. 9).

## Mechanism
- A macaroon = (optional location hint, identifier, list of caveats, signature) (Fig. 7, p. 6).
- Chained MAC: sig_0 = MAC(K_root, id); each caveat c_i gives sig_i = MAC(sig_{i-1}, c_i); only the terminal value is carried (§III, p. 4; §IV, p. 6 "nested chained-MAC").
- First-party caveats: predicates checked by the target in the request context (time, chunk range, operation, client IP; Fig. 3-4, pp. 4).
- Third-party caveats: caveat identifier (encrypted root key + predicate for the third party) and verification-key identifier (the same root key encrypted under the current signature); discharged by a separate discharge macaroon, bound to the request macaroon (Fig. 5-6, pp. 5; §IV-A, p. 6).
- Verification at the target: rebuild the HMAC chain from K_root, find discharges for all third-party caveats, evaluate every first-party predicate (§III, p. 5).

## Cryptography used
- HMAC (HMAC-SHA-256 measured; truncation to 128 bits suggested, §III p. 4), authenticated encryption for caveat identifiers (López-Alt proofs, ref. (40), §IV-D p. 8). Optional public-key variant sketched in §V-H (p. 11).

## Authorization / authentication properties
- Integrity and unforgeability from HMAC as a PRF (§IV-D, p. 8).
- "Macaroons are credentials, not capabilities": possession is necessary but not sufficient, because contextual caveats must also hold (§VIII, pp. 13-14).

## Delegation / attenuation
- Implemented and offline: any holder derives a narrower macaroon by appending caveats, without contacting the target or a proxy (Fig. 2, p. 3; §II-A p. 3). The paper contrasts three patterns: proxying, target re-minting, and holder derivation (Fig. 2, p. 3) - RFC 8693 token exchange is the "re-minting" pattern.
- Caveats are conjunctive; adding caveats can only narrow (p. 3 "all the caveats' predicates must hold"). Disjunction discussed as an extension (§V-F, p. 10).

## Proof of possession
- Bearer by default (Abstract; §II p. 2 "principals may gain authority simply by gathering macaroons").
- Holder-of-key obtainable through third-party caveats whose discharges require key proofs (§II-A footnote 3, p. 3) or a structural caveat demanding a signed message verifiable by public key P (§V-G, pp. 10-11). Partial support, not the default.

## Revocation
- Discussed (§II p. 3; §V-E p. 10): very short lifetimes, freshness caveats, external state (whitelist/blacklist DB, epoch counters), third-party revocation-check caveats shared across many macaroons; versioning of service operations with default-deny for new operations.

## Evaluation
- Microbenchmarks (Table I, p. 12): HMAC-SHA-256 2.8 µs vs RSA-1024 sign 458 µs, keygen 54000 µs (OpenSSL 1.0.1c, 2.33 GHz Core2).
- Macaroon primitives (Table II, p. 12): mint 16.0 µs, add caveat 54.9 µs, verify 96.3 µs in Python 2.7.2; JS/Chrome and Node.js also measured.
- End-to-end image-sharing app (§VII-B, p. 13): ~470 µs added per request for a macaroon with four caveats (Node.js); ~3 ms third-party discharge overhead per image access.
- Compares with OAuth2: per-access fine-grained OAuth tokens would need redirect round trips; practice falls back to long-lived broad tokens (§VII-B, p. 13).

## Limitations (stated)
- HMAC macaroons are verifiable only by the target that holds the root key; the root key allows arbitrary modification, so it cannot be shared (§IV-D, p. 9; §II p. 3).
- Caveat semantics are application-defined; a common caveat library is needed (§V intro, p. 9).
- Public-key variant costs more (minting key pairs) (§V-H p. 11; §VII-A p. 12).
- "macaroons have no real advantage other than their efficiency and ease of adoption" compared with SPKI/SDSI-style systems (§II-A, p. 3).

## Relationship to CapAuth
- CapAuth `macaroon` mode follows this paper (SPEC §6.5; PRD §3 G2 "HMAC macaroon chains (P1)"):
  - root tag `HMAC-SHA256(k_root, "capauth/mac-root/v1" ‖ enc(g_0))`, hop tag `HMAC-SHA256(tag_{i-1}, "capauth/mac-hop/v1" ‖ enc(g_i))` (SPEC §6.5; `capauth/chains/macaroon.py:20-24`). Each child grant body plays the role of a first-party caveat set; Eq. 4′ is still enforced on the bodies (D5).
  - Only the leaf tag travels; parent tags are blanked so a holder cannot drop its own link and regain the parent's scope (`capauth/chains/macaroon.py:1-5` docstring, `29-35`). This matches the paper: each macaroon carries only the terminal HMAC (§III p. 4).
  - No holder binding: `verify_pop` returns True (`capauth/chains/macaroon.py:47-48`), matching the paper's bearer default.
  - No third-party caveats in CapAuth (not needed for the experiments; Not implemented).
- Measured consequence (aggregate, `results/20261129-1310-e6b0d11/tables/e6_matrix.csv`): `C4:macaroon` allows `A8,missing-pop`, `A8,foreign-pop`, `A7,captured-fresh-rid`; all other C4 modes deny with `E_POP`. This is the expected exception in PRD §4 acceptance criterion 2 / SPEC §16.
- Cost floor (aggregate, `results/20261129-1310-e6b0d11/tables/e3.csv`, medians, µs, this machine, run at commit e6b0d11): mint per hop at depth 1: macaroon 30.8, ed25519 54.2, ch-ec 51.9, ch-dl 22718.9; warm `decide()` at depth 1: macaroon 123.8, ed25519 353.0, ch-ec 384.2, ch-dl 155622.1. Consistent with the paper's "orders of magnitude cheaper than public-key" claim only against ch-dl; against Ed25519 the gap is about 2-3x in CapAuth because CBOR encoding and policy checks dominate (our reading of the table; not a statistical test).
- Verification-locality trade-off: the paper's "only the target can verify" (p. 9) is why CapAuth needs the issuer and broker to share `k_root` in macaroon mode (SPEC §6.5 "Only the broker verifies"); in Ed25519/ch modes the broker needs only the pinned issuer public key (SPEC §6.6).
- Revocation strategies (§V-E) all exist in CapAuth in some form: short TTL (`ttl_s` in the policy, SPEC §4.1), external revocation set (D4), epoch-like `seq` on revocation snapshots (`capauth/broker/revocation.py:28-42`).
- Phase I report cited macaroons via [1]; professor feedback item 4 asks for Macaroons explicitly. This note gives the primary-source pointers.
