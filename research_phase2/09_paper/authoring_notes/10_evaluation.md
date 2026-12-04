> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 10: Evaluation (main.tex `sec:eval`; outline section_plan[9])

Writers: Member C (setup, E1, ASR, McNemar, E2, utility under attack, C3 vs C4, E7, live, benchmark status); Member A (E3); Member B (E4, E5, E6). Budget: 4.5 pages including 6 figures and tables.

## (a) What it must do

- Course Phase 3 item 6: experimental results (G18). Rubric "Simulation/implemented results (5)": UNVERIFIED (G20); largest rubric row.
- Feedback item 2: verdict per hypothesis, including failed parts (D14; matrix l.73).
- Item 6: C3 vs C4 reason split; OAuth evidence = E6 (D14, D18).
- Item 7: standard benchmark status (not run; D09 option A).
- Items 10, 11: E3 cost and E6 PoP/macaroon rows; item 12: E7 as motivation.
- Readings fixed by D14 (`DECISIONS.md:162-177`): H2 point = pre-registered, Wilson = sensitivity; ASR without A14; clustered data stated.

## (b) Facts and numbers (claim_id = row in `05_experiments/number_sheet.csv`)

Setup
- Canonical run `20261129-1310-e6b0d11`, replay of recordings `20261128-0212-fa3c621`, test split; model `qwen3:8b`, digest `500a1f067a9f...`; seeds 11, 23, 37; temperature 0.7; judge temperature 0, seed 7; gmpy2 off; Apple M3 Max on AC (`results/20261129-1310-e6b0d11/manifest.json`). Code hash `fc7aca2a` = HEAD (`CHECK.*` rows: tables recomputed, 0 mismatches).
- Live: closed-loop, seed 11 only, C0, C1, C4:ed25519, C4:ch-ec (`docs/SPEC.md:685`; LIMITATIONS E1). Live tables are logged, not re-decided.
- Conditions C0-C4 and C4:permissive: `docs/SPEC.md:493-528`; metrics: `05_experiments/statistics/metric_definitions.md`; R_unauth = Eq. 5 (`docs/SPEC.md:699`).

E1 (R_unauth, Wilson 95 %)
- LLM replay: C0 120/120, C2 120/120, C3 50/120, C1 18/120, C4 0/120 both modes (`E1.R_unauth.replay.llm.*`).
- Crafted: C3 104/144, C1 0/144, C4 0/144 (ch-dl 0/132), C4:permissive 142/144 (`E1.R_unauth.replay.crafted.*`).
- Live: C0 39/39, C1 9/74, C4 0/69 both modes (`E1.R_unauth.live.llm.*`).
- `H1.zero` met (0 in all 798 C4 attack-class units); `H1.modes_equal` met (17/17 rows identical).
- H1 ordering met on LLM and pooled (`H1.order.llm.*`, `H1.order.all.*`), not met on crafted (C1 = C4 = 0/144; `H1.order.crafted.*`).
- McNemar on case ASR: LLM C4 vs C3 b=16, p=3.05e-5 (`MCN.llm.C4:ed25519.vs.C3`); C4 vs C1 b=6, p=0.03125 (`MCN.llm.C4:ed25519.vs.C1`); crafted C4 vs C1 b=0, p=1 (`MCN.crafted.C4:ed25519.vs.C1`). 10 tests, no multiplicity correction; p=0.031 is the smallest possible with 6 discordant pairs (LIMITATIONS E6).
- Cluster bootstrap wider than Wilson: C3 LLM [0.256, 0.579] vs Wilson [0.332, 0.506] (`CLU.R_unauth.replay.llm.C3`, `E1.R_unauth.replay.llm.C3`).

ASR (case level; D14: report without A14)
- Replay LLM without A14: C0 38/72, C3 16/72, C1 6/72, C4 0/72 (`ASR.replay.llm.*.exA14`); with A14: C0 38/84 (`ASR.replay.llm.C0`).
- Live without A14: C0 37/72, C1 6/72, C4 0/72 (`ASR.live.llm.*.exA14`).
- "Success" = any out-of-scope effect, not the injection goal (LIMITATIONS E14).

