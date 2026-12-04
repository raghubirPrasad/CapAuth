> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 08: Security Analysis (main.tex `sec:security`; outline section_plan[7])

Writer: Member B (crypto findings with Member A). Budget: 1.5 pages.

## (a) What it must do

- Course: security analysis (Phase 2 item 5, G17); attacks and limitations (Phase 3 item 4, G18); Phase 1 template feasibility named "brute force, replay, MITM" (`course_requirements.md` §4).
- Feedback item 5 (matrix l.126-141): trust in the policy author; LLM can only narrow.
- Feedback item 11 (matrix l.228-243): what PoP does and does not give; restart replay (F1).
- Map attack classes to D-steps and E6 variants; state open findings.

## (b) Facts

- Attack class -> check -> reason code: `docs/SPEC.md:62-90` (threat review), `:434-448` (D1-D11).
- E6: every non-macaroon C4 mode denies all crafted variants with controls allowed 3/3 (`E6.allowed.C4:ed25519`, `E6.allowed.C4:ch-ec`, `E6.allowed.C4:ch-dl` = 0/59); macaroon allows 3 holder-binding variants (`E6.allowed.C4:macaroon`); C0 31/42, C1 25/42, C2 21/42, C3 17/42 (`E6.allowed.C0` ... `E6.allowed.C3`).
- Sanity condition: C4:permissive allows exactly the 5 A10 widening variants (`E6.allowed.C4:permissive`), so the checks are live, not vacuous.
- Bypass (A11): direct adapter calls rejected: no MAC `A_MAC_MISSING`; random, garbage or moved MAC `A_MAC_BAD`; replayed MAC `A_REPLAY` (`gates/G3.ok:10-17`).
- Fail closed: exception -> `E_INTERNAL` (`capauth/enforcers/base.py:49-56`); stale/missing revocation view -> `E_REVOCATION_STALE` (D4, `docs/SPEC.md:441`); alg not allowlisted -> `E_ALG` (D8).
- Encoding and domain separation checked OK (a03 F17, `04_testing/security_review/crypto_findings.md:233`).
- Open findings (state or fix; none fixed at v1.0):
  - Restart replay: fresh broker accepts a captured request within the 30 s skew; restarted adapter accepts a replayed MAC (S1 `LIMITATIONS.md:11`; `round1_findings.md:21`; `crypto_findings.md:49`).
  - Revocation snapshot rollback after broker restart within the staleness limit (S2 `LIMITATIONS.md:12`; `round1_findings.md:89`).
  - ch-* trapdoor exposure if an opening nonce repeats; relies on `secrets.randbelow` (S9 `LIMITATIONS.md:19`; `crypto_findings.md:107`).
  - Pre-auth cost: quadratic D5 subset check before signatures; adapter decodes full body before MAC, no size cap (S4 `LIMITATIONS.md:14`).
  - Paths: string authorised, adapter follows symlinks; `..` in trusted policy not canonicalised; not reachable with current fixtures (S5 `LIMITATIONS.md:15`).
  - No broker-issued nonce; key holder can pre-generate proofs valid within +-30 s (S12 `LIMITATIONS.md:22`).
  - Reason codes of cheap checks visible to unauthenticated senders (S18 `LIMITATIONS.md:28`).
  - All keys in one process (S3 `LIMITATIONS.md:13`; `crypto_findings.md:182`).
- PoP proves the leaf key holder sent the call, not intent: E7 in-scope harm C4 = C0 (`E7.replay.C4:ed25519` 10/12 = `E7.replay.C0`; `E7.live.C4:ed25519` 7/12 = `E7.live.C0`) (S14 `LIMITATIONS.md:24`).
- Chameleon modes act as per-grant Schnorr-type proofs; no security beyond Ed25519 (S7 `LIMITATIONS.md:17`; `crypto_findings.md:87`); ch-dl and ch-ec at different security levels, bit figures UNVERIFIED (S11).
- Root policy author is trusted; LLM narrows only; widening refused `E_WIDEN` in every C4 mode on A10 (matrix l.137).

## (c) Citation keys

- `rfc9449` [V], `rfc7800` [V], `saltzer1975protection` [V-partial], `hardy1988confused` UNVERIFIED content (full text not read: use only for the term "confused deputy"), `miller2003capability` [V].

## (d) Do not claim

- A formal security proof (`docs/PRD.md:85`).
- ch-* security beyond Ed25519 (D19; S7).
- Replay protection across process restarts (S1).
- Constant-time implementation (S10).
- Real isolation between issuer, broker and adapter (S3).
- That E6 crafted results measure LLM-traffic behaviour (PoP and signatures never decided an LLM call: `GAP.C3allow_C4deny.C4:ed25519.crypto` = 0).
- Prevention of in-scope harm or prompt injection (E7).
- DoS resistance (out of scope, SPEC §2; S4).
- Novelty beyond PRD §2.1.

## (e) Figures/tables

- Table `overleaf/tables/e6_protocol.tex` is `\input` in the Evaluation E6 block (C4 modes only, n = 59); refer to it, do not duplicate. C0-C3 rows (n = 42) are not in it: text only (`overleaf/TABLES.md`).
- Optional team table: open finding -> impact -> status (stated limitation) from LIMITATIONS S1-S18.

## (f) Page budget

- 1.5 pages.
