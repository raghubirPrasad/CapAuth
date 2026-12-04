> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# saltzer1975protection: The protection of information in computer systems

## Bibliographic data (verified)
- J. H. Saltzer, M. D. Schroeder. "The protection of information in computer systems". Proceedings of the IEEE 63(9):1278-1308, 1975. IEEE. DOI 10.1109/PROC.1975.9939.
- Evidence: Crossref record for DOI 10.1109/PROC.1975.9939 (queried 2026-12-04).
- Text read: Section I ("Basic Principles of Information Protection") from the HTML version on J. H. Saltzer's MIT web pages, https://web.mit.edu/Saltzer/www/publications/protection/Basic.html (read with WebFetch, 2026-12-04). Not archived (HTML, author-hosted; IEEE version paywalled). Only Section I was read; Sections II-III not read.
- Locators: section/subsection labels of the HTML version (I.A.2, I.A.3, I.B.5).

## Problem
- Mechanisms for protecting computer-stored information from unauthorized use or modification (Section I).

## Mechanism / principles (Section I.A.3 "Design Principles", eight principles)
- a) Economy of mechanism - keep the design small and simple.
- b) Fail-safe defaults - base access decisions on permission rather than exclusion.
- c) Complete mediation - every access to every object must be checked for authority (including concern about cached results).
- d) Open design - security should not depend on secrecy of the design.
- e) Separation of privilege - two keys are more robust than one.
- f) Least privilege - every program and user should operate with the least set of privileges necessary.
- g) Least common mechanism.
- h) Psychological acceptability.
- Capabilities vs ACLs (I.B.5): capability systems are "ticket-oriented", ACL systems "list-oriented"; tickets need forgery control; capability systems lack accountability for use, and "revocation requires indirection" (I.B.5 roadmap).
- Revocation during use is hard; immediate withdrawal may disrupt the user (I.A.2).

## Cryptography / delegation / PoP / evaluation
- Not covered by the part read (Section I). UNVERIFIED for Sections II-III.

## Relationship to CapAuth
- Fail-safe defaults ↔ CapAuth fail-closed rules: any exception → `E_INTERNAL` deny; missing/stale revocation view → `E_REVOCATION_STALE`; unknown algorithm → `E_ALG` (CLAUDE.md "Fail closed"; SPEC §7 D4, D8; FastAPI wrapper catches every exception, SPEC §7).
- Complete mediation ↔ adapter accepts only broker-MACed calls; bypass test A11 must succeed 0 times (SPEC §8; PRD §9 criterion 2; `capauth/tools/adapter_app.py:41-61` `_refuse`). Root-signature cache (SPEC §6.2; `capauth/broker/decide.py:36-52`) caches only signature validity; time (D3), revocation (D4), scope (D6), replay (D7) are re-checked on every request, which respects the "cached results" caution (our analysis).
- Least privilege ↔ per-task grants with typed argument constraints and attenuating delegation (SPEC §4.1, §5, Eq. 4′). The E7 residual-risk metric measures what least privilege cannot stop (SPEC §2 out of scope; PRD §2.1 item 3).
- Economy of mechanism ↔ conservative six-type constraint language and pure `decide()` (SPEC §5.1, §17; `capauth/broker/decide.py:68`).
- "Revocation requires indirection" (I.B.5) ↔ CapAuth's broker is that indirection: grants are self-contained, but every use passes the broker's revocation set (D4).
- Good citation for the report's design-rationale paragraph; cite subsection I.A.3 and say which version (MIT HTML vs IEEE pages) was used.
