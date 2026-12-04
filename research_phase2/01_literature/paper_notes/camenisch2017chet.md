> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# camenisch2017chet: Chameleon-Hashes with Ephemeral Trapdoors (PKC 2017)

| Field | Value | Evidence |
|---|---|---|
| Title | Chameleon-Hashes with Ephemeral Trapdoors (ePrint title adds "And Applications to Invisible Sanitizable Signatures") | Crossref; ePrint 2017/011 page |
| Authors | Jan Camenisch, David Derler, Stephan Krenn, Henrich C. Pöhls, Kai Samelin, Daniel Slamanig | Crossref |
| Venue | Public-Key Cryptography – PKC 2017, LNCS, Springer, pp. 152-182 | Crossref; also [1] ref [37] p.14-15 |
| DOI | 10.1007/978-3-662-54388-7_6 | Crossref; ePrint page |
| Full version | IACR ePrint 2017/011 (received 2017-01-11, last revised 2017-12-13) | ePrint abstract page |
| File | none. iacr.org/archive PDF and ePrint PDF returned HTTP 403 from this machine | this agent |
| Status | **Metadata + abstract only** | — |
| Classification | **Supporting**: cited by [1] (ref [37]) and by the DNSSEC paper (ref [54]) as the alternative key-exposure-resistant scheme | [1] p.5, p.14; DNSSEC p.5, p.17 |

## Abstract-level content (paraphrased from the ePrint page)
- New primitive: chameleon hash with an ephemeral trapdoor chosen by whoever computes the hash; the long-term trapdoor holder cannot find collisions without it.
- Formal security model; a generic black-box construction from any secure chameleon hash and three direct constructions from standard assumptions.
- Application: invisible sanitizable signatures.

## Relationship to CapAuth
- Not the construction CapAuth implements. [1] p.5 cites "[36,37]" together for the two-random scheme; that formula matches AdM's single-trapdoor scheme as far as can be checked, not CHET (`../chameleon_equations_from_sources.md` §1).
- Per Derler et al. 2019 (p.6, p.13), its collision-resistance notion uses an adapt oracle and is stronger than key-exposure freeness — the notion relevant to CapAuth (D14). UNVERIFIED in the paper itself.
- Possible future-work pointer only: an ephemeral trapdoor per grant could separate "who minted the anchor" from "who may open it". Not proposed for the code freeze.

## Note on dates and venue rules
PKC 2017 is outside the Phase I screen; team decision.
