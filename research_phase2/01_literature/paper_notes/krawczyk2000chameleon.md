> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# krawczyk2000chameleon: Chameleon Signatures (NDSS 2000)

| Field | Value | Evidence |
|---|---|---|
| Title | Chameleon Signatures | PDF p.1 |
| Authors | Hugo Krawczyk (Technion and IBM Research), Tal Rabin (IBM Research) | PDF p.1 |
| Venue | NDSS 2000 (listed on the NDSS 2000 accepted-papers page) | https://www.ndss-symposium.org/ndss2000/chameleon-signatures/ |
| DOI | none found; NDSS 2000 predates NDSS DOIs | — |
| File | `research_phase2/01_literature/papers/2000_Krawczyk_ChameleonSignatures.pdf`, 12 pp., sha256 c7cc2dfdcf245468162950b8bc7f08a603bb71999bc0ec5e3b8e469144924f2f | downloaded 4 Dec 2026 from https://www.ndss-symposium.org/wp-content/uploads/2017/09/Chameleon-Signatures-paper-Hugo-Krawczyk.pdf |
| Text layer | Garbled (font encoding); read from rendered page images | this agent |
| Related version | IACR ePrint 1998/010 "Chameleon Hashing and Signatures" (received 1998-03-17; "Appeared in the THEORY OF CRYPTOGRAPHY LIBRARY") — this is the version [1] (ref [34]) and the DNSSEC paper (ref [47]) cite, together with US patent 6,108,783 | https://eprint.iacr.org/1998/010 (abstract page); [1] p.14; DNSSEC p.17 |
| Classification | **Directly relevant** (foundation of the primitive) | — |

Page numbers below are the printed page numbers 1-12.

## Problem
Signatures that bind the signer (non-repudiation) but that the recipient cannot show to third parties (non-transferability), without the interaction of undeniable signatures (abstract p.1; §1 p.1-3).

## Definitions (§3, p.4-5)
Chameleon hash keyed by recipient R (public `HK_R`, trapdoor `CK_R`), with "Collision resistance" (no efficient algorithm finds collisions from `HK_R` alone), "Trapdoor collisions" (efficient with `CK_R`), "Uniformity" (hash distribution independent of the message for random `r`).
Lemma 1 (p.5): chameleon hash composed with a collision-resistant hash (applied first) is a chameleon hash.

## Construction (DL)
- Figure 1 (p.6): `p = kq + 1`; `g` of order `q` in `Z_p*`; `CK_R = x ∈ Z_q*`; `HK_R = y = g^x mod p`; for `m ∈ Z_q*`, random `r ∈ Z_q*`: `CHAM-HASH_y(m, r) = g^m y^r mod p`.
- Collision (p.5): solve `m + x r = m' + x r' mod q` for `r'`. Based on Boyar et al.'s chameleon commitment [BKK90] (p.5).
- Factoring-based construction in Appendix A (mentioned p.5; appendix not reviewed here).

## Signature scheme (§4, p.6-8)
- §4.1.1 (p.6): `hash = CHAM-HASH_R(m, r)`, `sig = SIGN_S(hash)`, `SIG(m) = (m, r, sig)`.
- §4.1.2-4.1.3 (p.7): verification; dispute resolution by a judge, where the signer denies a forgery by exhibiting a collision.
- §4.2 (p.7-8): the hash key `HK_R` must be signed together with `hash` (p.8). "Exposure-freeness" (p.8) here means the signer can deny without revealing the real signed message — not the key-exposure property of Ateniese–de Medeiros.

## Security
Unforgeability reduced to the underlying signature scheme (abstract p.1). Formal definitions "will be presented in the final version" (§4.3 p.8).

## Key-exposure issue (why CapAuth does not use KR)
With two openings `(m, r)`, `(m', r')` of the same value, `x = (m − m')/(r' − r) mod q` follows from the p.5 equation. KR does not frame this as an attack; Ateniese–de Medeiros's abstract does (`ateniese2004keyexposure.md`). In CapAuth the broker sees many openings of one anchor, so this would leak the trapdoor at the second opening (SPEC §6.4 l.313). Second reason: a KR collision needs the old `(m, r)`, so it cannot open a hash-derived anchor (`../chameleon_equations_from_sources.md` D6).

## Matrix fields
Primitive; trust source: signer's signature key; key binding: recipient-specific hash key; no delegation, no constraints, no revocation, no agents.

## Relationship to CapAuth
Origin of the primitive and of "hash-then-sign with a chameleon hash". CapAuth uses the Lemma 1 pattern (SHA-512 of the grant, then chameleon hash) and binds the hash key under the root signature (cf. p.8). The report can cite KR for the definition and for the DL hash `g^m y^r`, and cite AdM/[1] for the two-random variant.

## Note on dates and venue rules
NDSS 2000 is outside the Phase I "Oct 2024-Oct 2026, instructor-listed journals" screen (`../phase1_reference_classification.md` §5). Citing it in Phase II as a foundational reference is a team decision.
