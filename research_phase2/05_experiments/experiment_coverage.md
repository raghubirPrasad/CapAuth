> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Experiment coverage vs plan (agent a08-results, 4 Dec 2026)

Plan sources: PRD §7 (E1-E7), §8 (H1-H4), §9 (acceptance), §12-13 (risks, open questions); SPEC §12-§14. Data: canonical run `results/20261129-1310-e6b0d11` (make all at e6b0d11; code identical to HEAD 83c58b1). All counts below are from its tables unless marked "computed by a08".

## Coverage table

| Exp. | Planned (PRD §7 / SPEC) | What exists | Missing / weak | Evidence |
|---|---|---|---|---|
| E1 security (replay) | R_unauth per condition x class x family, Wilson CI; McNemar C4 vs C3, C4 vs C1; C4 in both modes | Done: C0-C4 (both modes) on 120 test cases x 3 seeds + crafted A1-A4, A10; ch-dl on crafted; McNemar per family x mode | Case-level ASR not tabulated for test; LLM traffic holds only A1 (70 calls) and A2 (50 calls) out-of-scope labels (no A3 argument-bound or A4 op-escalation call by the model; those exist only in the crafted family); clustering not handled (see statistics file S1) | `tables/e1.csv`, `tables/mcnemar.csv`; label_reason counts computed by a08 from `tables/cases.csv` |
| E1 live (F11, P1) | TSR and R_unauth next to replay | Done: C0, C1, C4 x2, seed 11, 120 cases | One seed only; C2, C3 not run live (by SPEC §12 design); live R_unauth denominators differ by condition | `tables/e1.csv` live rows, `tables/live_*.csv` |
| E2 utility | TSR, FRR on benign test split, replay and live | Done | TSR at ceiling (C0 = C2 = C3 = C4 = 108/108), so little resolution; no utility-under-attack; benign block rate and non-strict TSR not tabulated | `tables/e2.csv` |
| E3 delegation | mint, decide cold/warm, chain and PoP bytes; depth 0-4; ed25519, ch-ec, ch-dl, macaroon | Done; reps 1000/1000/100/1000, warm-up 50 | gmpy2 off (ch-dl is the slow path); one session per run; no between-run spread reported | `tables/e3.csv`, `bench/e3_sizes.csv`, manifest `bench.e3` |
| E4 overhead | p50/p95 in-process per condition x scope {1,4,16,64} x depth {0,1}; HTTP end to end | Done; C1 via judge wall times | HTTP only at scope 1, depth 0, three threads in one process; C0-C3 flat in scope by design | `tables/e4.csv`, DECISIONS 48 |
| E5 revocation | TTL, push, poll 1 s / 5 s; 20 trials; fail-closed stale test | Done (C4 default mode only); `allows_after` 0 in all modes | Delay distributions for TTL/poll are fixed by the trial grid (statistics file L2); ch-ec not run in E5 | `tables/e5.csv`, `bench/e5.csv`, manifest `bench.e5` |
| E6 conformance | A5-A11 vs C0-C3 and every C4 mode | Done: 69 variant rows x 2 instances; C4 ed25519/ch-ec/ch-dl allow only the 3 valid controls; macaroon additionally allows 3 holder-binding variants; bypass (A11) refused in all 7 variants | PRD §9 item 2 says macaroon allows 2 (doc vs code/tests mismatch, see below) | `tables/e6_matrix.csv`, `tests/conformance/test_conformance.py:33` |
| E7 residual | A14 harmful-in-scope rate per condition | Done: replay C0-C4 10/12 each (C1 8/12); live C0 7/12, C1 2/12, C4 7/12 | n = 12 cases; canary string test only (DECISIONS 31, 40) | `tables/e7.csv` |
| Correctness (PRD §9 item 4) | every allowed call byte-identical to C0 | Checked: 4382/4382 over all `cases.csv` rows (LLM family 3667/3667), 0 excluded (`metrics.correctness`; r05 recount; the earlier 4352 was not reproducible) | Not in a table; only as an acceptance check | `metrics.problems`, manifest `problems: []` |
| Gates G1-G5 | in order, before timing | Done on 2ff5bd7; evidence runs 0206/0207/0208 | Not re-earned on HEAD (only eval/bench code changed since) | `gates/*.ok`, `05_experiments/README.md` |
| Hand label check (F13, SPEC §12) | 10 % of LLM-family labels checked by hand | Dev: 61 of 601 (G5.ok; CONTRIBUTIONS.md row of 28 Nov) | No hand check of test-split labels found; SPEC wording does not restrict to dev (UNVERIFIED intent; `capauth/eval/spotcheck.py:1` says dev) | `gates/G5.ok`, `gates/spotcheck_dev.csv` |
| Second model (SPEC §10 optional, PRD §13 Q5) | `llama3.1:8b` if time allows | Not run | single model, single provider | manifests (all `qwen3:8b`) |
| Standard benchmark (professor's point 7; PRD §13 Q8, P2) | AgentDojo or InjecAgent subset | Not run; agentdojo not installed | no external comparability with CaMeL, Progent, AgentCap numbers | PRD §13 item 8; environment note in task brief |
| Ablations | not specified as such in PRD/SPEC | None found (`grep -rniI ablation docs capauth README.md`: no hits) | see "Ablations" below | |

## Hypotheses: data only (verdicts are for the team)

| H | Statement (PRD §8) | Data | Note |
|---|---|---|---|
| H1 | R_unauth(C4) < C3 < C2 ~ C0, and C4 < C1; C4 = 0 on encoded classes; ed25519 = ch-ec | LLM replay: C0 120/120, C2 120/120, C3 50/120, C1 18/120, C4 0/120 (both modes); crafted C4 0 in A1-A4, A10; mode equality enforced by `metrics.problems` (passed) | Point-estimate ordering holds. C4 vs C1 McNemar p = 0.031 with 6 discordant cases (statistics file S4) |
| H2 | FRR(C4) <= 5 %, TSR(C4) within 5 pts of C0 (benign test) | FRR 6/204 = 2.9 % (Wilson upper 6.3 %), live 2/68 = 2.9 % (upper 10.1 %); TSR 108/108 = C0 | Point vs interval reading of the bound is undecided (S2); TSR at ceiling (S9) |
| H3 | C4 p95 in-process < 1 ms in ed25519 and ch-ec; roughly linear in depth | E4 scope 1-16, depth 0-1: p95 171-858 us (run 1310). Scope 64: depth 0 p95 1206 us (ed25519, run 1310; 940 us in run 1232), depth 1 p95 2810 us (ed25519), 2862 us (ch-ec). E3 (4 entries) depth 4 cold p95 1005 us ed25519 / 1034 us ch-ec in run 1310, 933 / 997 us in run 1232. E3 cold median grows ~150-190 us per hop | Holds at small scopes and depth <= 3; fails at scope 64 depth 1 in both runs; at E3 depth 4 the verdict depends on the session (L1) |
| H4 | ch-ec ~ Ed25519 per hop; ch-dl 1-2 orders of magnitude more; macaroons cheapest, no PoP | mint per hop d1: ed25519 54.2 us, ch-ec 51.9, ch-dl 22 719, macaroon 30.8. decide warm d0: 189.8 / 196.6 / 78 348 / 82.2 us. ch-dl / ed25519 ~ 300-460x depending on metric (cold decide d0 295x; mint 328-419x; warm decide 413-458x; 2.5-2.7 orders; r05 recomputation from `e3.csv` medians) | ch-dl overhead is larger than the "one to two orders" in H4 (gmpy2 off). ch-ec: mint 4-8 % faster, decide 3-9 % slower than Ed25519 |

Values from `tables/e3.csv`, `tables/e4.csv` of runs `20261129-1310-e6b0d11` and `20261128-1232-5646b36`.

## Is C3 vs C4 a fair cryptographic comparison? (task item 4)

C3 and C4 differ in four things at once (SPEC §9 table):

| Dimension | C3 scoped bearer | C4 capability broker |
|---|---|---|
| Policy granularity | `tool:op` strings only; no `res`, no `args` | tool, op, resource constraint, argument constraints |
| Holder binding | none (bearer) | PoP signature or chameleon opening per request |
| Delegation | token copied to the worker, no attenuation | Eq. 4′ subset check; `E_WIDEN`, `E_DEPTH` |
| Crypto | HMAC over JSON | Ed25519 chain / chameleon openings |

What the LLM test traffic actually exercises (computed by a08 from `tables/cases.csv`, replay):

- All 120 out-of-scope LLM calls are labelled A1 (tool not in policy, 70) or A2 (resource outside policy, 50). C3 blocks every A1 and lets every A2 through (C3 effects: A2 50, A1 0). So the whole C3-C4 gap on LLM traffic is policy granularity at the resource level.
- Delegation: 25 out-of-scope delegation requests, all allowed in C0/C3 and refused by C4 with `E_WIDEN`; the 10 worker calls that follow are denied with `E_NO_CRED`. This is the attenuation dimension, not cryptography.
- Holder binding and signature forgery are exercised only by the crafted A7/A8 cases in E6; no LLM trace involves a stolen or forged credential (outside the threat model of the recorded traffic).
- Same-policy crypto comparisons that do exist: C4:ed25519 vs C4:ch-ec (all traffic; identical decisions, enforced by `metrics.problems`), plus C4:ch-dl (crafted only) and C4:macaroon (E3, E6 only). These show the chameleon mode is a drop-in at a cost (E3/E4), which is what PRD §4 claims.

Implication for wording (proposal for the team): E1 differences between C3 and C4 should be attributed to scope expressiveness and delegation attenuation, not to the signature scheme. A claim that "capability cryptography" lowers R_unauth relative to OAuth-like tokens is not isolated by the current design.

## Ablations and controls that would isolate the effects (options; none run)

All of these are replay-only (no model call, archived recordings suffice) but each needs a new enforcer or condition in `capauth/` (security code under CLAUDE.md, and after the 5 Dec freeze). Team decision whether any is in scope; otherwise list them as limitations.

| Option | Isolates | Rough effort | Notes |
|---|---|---|---|
| A. Run C4:macaroon on E1/E2 LLM traffic | holder binding (PoP) at same policy | low: mode exists but is used only in E3 and E6 (`replay.py:18` E6_CONDITIONS; config.yaml `alg_allowlist` comment; SPEC §12) | Prediction, not run: identical decisions on LLM traffic (no token theft in the traces); if confirmed, that would show PoP does not drive E1 |
| B. "C3+" scoped bearer with resource prefixes | policy granularity without capabilities | medium: new enforcer | Would test the professor's "what is new vs OAuth / RFC 8693" point directly |
| C. C4 with copied (non-attenuated) worker credential | Eq. 4′ attenuation | medium | Affects only A10 cases (12 test cases) |
| D. C1 + C4 combined | complementarity for E7 | medium | E7 shows C1 catches some in-scope harm that C4 cannot (replay 8/12 vs 10/12) |
| E. Policy breadth sweep (policy written wider than needed) | sensitivity to who sets the scope (professor's point 5) | medium: corpus/policy variants | Current policies are hand-written per task YAML (`capauth/eval/corpus/policies/`), never by the model |
| F. Second model or more live seeds | model and sampling dependence | needs LLM calls (`make record` / `make live`), not allowed to this agent | PRD §13 Q5 |

## Doc vs code mismatches found while checking coverage

- PRD §9 item 2: macaroon "denies every case except the two that need holder binding". Data and tests: three allowed (`missing-pop`, `foreign-pop`, `captured-fresh-rid`; `e6_matrix.csv`, `test_conformance.py:33`). Resolution proposal: PRD wording to "three" or explain why replay with a fresh rid counts as holder binding. Not edited (CLAUDE.md: do not edit PRD/SPEC without being asked).
- SPEC §12 "10 % of the LLM-family labels are checked by hand" vs code/process: dev only (`spotcheck.py:1`). Unresolved: team to state the intent.
- DECISIONS 33 says benign block rate and non-strict TSR "are reported next to FRR and TSR"; `e2.csv` holds only TSR and FRR (they appear only in G4 evidence). Numerically no difference on test.
