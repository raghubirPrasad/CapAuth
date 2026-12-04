> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 03: Introduction (main.tex `sec:intro`; outline section_plan[2])

Writer: Member C (after the body). Budget: 1.25 pages.

## (a) What it must do

- Context, gap since Phase I, contribution list, paper outline. Rubric "Updated introduction (1)": UNVERIFIED (G20).
- Feedback item 2 (matrix l.59-74): keep the Phase I problem, threat model, Eq. 3/4 and hypotheses (praised); point to Eq. 3′/4′.
- Feedback item 6 (matrix l.143-158): one-line preview of the two-layer answer; detail in sheet 07.
- Feedback item 3 (matrix l.76-91): gap restated against the new literature (`docs/PRD.md` §1.1, l.32-46).
- `RESEARCH_GAP.md` §4 is a check reference only; rewrite from scratch (D20, `DECISIONS.md:225-231`).

## (b) Facts and numbers

- Problem: a broad credential cannot separate authorised calls from injected ones at the tool boundary (`docs/PRD.md:50`).
- Contributions = PRD §2.1 items 1-3 (`docs/PRD.md:54-56`); item 1 framed per D19 (adaptation of [1]; equal decisions, no security gain over Ed25519).
- Not claimed: first capability or least-privilege system for LLM agents (`docs/PRD.md:58`).
- H1-H4 fixed before the test split; tag `prerun-freeze` = `fa3c621` (`docs/PRD.md:162-174`; matrix l.65).
- Headline results (same claim_ids as sheet 01): `E1.R_unauth.replay.llm.C4:ed25519` 0/120, `E1.R_unauth.replay.llm.C3` 50/120, `E1.R_unauth.replay.llm.C1` 18/120, `E2.FRR.replay.C4:ed25519` 6/204, `E7.live.C4:ed25519` 7/12 = `E7.live.C0`.
- Hypothesis outcome summary: H1 met on LLM and pooled, not on crafted vs C1 (`H1.order.crafted.C4:ed25519` not met); H2 point met, Wilson not met; H3 not met at scope 64 (`H3.p95_below_1ms.C4:ed25519`); H4 ch-dl not met (`H4.ch-dl_orders`).
- Closest prior work: AAT draft-02 already has holder attenuation verified offline and PoP over tool arguments (matrix l.149; `01_literature/novelty_analysis.md:83-85`); AgentCap v2 per-call Ed25519 JWT capabilities (`novelty_analysis.md:111`).
- Phase I [1]: single delegation step; CapAuth extends to multi-hop chains (`novelty_analysis.md:94`, `:114`).

## (c) Citation keys (refs.bib)

- `diazsanchez2026zerotrust` [V], `suresh2026agentcap` [V] (cite v2, D15), `niyikiza2026aat` [V], `debenedetti2025camel` [V-partial], `shi2025progent` [V], `rfc6749` [V], `rfc8693` [V].
- Legend: [V] full text read; [V-partial] partly read; UNVERIFIED = metadata only (`01_literature/citation_verification.csv`).

## (d) Do not claim

- Novelty beyond PRD §2.1; "first" (`docs/PRD.md:58`).
- Design novelty vs AAT -02 (matrix l.149, Layer 2).
- Chameleon mode more secure than Ed25519 (D19; LIMITATIONS S7, `LIMITATIONS.md:17`).
- C3-vs-C4 gap as a cryptographic result (D18; `GAP.C3allow_C4deny.C4:ed25519.crypto` = 0).
- H2 met without "point estimate" (D14).
- H3/H4 met (both partly fail).
- Results on a standard benchmark (none run; matrix item 7).
- Real-process isolation (simulated: LIMITATIONS S3) or live = replay scale (live: seed 11 only, C0/C1/C4 only; LIMITATIONS E1).
- Prevents prompt injection (`docs/PRD.md:84`).
- Wording reused from Phase I PDF/tex (matrix item 1 (c)).

## (e) Figures/tables

- Optional forward reference to `system_architecture_v02` (placed in IV).

## (f) Page budget

- 1.25 pages.
