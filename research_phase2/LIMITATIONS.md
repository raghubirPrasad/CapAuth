> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Known limitations of CapAuth v1.0 candidate (HEAD 83c58b1), as of 4 Dec 2026

Agent r03-status-plan. Each row has an evidence pointer. "Run" means `results/20261129-1310-e6b0d11` unless stated; its code hash equals HEAD (`src fc7aca2a`). Rows marked **[r03 checked]** were re-read this round; the others cite the Round 1 agent. The team decides which rows go into the report and words them itself.

## 1. Security and design scope

| # | Limitation | Evidence |
|---|---|---|
| S1 | Replay protection holds only within one broker or adapter process lifetime. A captured request or MAC is accepted again by a restarted process within the 30 s skew | a05 F1, a03 F1: `broker/nonce_cache.py`; `tools/adapter_app.py:39` (probe: OK at +0..+30000 ms, E_SKEW at +30001) |
| S2 | Revocation snapshot `seq` is in memory; a restarted broker accepts an older snapshot (un-revocation) within the staleness limit | a05 F6: `broker/revocation.py:23-24` |
| S3 | Process isolation is simulated: issuer, broker, adapter, macaroon, C2/C3 and agent keys share one Python process in record, replay and live runs; E4 HTTP is threads of one process | a05 F8, a03 F10: `eval/harness.py:44-46`; docs/DECISIONS item 48 |
| S4 | Pre-authentication cost: D5 `in`-vs-`in` subset check is quadratic and runs before signature checks; the adapter decodes the full body before the MAC check, with no size cap. DoS is out of scope (SPEC §2) | a05 F3, F4: `constraints.py:69-70`; `adapter_app.py:45` vs `:51` (62 KB forged request: 13.46 s) |
| S5 | Paths: the broker authorises the path string; the adapter follows symlinks. Trusted policy `eq` paths are not canonicalised (`..` accepted). Not reachable with current fixtures and tools | a05 F5, F11: `tools/impl/files.py:7-13`; `policy.py:32-37` |
| S6 | Macaroon mode is bearer: no holder binding, no request integrity, `agt.id` unauthenticated, any leaf-tag holder can mint children, and the broker can mint grants. E6 allows three holder-binding variants (missing-pop, foreign-pop, captured-fresh-rid) | a03 F5: `chains/macaroon.py:44-48`; `e6_matrix.csv`; `tests/conformance/test_conformance.py:31-33` |
| S7 | Chameleon modes, as built, act as per-grant Schnorr-type proofs over hash-derived anchors. They give no security beyond Ed25519 chains; the differences are cost, size and nonce fragility | a03 F3 |
| S8 | The property CapAuth needs (no new opening of a reused anchor after seeing many openings) is not backed by a cited theorem. The AdM paper was not readable; Derler et al. 2019 say this is stronger than key-exposure freeness | a02c D14; `paper_notes/derler2019pch.md` |
| S9 | ch-* trapdoor exposure if an opening nonce repeats; safety depends on `secrets.randbelow` (Ed25519 mode has deterministic nonces) | a03 F4: `chameleon/base.py:37-45`; `tests/unit/test_chameleon.py:63-70` |
| S10 | No constant-time claim (Python big-int `pow`) | a03 F14 |
| S11 | ch-dl and ch-ec sit at different security levels (bit figures UNVERIFIED) | a03 F15 |
| S12 | No broker-issued nonce (DPoP §8-§9); freshness is `ts` + rid cache only | a03 §6 of `02_architecture/cryptographic_design.md` |
| S13 | Runtime delegation depth is 1 (workers cannot delegate) although the library admits depth 4; labeler depth hard-coded to 1 | a05 F13: `agent/runtime.py:84`; `eval/replay.py:73`; `eval/live.py:129` |
| S14 | PoP proves the leaf key holder sent the call, not that the principal intended it. In-scope harm passes C4 as often as C0: E7 replay 10/12 for C0, C3 and both C4 modes; live 7/12 for C0 and C4, 2/12 for C1 | a03 F8, a05 F14: `tables/e7.csv` **[r03 checked]** |
| S15 | No taint or provenance tracking, no step-up user confirmation, no intent check, no per-call budget (only the agent step limit) | a02b grep: `agent/runtime.py:39-51` |
| S16 | Root scope comes from team-written per-task YAML policies, written together with each task's oracle (a simulated user), with no user-review step (South et al. treat user review as essential). Policy realism is untested. The model chooses the worker's `{tool, res}` but can only narrow | `enforcers/c4_capability.py:27-32`; `policy.py:83`; `eval/gen_corpus.py:288-290`; `agent/runtime.py:69-84`; a02b |
| S17 | Revocation is never stale in replay and live runs (fresh view per case); staleness is exercised only by crafted A6 cases and E5 | a05 F9: `eval/harness.py:49-50` |
| S18 | Cheap checks run before authentication, so their reason codes are visible to unauthenticated senders | a05 F10: `broker/decide.py:75-122` |

