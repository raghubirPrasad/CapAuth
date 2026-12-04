> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 11: Limitations and Future Work (main.tex `sec:limits`; outline section_plan[10])

Writer: Member C. Budget: 1.0 page.

## (a) What it must do

- Course: attacks and limitations (Phase 3 item 4, G18); Phase 1 template "Challenges and Limitations" (`course_requirements.md` §4).
- Feedback item 7 (matrix l.160-175): no standard benchmark run; say what was done instead.
- Items 9 and 12 (matrix l.194-209, l.245-260): taint-aware arguments and step-up confirmation not implemented; future work; prior designs exist.
- Map every `LIMITATIONS.md` row to this section or "omit, with reason" (main.tex `sec:limits` comment; plan R6-02).
- PRD §14 carry-overs (`docs/PRD.md:280-283`): broker sees query, tool name, timing, output (no privacy from it); a permitted action can still be unhelpful; other papers' numbers not comparable.

## (b) Facts (row ids = `research_phase2/LIMITATIONS.md`)

Must state (affect headline claims)
- S3 simulated isolation, one process (`LIMITATIONS.md:13`).
- S1 replay protection per process lifetime only (`:11`); S2 revocation rollback after restart (`:12`).
- S7 chameleon modes no stronger than Ed25519; S8 no cited theorem for repeated openings; S9 nonce-reuse trapdoor exposure (`:17-19`).
- S14 PoP proves holder, not intent; E7 C4 = C0 (`:24`; `E7.live.C4:ed25519`, `E7.live.C0`).
- S15 no taint, step-up, intent check or per-call budget (`:25`).
- S16 team-written policies, no user review, realism untested (`:26`).
- E1 one model (`qwen3:8b`), one laptop; live seed 11 only; C2, C3, permissive not live (`:34`).
- E2 no standard benchmark; team-authored corpus and policies (`:35`).
- E3 C3 is tool-level by design; C3-C4 gap = resource granularity, 0 from crypto (`:36`; `GAP.C3allow_C4deny.C4:ed25519.crypto`).
- E7 H2 holds for point estimate only (`:40`; `H2.wilson.replay.C4:ed25519`).
- E9/E10 H3 fails at scope 64; H4 ch-dl 295-458x (`:42-43`; `H3.p95_below_1ms.C4:ed25519`, `H4.ch-dl_orders`).
- S13 runtime delegation depth 1 (`:23`).

Should state if space
- S6 macaroon is bearer (`:16`); S12 no server nonce (`:22`); S17 revocation never stale in replay/live (`:27`); E4 crafted CIs describe an enumeration (`:37`); E5 clustering (`:38`); E8 TSR at ceiling (`:41`); E11 timing variance between sessions (`:44`); E13 R_unauth excludes malformed calls (`:46`); E14 ASR definition (`:47`); E15 test labels not hand-checked (`:48`).

Candidates to omit with a reason (engineering/process)
- S4 pre-auth DoS (DoS out of scope), S5 paths (not reachable), S10/S11, S18; P1-P10 process rows (P8 course facts UNVERIFIED; P10 test-split accesses belong in the D16 disclosure if anywhere).

Future work candidates (each has prior designs: `novelty_analysis.md:98`, `:120-123`)
- Step-up confirmation as a separate condition, crafted cases only (D02 option B, `DECISIONS.md:19-37`).
- Taint-aware arguments (D02 option C; needs re-recording).
- Broker-issued nonce / boot-epoch rule for restart replay (D02 option D; matrix l.235).
- AgentDojo: LLM-free ground-truth replay (D09-E) or Tier S/M run; recommended pinned version `agentdojo==0.1.35`, banking + slack (matrix l.166).
- Resource-qualified bearer baseline C3+ (D18 option b).

## (c) Citation keys

- `debenedetti2024agentdojo` [V-partial], `zhan2024injecagent` [V-partial], `correa2026capbinding` [V], `shi2025progent` [V], `suresh2026agentcap` [V], `debenedetti2025camel` [V-partial], `costa2025fides` [V-partial]; `kim2025pfi`, `zhong2025rtbas` UNVERIFIED (abstract only).

## (d) Do not claim

- That taint, step-up or C3+ results exist (none built).
- That a future AgentDojo run would exercise chameleon delegation or the adapter MAC (it would not: LIMITATIONS E17, `:50`).
- That a07's 42/144 banking and 14/85 slack "tool scope cannot block" figures are measured (AST approximation, not executed; matrix l.174).
- Taint or step-up as new contributions (prior designs).
- Hours/effort estimates as facts (UNVERIFIED).

## (e) Figures/tables

- None. Optional compact table: limitation -> effect on which claim -> pointer.

## (f) Page budget

- 1.0 page (limitations 0.7, future work 0.3).
