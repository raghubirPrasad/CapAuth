> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# derler2019pch: Policy-based chameleon hashes (NDSS 2019)

| Field | Value | Evidence |
|---|---|---|
| Title | Fine-Grained and Controlled Rewriting in Blockchains: Chameleon-Hashing Gone Attribute-Based | PDF p.1; Crossref |
| Authors | David Derler (DFINITY), Kai Samelin (TÜV Rheinland i-sec), Daniel Slamanig, Christoph Striecks (AIT) | PDF p.1 |
| Venue | NDSS 2019 | Crossref; NDSS paper page |
| DOI | 10.14722/ndss.2019.23066 | Crossref |
| File | `research_phase2/01_literature/papers/2019_Derler_PolicyBasedChameleonHash.pdf`, sha256 2beb7d1248eaff38a71115d0b2e60a107c8ea1050f69ca7d9bc456f633b02774 | downloaded 4 Dec 2026 from https://www.ndss-symposium.org/wp-content/uploads/2019/02/ndss2019_02A-3_Derler_paper.pdf |
| Read | Abstract, §II definitions (p.5), §III security notions (p.6), §IV-B (p.9), Appendix A (p.13). Rest skimmed | this agent |
| Classification | **Supporting**: gives precise chameleon-hash security definitions and a "who may adapt" policy layer; not an authorization system for agents | — |

## Problem
Controlled, fine-grained rewriting of blockchain transactions: only parties whose attributes satisfy a policy attached at hashing time can find collisions (abstract p.1).

## Mechanism
- CH syntax (Def. 4, p.5): `PPGen, KGen, Hash(pk, m) → (h, r), Verify(pk, m, r, h), Adapt(sk, m, m', r, h) → r'`; randomness drawn inside `Hash` to capture "private-coin" constructions (p.5).
- Policy-based CH (PCH, §III): generic construction from CP-ABE + a chameleon hash with ephemeral trapdoors (CHET, from Camenisch et al. PKC 2017); hashing computes a CHET and encrypts the ephemeral trapdoor under the access structure with CP-ABE (§III p.7); concrete CHET uses the RSA-based CH of Camenisch et al. (§IV-B p.9).

## Security definitions useful to CapAuth
- p.6 and footnote 6: outsider collision resistance gives the adversary an adaptive Adapt oracle; "analogous to [16], is even stronger than key-exposure freeness [5], [19]" ([5] = Ateniese–de Medeiros). Footnote 6: "Key-exposure only means that once a collision is made public, anyone can extract the secret key."
- p.6: this notion addresses "to some extent" the "enhanced collision-resistance" of Ateniese et al. [6] (EuroS&P 2017).
- Appendix A (p.13): collision resistance with an adapt oracle is "an even stronger definition than key-exposure freeness [5]: key-exposure freeness only requires that one cannot find a collision for some new 'tag'".

## Relationship to CapAuth
- Gives the vocabulary for `../chameleon_equations_from_sources.md` D14: CapAuth needs collision resistance **with** an opening oracle on a fixed anchor, which DSSS19 calls stronger than KEF. SPEC §6.4 argues only that `x` is not exposed.
- PCH is a cryptographic "who may adapt" policy (attributes); CapAuth enforces "what the child may contain" through the broker's subset check instead. Possible related-work contrast, not a component.
- What not to claim: that DSSS19 analyses the AdM DL scheme (it builds on CHET and an RSA-based CH, §IV-B p.9).

## Note on dates and venue rules
NDSS 2019 is outside the Phase I screen; team decision.