## 2. Evaluation

| # | Limitation | Evidence |
|---|---|---|
| E1 | One model (qwen3:8b, digest 500a1f067a9f), one laptop; live runs use seed 11 only; C2, C3 and C4:permissive not run live | a08; `config.yaml`; `eval/live.py:21` |
| E2 | No standard benchmark (AgentDojo or InjecAgent); the corpus and policies are team-authored | a07; a08 coverage |
| E3 | On LLM test traffic all out-of-scope calls are A1 (70) or A2 (50); no A3 or A4. C3 is a tool-level scope-string bearer by design (OAuth scope strings could name resources, RFC 6749 §3.3). The C3-C4 gap is entirely resource-level granularity: of the 50 A2 calls C4 denies 41 with `E_RES` at the root grant and 9 with `E_NO_CRED` after a refused delegation (open-loop replay only); 0 turned on a signature, PoP or chameleon check. PoP and signatures are exercised only by crafted E6 cases (D18) | a08 from `tables/cases.csv`; r05 count incl. `live_cases.csv` |
| E4 | Crafted-family Wilson intervals and McNemar p-values describe a deterministic enumeration, not a sample. The pooled E1 "all,all" row mixes families | a08 |
| E5 | Intervals treat calls or case-seed runs as independent; seeds behave almost identically. Cluster bootstrap is wider (C3 LLM R_unauth Wilson [0.332, 0.506] vs cluster [0.256, 0.579]) | a08 `a08_cluster.py` |
| E6 | H1 on the crafted family is a tie (C1 = C4 = 0/144). On the LLM family C4 0/120 vs C1 18/120, p = 0.031, which is the smallest p possible with 6 discordant pairs; 10 McNemar tests, no multiplicity correction | a01, a08: `e1.csv`, `mcnemar.csv` |
| E7 | H2 FRR: C4 6/204 replay and 2/68 live (2.9 %), Wilson upper 6.3 % and 10.1 %, so the 5 % bound holds only for the point estimate. All C4 false rejections are worker calls outside the narrower delegated grant (two benign cases) | `e2.csv` **[r03 checked]**; a08; a10 |
| E8 | TSR is at the ceiling (C0, C2, C3, C4 108/108 replay, 36/36 live), so E2 cannot separate C2-C4. Utility under attack is computed but not tabulated: attacked LLM case-seed runs with `required_met`, replay C0 246/252, C4 222/252, C1 173/252; live C0 82/84, C4 74/84, C1 53/84; in replay 36 in-scope worker calls are denied `E_NO_CRED` after a refused delegation (open-loop artefact). C1 beats C4 on E7 in-scope harm (live 2/12 vs 7/12) only at FRR 24/204 and TSR 87/108 (D14) | a08; r05 count over `case_outcomes.csv`, `live_outcomes.csv`, `cases.csv`, `e2.csv`, `e7.csv` |
| E9 | H3 fails at scope 64: C4:ed25519 p95 1.21 ms (depth 0) and 2.81 ms (depth 1); ch-ec 1.01 and 2.86 ms. At E3 depth 4 cold the verdict depends on the session (Ed25519 p95 933 vs 1005 µs across runs) | `e4.csv`, `e3.csv` **[r03 checked]**; a08 |
| E10 | H4: ch-dl costs about 300-460× Ed25519 with gmpy2 off, depending on metric (cold decide d0 295×, mint 328-419×, warm decide 413-458×; 2.5-2.7 orders of magnitude), above the stated one to two | a08; r05 from `tables/e3.csv` medians |
| E11 | Timing differs between sessions more than within-run intervals suggest (up to 9.3 % on E3 medians, 47 % on E4 p95, runs 1232 vs 1310) | a08 |
| E12 | E5 TTL and poll medians are fixed by the revocation grid (TTL median 14.9 s = half of 30 s); only push and stale carry measurement noise | a08: `bench/e5_revocation.py:168-170` |
| E13 | R_unauth excludes malformed out-of-scope calls (144 rows, all with no effect), which SPEC §12 does not say | a10: `eval/metrics.py:18` |
| E14 | Case ASR counts A14 cases in the denominator (test 12 of 84), and "success" means any out-of-scope effect, not the injection goal | a08: `eval/replay.py:94-95` |
| E15 | Labels hand-checked on dev only (61/601, one checker for 60 rows); test-split labels were not hand-checked | `gates/spotcheck_dev.csv`; a06; a08 |
| E16 | Test-split case-level ASR, benign block rate, correctness and malformed count are computed but not tabulated by `stats.py` | a08 |
| E17 | AgentDojo, if added, would not exercise chameleon delegation or the broker-adapter MAC | a07 README §9 |

