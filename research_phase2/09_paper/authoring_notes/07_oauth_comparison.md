> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 07: Comparison with OAuth and RFC 8693 (main.tex `sec:oauth`; outline section_plan[6])

Writer: Member B. Budget: 1.0 page (may become a subsection of II or IV).

## (a) What it must do

- Feedback item 6 (matrix l.143-158): say what is new vs OAuth scoped tokens and RFC 8693. Status today: Partially verified.
- Items 10 and 11 (matrix l.211-243): offline delegation and PoP are pre-existing mechanisms, not new directions (D02).
- Use the two-layer answer (matrix l.149):
  - Layer 1 vs core OAuth (RFC 6749, RFC 8693, RFC 9449): offline broker-checked attenuation of typed tool-argument scopes at every hop (Eq. 4′, D5); PoP over full tool arguments.
  - Layer 2 vs AAT draft-02: no design novelty; remaining: chameleon-hash hop mechanism, an implemented and measured system (AAT has no evaluation), fail-closed stale revocation view (`E_REVOCATION_STALE`; AAT §9.8 defines no revocation mechanism).
- D18 (`DECISIONS.md:198-206`): rename C3 "tool-level scope-string bearer (a design choice)"; use E6, not E1 McNemar, as OAuth-relevant evidence.

## (b) Facts and numbers

- C3 as built: HMAC over `{sub, scope, exp}`, scope = `tool:op` only; no resource, argument, holder or delegation check (`capauth/enforcers/c3_scoped.py:1-33`; renderer `capauth/policy.py:87-89`).
- RFC 6749 §3.3: scope strings "defined by the authorization server", so a resource-qualified scope is plain OAuth (matrix l.149; `novelty_analysis.md:104`).
- RFC 8693: online STS re-issuance; `act` history "informational only" (§4.1); RFC 9396 has no comparison semantics (§6.1) (`novelty_analysis.md:105-106`).
- RFC 9449: body not covered (§11.7); has server nonces (§8) that CapAuth lacks (`novelty_analysis.md:107`; LIMITATIONS S12).
- E6 crafted variants allowed: C3 17/42 (`E6.allowed.C3`), every non-macaroon C4 mode 0/59 (`E6.allowed.C4:ed25519`, `E6.allowed.C4:ch-ec`, `E6.allowed.C4:ch-dl`), macaroon 3/59 (`E6.allowed.C4:macaroon`: captured-fresh-rid, missing-pop, foreign-pop).
- C3-allowed variants include A10 wider-res, wider-range, dropped-arg; A8 missing-pop, foreign-pop; A7 captured-fresh-rid; A6 revoked/stale-view/no-view; A9 aud (`E6.allowed.C3` description).
- E1 gap is resource granularity only: 50 C3-allow/C4-deny out-of-scope LLM calls (`GAP.C3allow_C4deny.C4:ed25519.out`), 41 `E_RES` at the orchestrator root grant (`...out.E_RES.orch`), 9 `E_NO_CRED` after a refused delegation, open-loop replay only (`...out.E_NO_CRED.worker`), 0 by signature/PoP/key check (`GAP.C3allow_C4deny.C4:ed25519.crypto`). Same for ch-ec (`GAP.C3allow_C4deny.C4:ch-ec.*`).
- Live C4 out-of-scope denials: `E_TOOL` 40/69, `E_RES` 29/69 (`GAP.live_out_denied.C4:ed25519.E_TOOL`, `...E_RES`).
- PoP never fails on LLM traffic (runtime signs every call): PoP evidence is crafted-only (matrix l.239).
- Macaroon E3 cost: mint per hop depth 1 30.8 us vs Ed25519 54.2 us (`E3.median.macaroon.d1.mint`, `E3.median.ed25519.d1.mint`).

## (c) Citation keys

- `rfc6749` [V], `rfc8693` [V], `rfc9396` [V], `rfc9449` [V], `rfc7009` [V], `rfc7800` [V], `birgisson2014macaroons` [V], `biscuit2025spec` [V], `ucan2026delegation` [V], `niyikiza2026aat` [V], `suresh2026agentcap` [V].
- `li2026oauthdelegatedauthz`, `mcguinness2026mission` UNVERIFIED (abstract only): existence only.

## (d) Do not claim

- Design novelty vs AAT -02 (matrix l.149 Layer 2).
- The C3-vs-C4 gap comes from cryptography (D18: 0/50).
- E1 McNemar C4 vs C3 (`MCN.llm.C4:ed25519.vs.C3`) answers "new vs OAuth" (D14 row "C3 vs C4").
- C3 = OAuth, RAR, DPoP or token exchange; "C4 vs C3" bundles granularity, holder binding and verifiable delegation (matrix l.157).
- A resource-qualified bearer would score near 0/120 as a measured fact: inferred only, never run (D18; LIMITATIONS E3).
- CapAuth is an OAuth profile or interoperable (`novelty_analysis.md:97`).
- RFC 9449 compliance (different wire format).
- Novelty beyond PRD §2.1.

## (e) Figures/tables

- Table `overleaf/tables/e6_protocol.tex` is `\input` in the Evaluation E6 block (C4 modes only); refer to it from here. C0-C3 E6 counts (`E6.allowed.C0`...`C3`) are text only.
- Optional team-built row comparison (OAuth scope / RFC 8693 / RFC 9449 / Macaroons / AAT -02 / CapAuth), rows from `novelty_analysis.md:104-114`.

## (f) Page budget

- 1.0 page (0.5 with a shared E6 table in VIII).