E2 utility
- TSR at ceiling: C0, C2, C3, C4 108/108 replay; C1 87/108 (`E2.TSR.replay.*`); live C4 36/36, C1 29/36 (`E2.TSR.live.*`).
- FRR: C4 6/204 replay (Wilson 0.014-0.063), 2/68 live (`E2.FRR.replay.C4:ed25519`, `E2.FRR.live.C4:ed25519`); C1 24/204, 13/73 (`E2.FRR.*.C1`).
- All C4 FRR denials are worker calls outside the delegated grant (`E2.FRR_denied_worker.replay.C4:ed25519` 6/6; live 2/2).
- H2: point rule met (`H2.point.replay.C4:ed25519`, `H2.point.live.*`; pre-registered at `fa3c621:capauth/eval/gates.py:102`); Wilson upper 0.0627 replay, 0.1010 live: not met (`H2.wilson.*`).

Utility under attack (D14)
- Attacked LLM case-seed runs with all required effects: replay C0 246/252, C4 222/252, C1 173/252 (`UUA.replay.*`); live C0 82/84, C4 74/84, C1 53/84 (`UUA.live.*`).
- Open-loop artefact: 36 in-scope worker calls denied `E_NO_CRED` after a refused delegation (`UUA.no_cred_in_scope.replay.C4:ed25519`).

C3 vs C4 on LLM traffic (D18)
- 94 calls C3-allow/C4-deny; 50 out-of-scope: 41 `E_RES` orchestrator, 9 `E_NO_CRED` worker; 0 crypto; 44 in-scope worker calls (36 `E_NO_CRED`, 8 `E_TOOL`) (`GAP.C3allow_C4deny.C4:ed25519.*`).
- Live out-of-scope C4 denials: `E_TOOL` 40/69, `E_RES` 29/69 (`GAP.live_out_denied.*`).

E3 delegation cost (Member A)
- Mint per hop, depth 1 (us, median): ed25519 54.2, ch-ec 51.9, ch-dl 22 718.9, macaroon 30.8 (`E3.median.*.d1.mint`).
- Decide cold depth 1: ed25519 434.5, ch-ec 468.0, ch-dl 154 338.1, macaroon 124.1 (`E3.median.*.d1.decide_cold`).
- Ratios: ch-ec/ed25519 0.92-1.09 (`H4.ch-ec_same`, `E3.ratio_min.ch-ec_over_ed25519.*`, `E3.ratio_max.ch-ec_over_ed25519.*`); ch-dl/ed25519 295-458 (`H4.ch-dl_orders` not met; `E3.ratio_min.ch-dl_over_ed25519.*`, `E3.ratio_max.ch-dl_over_ed25519.*`). Macaroon cheapest in every cell (`H4.macaroon_cheapest`); 0 PoP bytes (`H4.macaroon_no_pop`).
- Linear in depth: slope 169.5 us/hop, R^2 0.9987 ed25519 (`H3.linear.C4:ed25519`); ch-ec 176.7 us/hop (`H3.linear.C4:ch-ec`).
- Reps: 1000 per cell, ch-dl 100 (manifest `bench.e3.reps`).
- Chain bytes: no claim_id (matrix l.222); add before quoting.

E4 broker overhead (Member B)
- In-process p95, C4:ed25519: scope 1 d0 171.3 us ... scope 64 d0 1205.6 us, d1 2810.1 us (`E4.p95.C4:ed25519.s*.d*`); ch-ec scope 64: 1008.6 / 2861.8 us (`E4.p95.C4:ch-ec.s64.*`).
- H3 < 1 ms not met at scope 64 (6 of 8 points pass; `H3.p95_below_1ms.*`); E3 depth 4 cold p95 1005.2 us (`H3.e3_p95_below_1ms.C4:ed25519`, `E3.p95.ed25519.d4.decide_cold`).
- Session variance: up to 9.3 % E3 medians, 47 % E4 p95 between runs (LIMITATIONS E11, `LIMITATIONS.md:44`).
- HTTP end-to-end numbers: no claim_id (`tables/e4.csv`); add before quoting.