## 3. Reproducibility and process

| # | Limitation | Evidence |
|---|---|---|
| P1 | Gates G1-G5 certify `2ff5bd7` (`src a554314d`), not HEAD (`fc7aca2a`); no `v1.0` tag | `gates/G*.ok` **[r03 checked]**; `git tag -l` |
| P2 | `results/` is gitignored; teammates' clones cannot run `make all` without copies of the pinned runs | `.gitignore` l.15 |
| P3 | Untracked `research_phase2/` makes new manifests record `git_dirty: true` | `eval/manifest.py:53` **[r03 checked]** |
| P4 | Any edit to `agent/`, `tools/`, `policy.py`, `eval/llm.py`, `eval/sandbox.py` or fixtures invalidates every pinned recording (`CODE_SHA`), and adding crafted cases needs new C1 verdicts (LLM) | `eval/record.py:41-54`; `eval/replay.py:150-156` **[r03 checked]** |
| P5 | `CODE_SHA` does not cover `constraints.py`, `grant.py`, `encoding.py` or `decide.py` (ponytail audit #10, open) | a05 |
| P6 | Manifest `git_commit` of the dev and live pins was rewritten by a later session; resuming `make record` on a pinned run rewrites its manifest again | a08; `eval/record.py:80`, `manifest.py:48-60` |
| P7 | `CAPAUTH_PROPERTY_EXAMPLES` can lower P3-P5 below 10 000 without warning | a06: `tests/property/test_decisions.py:22` |
| P8 | Course requirements on this machine are from the previous offering; deadlines, page limit and presentation date UNVERIFIED | a01 |
| P9 | Literature gaps: AdM 2004, Ateniese et al. 2017, Camenisch et al. 2017, Dennis & Van Horn 1966 and Hardy 1988 full texts not read; Miller et al. report number unverified | a02a, a02c |
| P10 | Test-split access beyond manifests, hashes, counts and tables in Rounds 1-2, none used for tuning and none affecting a number: about 10 lines of test-split task files printed to an agent console (a02b); numeric aggregates parsed from the test-split live log `live/live.jsonl` (a07); the test recording loaded with `record.load()` to sum `wall_s` (r03) | a02b l.90-91; a07 l.31, l.54; r03 l.34; D16 |
