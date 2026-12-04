> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# ateniese2004keyexposure: On the Key Exposure Problem in Chameleon Hashes (SCN 2004)

| Field | Value | Evidence |
|---|---|---|
| Title | On the Key Exposure Problem in Chameleon Hashes | Crossref; ePrint 2004/243 page |
| Authors | Giuseppe Ateniese, Breno de Medeiros | Crossref; ePrint page |
| Venue | Security in Communication Networks (SCN 2004), LNCS, Springer, pp. 165-179; Crossref "issued" year 2005 | Crossref record for DOI below |
| Volume / editors | LNCS 3352 (web-search snippet only); editors C. Blundo and S. Cimato ([1] ref [36], p.14; DNSSEC ref [53], p.17) | volume: UNVERIFIED against the publisher page |
| DOI | 10.1007/978-3-540-30598-9_12 | Crossref |
| Full version | IACR ePrint 2004/243, received 2004-09-22, "Full version of the paper in SCN '04, LNCS of Springer-Verlag, 2004" | https://eprint.iacr.org/2004/243 (abstract page only) |
| File | **none**. Full text not accessible from this machine: ePrint PDF HTTP 403 (also for WebFetch); Springer requires login; Sapienza IRIS record (hdl 11573/431411) HTTP 403; OpenAlex/Semantic Scholar list no open full text | this agent, 4 Dec 2026 |
| Classification | **Directly relevant** (named by SPEC §6.4 as the scheme CapAuth implements) | SPEC l.299 |

## What could be verified (abstract page only; wording paraphrased by the fetch tool)
- KR's chameleon hash has a key exposure problem: making a signature non-transferable requires the recipient to expose a secret key, which invalidates all signatures issued to that public key.
- Earlier fixes: an identity-based scheme (their FC 2004 paper, DOI 10.1007/978-3-540-27809-2_19) and a pairing-based fully exposure-free construction (Chen, Zhang, Kim, ISC 2004).
- This paper: several exposure-free chameleon hashes from RSA and discrete-log assumptions; one is a new construction with a single trapdoor that may work over many groups where discrete log is hard.

## What could NOT be verified (needed by the team)
- The section, equation number and page of the single-trapdoor DL construction; whether it is exactly `CH(m, r, s) = r − (y^e g^s mod p) mod q`, `e = H(m, r)` as [1] p.5 writes it.
- Parameter ranges (`x`, `r`, `s`, the hash `H` output range), the security theorem(s), and the model (random oracle and/or generic group).
- The exact definition of "key-exposure freeness" (per Derler et al. 2019 App. A p.13 it is about collisions for a new "tag"; see `derler2019pch.md`), and whether the paper also proves collision resistance when the adversary sees many collisions for the same hash value — the property CapAuth relies on (`../chameleon_equations_from_sources.md` D14).

## Secondary evidence about this construction
- [1] p.5 writes the two-random form and attributes it to its refs [36,37] (= this paper and Camenisch et al. PKC 2017). Treat this as [1]'s attribution, not as a check of AdM's text.
- DNSSEC paper p.5 says its implementation uses [53] (this paper) / [54] with two randoms `r, s`, without writing the equations.

## Relationship to CapAuth
SPEC §6.4 and PRD l.71 rely on this paper. Until someone reads it, the report should cite the formula as "the two-random discrete-log chameleon hash of Ateniese and de Medeiros, as written in [1] §3.2.1", and state the security property CapAuth needs as an assumption or with a verified citation.

## Note on dates and venue rules
SCN 2004 (published 2005) is outside the Phase I screen (`../phase1_reference_classification.md` §5); citing it is a team decision.
