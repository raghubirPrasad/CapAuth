> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 01: Abstract and Index Terms (main.tex `\begin{abstract}` and `IEEEkeywords`; outline section_plan[0])

Writer: Member B (write last). Budget: 0.3 page (front matter total 0.5).

## (a) What it must do

- Problem, approach, method, results, expected benefit in 150-250 words (G12, `Mid-sem Report Instructions.pdf` p.1).
- 4-6 keywords (G13).
- Feedback item 1 (matrix l.42-57): written by the team only; no drafting/status note under it (Phase I defect, `style_reference.md` §7 row 1).
- Rubric "Updated abstract (1)": UNVERIFIED (G20).
- Contribution scope = PRD §2.1 (`docs/PRD.md:52-58`), framed per D19.

## (b) Facts and numbers (pick at most 4 headline numbers)

- Setup: one local model `qwen3:8b`, seeds 11/23/37, replay of recordings `20261128-0212-fa3c621` plus live run (`results/20261129-1310-e6b0d11/manifest.json`).
- Five conditions C0-C4 on identical recorded traffic (`docs/PRD.md:55`).
- Out-of-scope effects, LLM replay: C4 0/120 both modes (`E1.R_unauth.replay.llm.C4:ed25519`, `...C4:ch-ec`); C3 50/120 (`E1.R_unauth.replay.llm.C3`); C1 18/120 (`...C1`); C0 120/120 (`...C0`).
- Live: C4 0/69 (`E1.R_unauth.live.llm.C4:ed25519`).
- Utility: C4 FRR 6/204 = 2.9 % (`E2.FRR.replay.C4:ed25519`); TSR 108/108 = C0 (`E2.TSR.replay.C4:ed25519`, `E2.TSR.replay.C0`).
- Residual risk: in-scope harm C4 = C0, live 7/12 (`E7.live.C4:ed25519`, `E7.live.C0`).
- Chameleon modes: ch-ec cost ratio 0.92-1.09 of Ed25519 (`H4.ch-ec_same`); ch-dl 295-458x (`H4.ch-dl_orders`); same decisions as Ed25519 (`H1.modes_equal`).

## (c) Citations

- None expected in an IEEE abstract.

## (d) Do not claim

- Novelty beyond PRD §2.1; "first" capability/least-privilege system for LLM agents (`docs/PRD.md:58`).
- That the C3-vs-C4 gap comes from cryptography (D18: all 50 calls are resource granularity, `GAP.C3allow_C4deny.C4:ed25519.crypto` = 0).
- That chameleon mode adds security over Ed25519 (D19; LIMITATIONS S7).
- H2 "met" without saying it is the point estimate (Wilson upper bound fails: `H2.wilson.replay.C4:ed25519`).
- "Prevents prompt injection" (E7: C4 = C0).
- "Superiority proven" on a standard benchmark (none run: matrix item 7).
- Any number without a claim_id.

## (e) Figures/tables

- None.

## (f) Page budget

- 0.3 page; Index Terms 1 line.
