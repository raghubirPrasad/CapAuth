> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# dennis1966programming: Programming semantics for multiprogrammed computations

## Bibliographic data (verified)
- Jack B. Dennis, Earl C. Van Horn. "Programming semantics for multiprogrammed computations". Communications of the ACM 9(3):143-155, March 1966. ACM. DOI 10.1145/365230.365252.
- Evidence: Crossref record for DOI 10.1145/365230.365252 (queried 2026-12-04).
- Full text: INACCESSIBLE from this environment. `https://dl.acm.org/doi/pdf/10.1145/365230.365252` and the landing page returned HTTP 403 (2026-12-04). Not archived.

## What could be verified, and from where
- Secondary source: Miller, Yee, Shapiro (2003), p. 11 "Pure Capability Systems": lists "Dennis and Van Horn's Supervisor" among systems that have all seven of their security properties and fit Model 4 (object capabilities), citing Levy's survey. See `miller2003capability.md`.

## Content claims - all UNVERIFIED (primary text not read)
- Commonly attributed to this paper (from general knowledge, NOT checked against the article): introduction of the term "capability" for a protected pointer conferring access rights, capability lists (C-lists) per computation/"sphere of protection", and operations for passing capabilities between computations. Treat as UNVERIFIED until someone reads the article via the BITS library.
- Problem, threat model, mechanism, cryptography (none expected for a 1966 OS paper), delegation, revocation, evaluation: UNVERIFIED.

## Relationship to CapAuth (only what does not depend on the unverified content)
- Historical anchor for professor item 4 ("capability tokens") and for the related-work sentence on where capabilities come from. CapAuth grants are cryptographic, network-transferable capabilities in the "capabilities as keys" sense (Model 3 in Miller et al.), not OS-kernel object capabilities. Keep that distinction explicit in the report.
- Action for the team: get the PDF through the BITS library (ACM DL) and check pages before citing any specific concept to this paper.
