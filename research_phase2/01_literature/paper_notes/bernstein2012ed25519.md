> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# bernstein2012ed25519: High-speed high-security signatures

## Bibliographic data (verified)
- Journal version: Daniel J. Bernstein, Niels Duif, Tanja Lange, Peter Schwabe, Bo-Yin Yang. "High-speed high-security signatures". Journal of Cryptographic Engineering 2(2):77-89, 2012 (Crossref issued date 2012-08-14). Springer. DOI 10.1007/s13389-012-0027-1.
- Conference version: same authors, "High-Speed High-Security Signatures", CHES 2011, Lecture Notes in Computer Science, pp. 124-142, 2011. DOI 10.1007/978-3-642-23951-9_9. (LNCS volume number not returned by Crossref; not stated here.)
- Evidence: Crossref API records for both DOIs (queried 2026-12-04); RFC 8032 reference [EDDSA] cites the CHES DOI and the URL http://ed25519.cr.yp.to/ed25519-20110926.pdf (RFC 8032 text, lines 2441-2444).
- Text read: author version dated 2011-09-26 at https://ed25519.cr.yp.to/ed25519-20110926.pdf (the URL cited by RFC 8032). Read into the agent scratchpad only, sha256 `820dcf8ad51f90849fd60f16971fdcfedaeb5e7aaed0f300154fe39c0d3da0e2`. NOT archived in `papers/` because the host is not on the allowed-download list and the Springer versions are not open access (Crossref shows no licence). Page numbers below are the author-version page numbers; the JCE pagination differs.

## Problem
- Fast, high-security public-key signatures with strong software side-channel defences (Abstract, p. 1).

## Threat model
- Standard signature forgery; software side channels via secret-dependent array indices and branches (Abstract; p. 2 bullets "No secret array indices", "No secret branch conditions").

## Mechanism (pp. 5-7, §2)
- EdDSA over a twisted Edwards curve; Ed25519 uses a curve birationally equivalent to Curve25519, SHA-512, q = 2^255 - 19 (p. 7, "Choice of curve").
- Secret key k; H(k) gives scalar a (with fixed bits) and the nonce key h_b..h_2b-1; public key A = aB (p. 6).
- Signing: r = H(h_b,...,h_2b-1, M) (deterministic), R = rB, S = (r + H(R,A,M)a) mod l (p. 6).
- Verification: check 8SB = 8R + 8H(R,A,M)A; checking SB = R + H(R,A,M)A is permitted but "not required" (p. 7).
- Hashing R and A with M gives collision resilience (p. 2 bullet; p. 9).

## Cryptography used
- Elliptic-curve Schnorr-type signature on edwards25519; SHA-512.

## Security properties claimed
- 2^128 security target, comparable to NIST P-256 / ~3000-bit RSA (p. 2).
- Deterministic signatures ("Foolproof session keys") (p. 2).
- Weak keys (p. 7): forgeries are trivial if A is a known multiple of B (e.g. A = 0B); the authors argue rejecting such keys is not needed for the standard definition of signature security, because honest users generate A = aB with random a.
- Malleability (p. 7): the authors see "no relevance" of malleability to standard signature security.

## Evaluation (pp. 1-2)
- Quad-core 2.4 GHz Westmere (Xeon E5620): 109000 signatures/s and 71000 verifications/s.
- 87548 cycles to sign; 273364 cycles to verify one signature; batch of 64 verifications in 8.55 million cycles (< 134000 cycles per signature).
- 32-byte public keys, 64-byte signatures.
- Numbers from eBATS reports on machine "hydra2" (p. 2).

## Delegation / PoP / revocation
- Not applicable (primitive).

## Limitations
- Security argument is relative to the standard EUF-CMA notion with honestly generated keys (p. 7); systems where an adversary or a delegator chooses keys need their own analysis.

## Relationship to CapAuth
- Ed25519 is the default hop/PoP mode and the root signature in all non-macaroon modes (SPEC §6.2, §6.3; PRD §3 G2).
- The "Weak keys" stance (p. 7) explains why the library accepts small-order keys, and why CapAuth adds its own `valid_pk` point check for holder keys (`capauth/chains/ed25519.py:29-31`; `capauth/chameleon/ec.py:32`): in a delegation chain the holder key is chosen by whoever mints the child grant, so "honestly generated" is not guaranteed; an identity key would make PoP and hop signatures forgeable for any message. Our analysis; not a claim from the paper.
- SPEC §6.4 pilot timings and E3 measurements (`results/20261129-1310-e6b0d11/tables/e3.csv`) are CapAuth-level (Python, CBOR, full `decide()`), so they are not comparable with the paper's cycle counts. Do not put them in the same table without saying so.
- Batch verification (p. 2) is not used in CapAuth; a chain of n hops verifies n+2 signatures one by one (D8-D10). Possible future-work note only.
