> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# miller2003capability: Capability Myths Demolished

## Bibliographic data
- Verified: Mark S. Miller (Combex, Inc.), Ka-Ping Yee (University of California, Berkeley), Jonathan Shapiro (Johns Hopkins University). "Capability Myths Demolished". 2003. (Authors, affiliations and title from PDF p. 1; year from the Agoric papers page https://papers.agoric.com/papers/capability-myths-demolished/full-text/ read 2026-12-04.)
- Stable URL used by the UCAN spec: https://papers.agoric.com/assets/pdf/papers/capability-myths-demolished.pdf (UCAN main spec L799); HTTP 200, `application/pdf`, 927520 bytes on 2026-12-04.
- UNVERIFIED: report number "SRL2003-02" and the issuing body "Johns Hopkins University Systems Research Laboratory". The number appears in a course-hosted file name and in a web-search snippet of the JHU SRL publications page; srl.cs.jhu.edu did not resolve from this machine (DNS failure), and the PDF itself does not print the number on p. 1. A March 2003 mailing-list post found in the same search says the paper was rejected from USENIX Security 2003, so it should be cited as a technical report, not a conference paper (UNVERIFIED; post not opened).
- Text read: copy at https://classpages.cselabs.umn.edu/Fall-2024/csci5271/papers/SRL2003-02.pdf (927520 bytes, same size as the Agoric copy), read in the agent scratchpad only, sha256 `b6a3e04e60d7ef08d32900143f8e93acbdcb62e2b63160b604591d7a021f7f42`. Not archived in `papers/` (course mirror, not an allowed source). Page numbers = PDF page index (pypdf).

## Problem
- Three myths: Equivalence (ACLs and capabilities are formally equivalent), Confinement (capabilities cannot enforce confinement), Irrevocability (capability-based access cannot be revoked) (Abstract and Introduction, p. 1).
- Cause: different models of what a capability is (p. 1-2).

## Mechanism (analytical framework)
- Four models: Model 1 ACLs as columns, Model 2 capabilities as rows, Model 3 capabilities as keys, Model 4 object capabilities (Introduction; summary table Fig. 13, p. 10).
- Properties (Fig. 13, p. 10; definitions pp. 3-10): A No Designation Without Authority; B Dynamic Subject Creation; C Subject-Aggregated Authority Management; D No Ambient Authority; E Composability of Authorities; F Access-Controlled Delegation Channels; G Dynamic Resource Creation (p. 10-11).
- Model 3 (keys) has D but lacks A, E and F (Fig. 13); "the Confinement Myth and the Irrevocability Myth are both true statements within such a model" (p. 8, "The Capabilities-as-Keys Model").
- SPKI is "a reasonable real-world representative" of capabilities-as-keys: authority = signed certificate; propagation unrestricted (p. 11, "SPKI").
- Revocation in object-capability systems: revocable forwarder pair F (forwarding facet) and R (revoking facet) (p. 6, "Revocable Access in Object-Capability Systems", Fig. 6).
- Ambient authority defined: authority "exercised, but not selected, by its user" (p. 8, "Keys versus Rows: Ambient Authority").
- Confused deputy: avoided by No Ambient Authority (D) and No Designation Without Authority (A) (pp. 11-12, "Avoiding Confused Deputy Problems").
- Least privilege needs Dynamic Subject Creation (B) and Dynamic Resource Creation (G) (p. 11, "Least-Privilege Operation").

## Cryptography / PoP / evaluation
- None (conceptual analysis). Evaluation: Not applicable.

## Limitations
- Analytical position paper; not peer-reviewed as far as verified (see UNVERIFIED venue note).

## Relationship to CapAuth
- Where CapAuth sits in this taxonomy (our analysis, with pointers):
  - CapAuth grants are signed certificates presented with each request, like SPKI → Model 3 "capabilities as keys" (p. 11 SPKI paragraph). Professor item 4 "capability tokens" refers to this family.
  - Difference from plain Model 3: copying a CapAuth grant does not transfer authority, because use needs the holder key (PoP, D10) - except macaroon mode (`capauth/chains/macaroon.py:47-48`). Delegation requires the holder's key to sign/open the child (SPEC §6.3, §6.4). This approximates Property F only weakly: the holder can still delegate to any key it chooses; no access-controlled channel is required.
  - Property D (no ambient authority) does not hold from the model's point of view: the runtime attaches the leaf grant to every proposed call (`capauth/agent/runtime.py:64`). This is the formal reason why in-scope injected calls (E7) are not prevented. See `hardy1988confused.md`.
  - Property B (dynamic subject creation): each delegated worker gets fresh keys (SPEC §10 delegation meta-tool; `capauth/agent/runtime.py:69-80`), giving per-subtask least privilege.
  - Revocation: CapAuth uses a broker-side revocation set (indirection at the verifier, D4) rather than revocable forwarders; both are consistent with the paper's refutation of the Irrevocability Myth (p. 6) and with Saltzer-Schroeder's "revocation requires indirection" (`saltzer1975protection.md`).
- Useful sentence for the team's own related-work text: CapAuth is a capabilities-as-keys design with holder binding, so the confinement limits of Model 3 apply; within a grant, the agent is still a potential confused deputy.