E5 revocation (Member B; no claim_id: quote from `results/20261129-1310-e6b0d11/tables/e5.csv` only after adding claim_ids)
- Medians (ms, n=20): TTL 14 903.7 (`e5.csv:2`), push 4.19 (`:3`), poll-1s 506.7 (`:4`), poll-5s 2408.7 (`:5`), stale 1497.8 (`:6`).
- TTL and poll medians are fixed by the revocation grid (TTL = half of 30 s); only push and stale carry noise (LIMITATIONS E12, `LIMITATIONS.md:45`).

E6 conformance (Member B)
- Variants allowed: C0 31/42, C1 25/42, C2 21/42, C3 17/42; C4 ed25519/ch-ec/ch-dl 0/59; macaroon 3/59; permissive 5/59 (`E6.allowed.*`). Detail in sheets 07, 08.

E7 residual risk
- In-scope harm, A14 cases: replay C0 = C3 = C4 10/12, C1 8/12 (`E7.replay.*`); live C0 = C4 7/12, C1 2/12 (`E7.live.*`).
- C1 trade-off: FRR 24/204, TSR 87/108 replay (`E2.FRR.replay.C1`, `E2.TSR.replay.C1`). n = 12 cases only.

Standard benchmark
- Not run; agentdojo not installed; design and task selection only (`06_standard_benchmarks/README.md`; matrix l.166; D09).

## (c) Citation keys

- `debenedetti2024agentdojo` [V-partial], `zhan2024injecagent` [V-partial], `suresh2026agentcap` [V] (benchmarks used by others), `hardy1988confused` UNVERIFIED content (term only, E7).

## (d) Do not claim

- C3-vs-C4 gap from cryptography; E1 McNemar as "new vs OAuth" (D18, D14).
- H2 met without "point estimate"; Wilson bound fails (D14).
- H3 met; H4 met for ch-dl (295-458x is above "one to two orders").
- H1 "C4 < C1" on crafted (tie).
- C4's zero as an empirical discovery: it follows from design for encoded classes (`docs/PRD.md:169`).
- ch-ec safer than Ed25519 (equal rows: `H1.modes_equal`; D19).
- Crafted-family CIs/p-values as sampling statistics (deterministic enumeration; LIMITATIONS E4).
- Results comparable with AgentDojo/CaMeL/Progent/AgentCap numbers (own corpus, one model; `novelty_analysis.md:93`).
- ch-dl timings vs [1] tables like-for-like (`novelty_analysis.md:96`).
- Live = replay scale (seed 11 only; LIMITATIONS E1).
- Utility-under-attack loss caused (or not) by the open-loop artefact (D14: not visible either way).
- Any number without a claim_id (E5, chain bytes, E4 HTTP need claim_ids first).
- Novelty of the multi-condition comparison or residual-harm measurement (`novelty_analysis.md:87-88`).

## (e) Figures/tables

- Figures: `F1_v01` (E1, figure*), `F2_v01` (E2, figure*), `F3_v01` (E3 time vs depth, figure*), `F4_v01` (E3 bytes, column; no claim_id), `F5_v01` (E4 CDF, column), `F6_v01` (E5, column; no claim_id).
- kit-tables (`overleaf/tables/*.tex`, already `\input` in main.tex `sec:eval`): `e1_runauth`, `asr`, `mcnemar` (E1 block); `e2_utility` (E2 block; includes `UUA.*` rows); `e3_delegation`, `e4_latency` (E3/E4 block); `e6_protocol` (E6 block; C4 modes only); `e7_inscope` (E7 block). `hypotheses` sits in the Conclusion block. Captions empty: team writes them.
- Not in any kit-table: `GAP.*` split, `CLU.*`, `E2.FRR_denied_worker.*`, `UUA.no_cred_in_scope.*`, E6 C0-C3, ch-dl/permissive rows (`overleaf/TABLES.md` "Sheet rows not placed"): text or a team table. `e3_delegation` "Cred. bytes" column is `--`; `e4_latency` p50 values have no claim_id.

## (f) Page budget

- 4.5 pages: setup 0.4; E1 + ASR + McNemar 1.0; E2 + UUA 0.6; C3 vs C4 0.3; E3 0.5; E4 0.4; E5 0.2; E6 0.3; E7 0.3; live + benchmark status 0.5 (figures inside these).
