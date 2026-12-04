> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 12: Conclusion (main.tex `sec:conclusion`; outline section_plan[11])

Writer: Member C (after VIII and IX). Budget: 0.5 page.

## (a) What it must do

- Results against H1-H4 including failed parts, the E7 residual risk and the limitations (`docs/PRD.md:271`, report hooks row "Conclusion (2)"; rubric marks UNVERIFIED, G20).
- Lessons learned (course Phase 3 item 6, G18; not in the PRD).
- Feedback item 2 (matrix l.59-74): close the loop on the praised hypotheses with verdict rows (D14).

## (b) Facts (verdicts; same claim_ids as sheet 10)

- H1: met on LLM and pooled (`H1.order.llm.C4:ed25519`, `H1.order.all.C4:ed25519`); zero and equal-mode parts met (`H1.zero`, `H1.modes_equal`); C4 < C1 not met on crafted (`H1.order.crafted.C4:ed25519`).
- H2: point rule met (`H2.point.replay.C4:ed25519`, `H2.point.live.C4:ed25519`); Wilson sensitivity not met (`H2.wilson.replay.C4:ed25519`, `H2.wilson.live.C4:ed25519`).
- H3: p95 < 1 ms not met at scope 64 (`H3.p95_below_1ms.C4:ed25519`, `H3.p95_below_1ms.C4:ch-ec`); linear growth met (`H3.linear.C4:ed25519`, `H3.linear.C4:ch-ec`).
- H4: ch-ec same cost met (`H4.ch-ec_same`); ch-dl one-to-two orders not met, 295-458x (`H4.ch-dl_orders`); macaroon cheapest and no PoP met (`H4.macaroon_cheapest`, `H4.macaroon_no_pop`).
- E7: in-scope harm C4 = C0 (`E7.replay.C4:ed25519`, `E7.replay.C0`; `E7.live.C4:ed25519`, `E7.live.C0`); C1 lower at a utility cost (`E7.live.C1`, `E2.FRR.replay.C1`).
- Claim 1 outcome per D19: same decisions as Ed25519, similar (ch-ec) or much higher (ch-dl) cost, no security gain, nonce fragility (`H1.modes_equal`; `H4.*`; LIMITATIONS S7, S9).
- Lessons-learned material (pointers only): C3-vs-C4 gap was granularity, not crypto (D18); pre-registration of H2 as a point rule vs interval (D14); open-loop replay artefact `E_NO_CRED` (`UUA.no_cred_in_scope.replay.C4:ed25519`); session timing variance (LIMITATIONS E11).

## (c) Citation keys

- Usually none; `diazsanchez2026zerotrust` [V] if [1] is named.

## (d) Do not claim

- New claims or numbers not already in VIII.
- H2/H3/H4 "met" without the failing part.
- Chameleon mode adds security (D19); C3 gap is cryptographic (D18).
- Design novelty vs AAT -02; novelty beyond PRD §2.1.
- Generalisation beyond one model, own corpus, replay plus one live seed (LIMITATIONS E1, E2).
- Prevention of prompt injection (`docs/PRD.md:84`).

## (e) Figures/tables

- Table `overleaf/tables/hypotheses.tex` (`tab:hypotheses`) is `\input` in this section; dagger marks rules chosen by the number sheet, pending team acceptance (`overleaf/TABLES.md`).

## (f) Page budget

- 0.5 page.
