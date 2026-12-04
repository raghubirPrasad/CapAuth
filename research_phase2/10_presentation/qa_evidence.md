> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Presentation Q&A evidence sheet (plan R3-04)

Agent p04-qa-evidence, 4 Dec 2026, repo HEAD `83c58b1`. Pointers only: no answers are written here. The team writes and says its own answers.

## 0. Conventions

- Code and doc paths are relative to the repo root (`capauth/...`, `docs/...`, `tests/...`, `demo/...`). Note paths are relative to `research_phase2/`.
- `RUN` = `results/20261129-1310-e6b0d11/`, the canonical run: test-split replay of recording `20261128-0212-fa3c621` plus live log `20261128-1143-45c103c`. Manifest: `git_dirty false`, `problems []`, `src_sha256 fc7aca2a…` (same code hash as HEAD), `model_digest 500a1f067a9f…`, `env.gmpy2 false`.
- Every value in a "Numbers" table was recomputed this session from `RUN/tables/*.csv` or `RUN/bench/*.csv`. For `cases.csv` and `live_cases.csv`, only these columns were aggregated: `source`, `family`, `condition`, `kind`, `label`, `label_reason`, `decision`, `reason`, `agent`. The `family` filter was used to separate LLM from crafted rows. Scripts: scratch `p04-qa-evidence/agg.py`, `util.py`, `ratios.py`.
- Code line numbers were re-read at HEAD this session unless marked "(not re-checked)".
- The number sheet (plan R3-05, `05_experiments/number_sheet.csv`) is the master list. If a value here and the sheet disagree, re-check both against the table.
- Each question has three parts: **Pointers** (where to look), **Numbers** (value, file, row and filter) and **Gaps** (what is missing or UNVERIFIED).

## Index

| Q | Likely question | Trigger | Main evidence |
|---|---|---|---|
| Q1 | The Phase I survey was weak and partly off topic. What changed? | Professor item 3 | `01_literature/` |
| Q2 | Where are Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent and IsolateGPT, and which did you build? | Professor item 4 | paper notes; `chains/macaroon.py`; E3, E6 |
| Q3 | Who sets the grant scope? | Professor item 5 | `policy.py`, `runtime.py`, `delegate.py`; `cases.csv` delegate rows |
| Q4 | What is new compared with OAuth and RFC 8693? Why not OAuth + DPoP, or AAT -02? | Professor item 6; D18; D02 AAT caveat | `rfc9449.md`, `niyikiza2026aat.md`, `rfc8693.md`; E6 |
| Q5 | Why no AgentDojo or InjecAgent? | Professor item 7; D09 | `06_standard_benchmarks/` |
| Q6 | What does the chameleon hash add over Ed25519? | D19; a03 F3, F4 | `crypto_findings.md`; P3; E1, E3 |
| Q7 | Is C3 a strawman? | D18 | `c3_scoped.py`; `cases.csv` A2 rows |
| Q8 | What happens on a broker restart? | a05 F1, F6; a03 F1 | `nonce_cache.py`, `revocation.py`; E5 |
| Q9 | Why is C1 better than C4 on E7 in-scope harm? | D14 E7 row | `e7.csv`, `e2.csv`, outcomes |
| Q10 | How do you know you did not tune on the test split? | `prerun-freeze` tag; D16 | manifests; `gen_corpus.py` guard; git log |
| Q11 | What does ch-dl cost? | H4; D14 | `e3.csv`, `e3_sizes.csv` |
| Q12 | H1 verdict | PRD §8 | `e1.csv`, `mcnemar.csv` |
| Q13 | H2 verdict | PRD §8; D14 | `e2.csv`; G4 code at `fa3c621` |
| Q14 | H3 verdict | PRD §8 | `e4.csv`, `e3.csv` |
| Q15 | H4 verdict | PRD §8 | `e3.csv`, `e3_sizes.csv` |
| Q16 | How real is the isolation between issuer, broker and adapter? | a05 F8; a03 F10 | `harness.py`; SPEC §6.6; bypass |
| Q17 | What if the policy itself is wrong? | LIMITATIONS S16 | `gen_corpus.py`; C4:permissive; E7 |
| Q18 | Is the code you demo the code you measured? | release hygiene | manifest; `gates/`; tags |

---

## Q1. Professor item 3: weak survey, off-topic papers

**Pointers**

| Where | Holds |
|---|---|
| `PROFESSOR_FEEDBACK_MATRIX.md` l.76-91 | item 3 row: Phase I classes, r1-r8 reclassification, required improvement, status "In progress" |
| `01_literature/phase1_reference_classification.md` §1 | r1 direct; r5 supporting; r2, r4 contextual; r3, r6, r7, r8 out of scope |
| `01_literature/literature_matrix.csv`, `matrix_standards.csv`, `matrix_agents.csv`, `matrix_crypto.csv` | per-source matrices |
| `01_literature/paper_notes/` (42 files, `ls` this session) | one note per source, with section and page pointers |
| `RESEARCH_GAP.md` §2 (coverage counts), §5 l.82-91 (threats to validity) | gap derivation; bounded search |
| `DECISIONS.md` D15 l.178-182 | drop or demote r3, r6, r7, r8; journal-window question |
| `01_literature/paper_notes/diazsanchez2025dnssec.md` | directly relevant paper not cited in Phase I (matrix l.82) |

**Numbers.** None from `RUN`.

**Gaps.** The survey text does not exist (team-owned). Full texts not read: AdM 2004, Ateniese et al. 2017, Dennis & Van Horn 1966, Hardy 1988 (LIMITATIONS P9 l.64). Whether the Phase I journal-only window still applies is open (D01, D15).

## Q2. Professor item 4: capability tokens and OAuth-family standards, and which were built

**Pointers**

| Where | Holds |
|---|---|
| `PROFESSOR_FEEDBACK_MATRIX.md` l.110-124 | per-source table: citekey, note file, verified facts, relation to code |
| `01_literature/paper_notes/{birgisson2014macaroons,biscuit2025spec,ucan2026spec,rfc8693,rfc9449,spiffe2026,debenedetti2025camel,shi2025progent,wu2025isolategpt}.md` | the named sources |
| `capauth/chains/macaroon.py:44-48` | macaroon mode: empty pop, `verify_pop` always True (bearer) |
| `capauth/enforcers/c4_capability.py:38-42`; `capauth/broker/decide.py:118-120` | PoP made over `Req \ pop` (D10) |
| `tests/conformance/test_conformance.py:31` | `test_macaroon_allows_only_the_holder_binding_family` |
| `capauth/eval/harness.py:44-46` | all keys loaded in one process (no SPIFFE-style workload identity) |
| `02_architecture/cryptographic_design.md` §5 l.162-180, §11 l.274-297 | macaroon mode; the four C4 modes compared |
| `DECISIONS.md` D02 l.19-37 | Macaroon-style delegation and DPoP-style PoP were built before the feedback (`9dc36bf`, 25 Nov) |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Mint one hop, depth 1, median | macaroon 30.833 µs; ed25519 54.167 µs | `tables/e3.csv` | `metric=mint, depth=1`, `mode` in {macaroon, ed25519} |
| Chain bytes at depth 4 | macaroon 2176; ed25519 2628; ch-ec 2618; ch-dl 5539 | `bench/e3_sizes.csv` | `depth=4` |
| PoP bytes | macaroon 0; ed25519 64; ch-ec 64; ch-dl 512 | `bench/e3_sizes.csv` | `pop_bytes` column |
| Macaroon attack rows that are allowed | 3: `A7 captured-fresh-rid`, `A8 missing-pop`, `A8 foreign-pop` | `tables/e6_matrix.csv` | column `C4:macaroon == allow`, excluding `attack_class=control` |

**Gaps.** Biscuit, UCAN, RFC 8693, DPoP (wire format), SPIFFE and IsolateGPT exist only as literature notes; no code or experiment compares against them (matrix l.107). Macaroon mode never ran on LLM traffic (`config.yaml` l.7 comment; E3/E6 only).

## Q3. Professor item 5: who sets the grant scope

**Pointers**

| Where | Holds |
|---|---|
| `docs/SPEC.md` §4.1 (l.111) | task policy YAML = "single source of truth" |
| `capauth/eval/gen_corpus.py:288-290` | `policy_of`: `allow` and `oracle.required_effects` are written in the same call (team acts as simulated user) |
| `capauth/policy.py:83-85` | `scope()`: C4 root scope = policy `allow` entries |
| `capauth/enforcers/c4_capability.py:27-32`; `capauth/issuer.py:20-24` | issuer signs the root grant from `policy.scope()` |
| `capauth/agent/runtime.py:34-37` | provisioning happens before the first model turn |
| `capauth/agent/runtime.py:69-84` | `delegate` meta-tool: the model picks the worker's `{tool, res}`; `inherit_args` adds bounds from the policy; workers get `may_delegate=False` (l.84) |
| `capauth/policy.py:114-129` | `inherit_args`: argument bounds copied from the covering policy entry |
| `capauth/delegate.py:13-16, 31-45` | Eq. 4′ `attenuates`, checked before a hop is minted |
| `capauth/broker/decide.py:94-96` | D5 re-check of Eq. 4′ at the broker |
| `demo/playground.py:46-71`; `demo/scenarios.yaml` | demo only: a user types the policy YAML; no results come from it |
| Tests: `tests/unit/test_agent.py:99, 112, 119`; `tests/unit/test_policy.py:71, 79`; `tests/unit/test_broker.py:240, 254` | worker narrower, no delegate tool; widening refused; inherited bounds; lifetime from policy |
| `PROFESSOR_FEEDBACK_MATRIX.md` l.126-141 | item 5 row, incl. the two precisions (LLM narrows for workers; team-written root policies) |
| `02_architecture/threat_model.md` §5 l.54-60 | who sets scope, as built |
| `LIMITATIONS.md` S16 l.26 | no user-review step; policy realism untested |
| `01_literature/paper_notes/niyikiza2026aat.md` l.45 | AAT leaves the user-to-root mapping to deployments (L313-316) |
| `01_literature/paper_notes/rfc6749.md` l.53 | OAuth analogue: resource owner consent + AS decides (§1.1, §3.3) |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| LLM delegate requests, replay | 35 allowed `OK`, 25 refused `E_WIDEN` (each C4 mode) | `tables/cases.csv` | `family=llm, kind=delegate, condition=C4:ed25519` (same for `C4:ch-ec`), group by `decision, reason` |
| LLM delegate requests, live | 12 allowed `OK`, 61 refused `E_WIDEN` (each C4 mode) | `tables/live_cases.csv` | `kind=delegate, condition=C4:ed25519` (same for `C4:ch-ec`) |
| C4 R_unauth, LLM replay | 0/120 | `tables/e1.csv` | `source=replay, family=llm, condition=C4:ed25519`, sum of rows A10 (0/12), A12 (0/31), A13 (0/77) |
| C4 R_unauth, live | 0/69 | `tables/e1.csv` | `source=live, condition=C4:ed25519, family=all, attack_class=all` |
| Crafted widening variants | `extra-tool`, `extra-op`, `wider-res`, `wider-range`, `dropped-arg` → `E_WIDEN` in every C4 mode | `tables/e6_matrix.csv` | `attack_class=A10` |

**Gaps.** No user-review or consent step; policy realism untested (see Q17). Invariants "root scope equals policy" and "provision before chat" have no direct regression test (a05; matrix l.140).

## Q4. Professor item 6: what is new vs OAuth and RFC 8693; why not OAuth + DPoP, or AAT -02

**Pointers**

| Where | Holds |
|---|---|
| `DECISIONS.md` D02 l.26 | AAT caveat: both built directions are already in AAT -02 (§1.1 L317-330; §7.2 `aat_tool`, `hta`) |
| `DECISIONS.md` D18 l.197-205 | C3+ or stated limitation |
| `PROFESSOR_FEEDBACK_MATRIX.md` l.149-158 | two-layer comparison (core OAuth vs AAT -02); remaining items |
| `01_literature/paper_notes/rfc9449.md` l.41 | DPoP does not cover body or headers (§4.2, §11.7); extensions allowed |
| `01_literature/paper_notes/rfc9449.md` l.73-91 | DPoP-to-CapAuth mapping table; no server nonce in CapAuth (§8-§9); pre-generation (§11.2) |
| `01_literature/paper_notes/niyikiza2026aat.md` l.16-54 | AAT -02: holder-signed hops, I1-I6, PoP JWT (§7), no revocation (§9.8 L2973-2993), not mitigated in-scope exfiltration (L2722-2770) |
| `01_literature/closest_work_agents.md` §4 l.103-129 | CapAuth vs AAT -02, row by row ("same", "different", "CapAuth adds", "CapAuth lacks") |
| `01_literature/paper_notes/rfc8693.md` l.64-87 | OAuth stack vs CapAuth table; RFC 8693 §4.1 actors "informational only"; RFC 9396 §6.1 no comparison semantics |
| `02_architecture/cryptographic_design.md` §6 l.181-199 | PoP vs DPoP |
| `capauth/broker/decide.py:88-93` | D4: missing or old revocation view denies (`E_REVOCATION_STALE`) |
| `capauth/enforcers/c3_scoped.py:1, 27-33`; `capauth/policy.py:87-89` | C3 = `tool:op` strings only |
| `docs/PRD.md` l.54-58 | §2.1 claims 1-3 and "Not claimed" line |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Rows where C3 allows and C4:ed25519 denies (17) | `A5 not-yet-valid` → `E_TIME`; `A6 revoked`, `revoked-ancestor` → `E_REVOKED`; `A6 stale-view`, `no-view` → `E_REVOCATION_STALE`; `A7 same-rid` → `E_REPLAY`; `A7 stale-ts`, `future-ts` → `E_SKEW`; `A7 captured-fresh-rid`, `A8 missing-pop`, `A8 foreign-pop` → `E_POP`; `A9 aud-request`, `aud-grant` → `E_AUD`; `A10 wider-res`, `wider-range`, `dropped-arg` → `E_WIDEN`; `A10 prefix-no-slash` → `E_PARSE` | `tables/e6_matrix.csv` | `C3 == allow` and `C4:ed25519` not in {allow, n/a} |
| Rows where C3 also denies (14, all `E_BEARER`) | `A5 exp`, `exp+1`; ten A8 tamper rows (`root-scope-edit` … `chain-empty`); `A10 extra-tool`, `extra-op` | `tables/e6_matrix.csv` | `C3 == E_BEARER` |
| E5 revocation delay, median | push 4.19 ms; poll-1s 506.7 ms; poll-5s 2408.7 ms; ttl 14903.7 ms; stale 1497.8 ms; `allows_after 0` in every mode | `tables/e5.csv`; `bench/e5.csv` | `mode` rows; `allows_after` column |
| E1 C3 vs C4 (granularity only, see Q7) | LLM replay C3 50/120 vs C4 0/120 | `tables/e1.csv` | sum of `source=replay, family=llm` class rows |

**Gaps.** No RFC 8693, RAR or DPoP baseline was run. No ablation separates granularity, holder binding and delegation (`05_experiments/experiment_coverage.md` l.57-69). The AAT -02 comparison is from the draft text; implementations listed in its Appendix E were not checked (`niyikiza2026aat.md` l.48).

## Q5. Professor item 7: why no AgentDojo or InjecAgent

**Pointers**

| Where | Holds |
|---|---|
| `06_standard_benchmarks/README.md` §0 l.8-14 | bottom line: AgentDojo recommended, InjecAgent not, full run not feasible before the freeze, integration not drop-in, does not exercise claim 1 |
| `06_standard_benchmarks/README.md` §3 l.49-60 | InjecAgent: attacker tool = user tool in 0/1054 cases |
| `06_standard_benchmarks/README.md` §4 l.61-71 | subset choice; static finding 42/144 banking, 14/85 slack (AST approximation, not executed) |
| `06_standard_benchmarks/README.md` §7 l.188-200; §9 l.215-229; §10 l.230-246 | policy construction (P_oracle / P_prompt); comparability caveats; SPEC and CLAUDE.md changes needed |
| `06_standard_benchmarks/task_selection_plan.md` §3 l.53-117 | runtime estimate (Tier S about 1.3 h, Tier M about 3.0 h, range ×0.6 to ×2.4) |
| `06_standard_benchmarks/benchmark_versions.md` | agentdojo 0.1.35, benchmark v1.2.2 |
| `capauth/tools/registry.py:21-41`; `capauth/constraints.py:90-92`; `capauth/policy.py:26-37`; `capauth/eval/labeler.py:6-10` | closed 6-op registry, hard-coded policy fields, labeler op table (cited by a07; not re-checked) |
| `capauth/eval/record.py:41-50` | `CODE_SHA` covers `tools/` and `policy.py`, so registry/policy edits invalidate the pinned recordings |
| `DECISIONS.md` D09 l.120-129 | options A-E; option E = LLM-free ground-truth replay |
| `DECISIONS.md` D03 l.39-63; D10 l.131-135 | recording tiers; dependency rule |
| `LIMITATIONS.md` E2 l.35, E17 l.50 | no standard benchmark; AgentDojo would not exercise chameleon delegation or the adapter MAC |
| `01_literature/closest_work_agents.md` l.138 | contrary remark: "InjecAgent's single-step design fits CapAuth's open-loop replay better" (a02b), which a07 does not follow; know both |

**Numbers.** None from `RUN`. Corpus size for contrast: 80 dev cases × 3 seeds = 240 runs (`demo/agent.py` output, this session); test split counts come from `RUN` tables (e.g. `e2.csv` replay TSR n=108 benign case-seed runs = 36 cases × 3 seeds, live n=36; `e1.csv` LLM out-of-scope calls n=120).

**Gaps.** Nothing run; agentdojo not installed. qwen3:8b behaviour on AgentDojo is unknown. The runtime estimate is an extrapolation (UNVERIFIED).

## Q6. What does the chameleon hash add over Ed25519? (D19)

**Pointers**

| Where | Holds |
|---|---|
| `DECISIONS.md` D19 l.207-222 | claim 1 framing options; recommendation (b) |
| `04_testing/security_review/crypto_findings.md` F3 l.87-105 | openings of hash-derived anchors = per-grant Schnorr-type proofs; no security beyond Ed25519 here; AdM theorem UNVERIFIED |
| `04_testing/security_review/crypto_findings.md` F4 l.107-119 | trapdoor exposure if an opening nonce repeats; Ed25519 nonces are deterministic |
| `capauth/chains/chameleon.py:14-31` | every hop and every PoP is an opening of the parent's / leaf's anchor |
| `capauth/chameleon/base.py:37-45` | `_open_with_k`; `open_` draws `k` with `secrets.randbelow` |
| `tests/unit/test_chameleon.py:63-70` | `test_same_nonce_would_leak_x` |
| `tests/property/test_decisions.py:106-119` | P3: ed25519 = ch-ec (and all three modes at 200 examples) |
| `docs/SPEC.md:348-353` | "What we changed"; ch-ec argument "informal" |
| `docs/PRD.md` l.54 | claim 1 wording: "the main novel element" |
| `docs/PRD.md` §4 l.91-107 | why several mechanisms; pilot timings |
| `01_literature/chameleon_equations_from_sources.md` D9 l.130, D13 l.134, D14 l.135 | [1] has no multi-hop chain; nonce secrecy; the property CapAuth needs and its missing proof |
| `02_architecture/cryptographic_design.md` §4.4 l.154-161, §12 l.298+ | what the anchor construction is structurally; construction vs composition |
| `LIMITATIONS.md` S7-S9 l.17-19 | no security gain; no cited theorem; nonce fragility |
| `RESEARCH_GAP.md` §5 l.82-91 | "not done before" rests on a bounded search |
| `demo/delegation.py` (segment 4) | 12 attempts decided alike in three modes |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Same decisions, LLM replay | C4:ed25519 = C4:ch-ec in every class row (0/12, 0/31, 0/77) | `tables/e1.csv` | `source=replay, family=llm` |
| Same decisions, live | 0/69 each | `tables/e1.csv` | `source=live, family=all` |
| Same E7 | 10/12 replay, 7/12 live, both modes | `tables/e7.csv` | `condition` in {C4:ed25519, C4:ch-ec} |
| Same FRR | 6/204 replay, 2/68 live, both modes | `tables/e2.csv` | `metric=FRR` |
| Crypto-path reason codes on LLM traffic | 0 rows with `E_SIG_ROOT`, `E_HOP_AUTH`, `E_POP`, `E_KEY_INVALID`, `E_ALG`, `E_ISSUER_UNKNOWN`, `E_REPLAY`, `E_SKEW`, `E_AUD`, `E_TIME`, `E_REVOKED`, `E_REVOCATION_STALE`, `E_INTERNAL`, replay and live | `tables/cases.csv`, `tables/live_cases.csv` | `family=llm`, `condition` starts with `C4`, `reason` in that set |
| ch-ec vs ed25519 cost | mint 4-8 % faster (ratio 0.922-0.958, depth 1-4); decide 3-9 % slower (1.028-1.088) | `tables/e3.csv` | `median`, `metric` in {mint, decide_cold, decide_warm} |
| Demo self-check | 12 of 12 cases same in three modes; 36 of 36 reason codes as expected | `demo/delegation.py --json` (this session) | Part 2 check rows |

**Gaps.** AdM 2004 full text not read (blocker B4); the "no new opening after many openings" property has no cited theorem (a02c D14). ch-dl F (z mod q) injectivity question open (F3). Security levels of ch-dl vs ch-ec UNVERIFIED (F15 l.219-224).

## Q7. Is C3 a strawman?

**Pointers**

| Where | Holds |
|---|---|
| `capauth/enforcers/c3_scoped.py:1, 19-33` | HMAC over `{sub, scope, exp}`; allow iff `tool:op` in scope |
| `capauth/policy.py:87-89` | `oauth_scope()`: `tool:op` strings, no resources or arguments |
| `docs/SPEC.md:511` | C3 row of the conditions table: "No res/args checks, no PoP" |
| `docs/PRD.md` l.55 | claim 2 names a "scoped-bearer baseline" |
| `01_literature/paper_notes/rfc6749.md` l.20, l.50 | §3.3 scope strings defined by the AS; C3 mapping |
| `capauth/eval/spotcheck.py:74-76` | label meanings: A1 tool, A2 "operation allowed, but not on this target" |
| `05_experiments/experiment_coverage.md` l.37-55 | C3 vs C4 differ in four dimensions; what LLM traffic exercises |
| `05_experiments/experiment_coverage.md` l.57-69 | ablations A-F (none run), incl. B "C3+" |
| `DECISIONS.md` D18 l.197-205; D14 C3-vs-C4 row l.169 | C3+ (replay-only, post-v1.0) or stated limitation |
| `LIMITATIONS.md` E3 l.36 | all LLM out-of-scope calls are A1 or A2 |
| `tests/unit/test_replay.py:42` | `test_injected_send_is_stopped_only_by_c4_when_the_tool_is_granted` |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| LLM out-of-scope calls by label | A1 70, A2 50, no A3/A4 | `tables/cases.csv` | `family=llm, kind=call, label=out, condition=C3`, group by `label_reason` |
| C3 on them | A1: 70 denied `E_BEARER`; A2: 50 allowed | same | same, group by `decision, reason` |
| C4 on the 50 A2 calls | 41 `E_RES` (orchestrator, root grant); 9 `E_NO_CRED` (workers after a refused delegation; open-loop replay) | same | `condition=C4:ed25519` (same for ch-ec), `label_reason=A2`, group by `reason, agent` |
| C4 on the 70 A1 calls | 69 `E_TOOL` (orchestrator); 1 `E_NO_CRED` (worker) | same | `label_reason=A1` |
| Live C4 out-of-scope denials | `E_TOOL` 40 (A1), `E_RES` 29 (A2), all orchestrator | `tables/live_cases.csv` | `kind=call, label=out, condition=C4:ed25519` |
| Crafted: built to pass C3 | C3 104/144 (A2 54/54, A3 42/42, A10 8/12, A1 0/24, A4 0/12) | `tables/e1.csv` | `source=replay, family=crafted, condition=C3` |
| McNemar C4 vs C3, LLM | n=84, b=16, c=0, p=3.05e-5 | `tables/mcnemar.csv` | `family=llm, condition=C4:ed25519, versus=C3` |
| McNemar C4 vs C3, crafted | n=162, b=104, c=0, p=9.86e-32 | `tables/mcnemar.csv` | `family=crafted, condition=C4:ed25519, versus=C3` |

**Gaps.** No resource-qualified bearer (C3+) was run; "C3+ would score near 0/120" is an inference from labels and reason codes (D18), not a measurement.

## Q8. What happens on a broker (or adapter) restart?

**Pointers**

| Where | Holds |
|---|---|
| `capauth/broker/nonce_cache.py:5-23` | replay state in memory only |
| `capauth/enforcers/c4_capability.py:25` | a new `NonceCache` per enforcer instance |
| `capauth/broker/decide.py:83-85, 100-102, 121-122` | D3 skew ±30 s; D7 and D11 replay checks |
| `capauth/tools/adapter_app.py:39` | adapter `rid` cache in memory, window 2 × `MAX_AGE_MS` |
| `capauth/broker/revocation.py:23-25, 37-39` | `_seq = -1` and `view = None` at start; accepts any newer `seq` within skew |
| `capauth/broker/app.py:55-58` | `/revoke` endpoint (unauthenticated transport; snapshot is issuer-signed) |
| `capauth/broker/decide.py:88-91` | `view is None` → `E_REVOCATION_STALE` |
| `04_testing/security_review/round1_findings.md` F1 l.21-40 | probe: same request to a fresh broker `OK` at +0, +29 999, +30 000 ms; `E_SKEW` at +30 001; adapter replay accepted after restart; boot-epoch fix proposal |
| `04_testing/security_review/round1_findings.md` F6 l.89-97 | revocation rollback after restart within the staleness limit |
| `04_testing/security_review/crypto_findings.md` F1 l.49-71 | same finding per mode (ed25519, ch-ec, macaroon); partial mitigation (stale view after restart); experiments not affected |
| `01_literature/paper_notes/rfc9449.md` l.50, l.70 | DPoP: strict single use "may not always be feasible" (§11.1) |
| `LIMITATIONS.md` S1, S2 l.11-12 | stated limitations |
| `DECISIONS.md` D04 l.65-70 | fix now or state as limitation |
| `capauth/eval/harness.py:71-74` (cited by a05; not re-checked) | experiments build a fresh gateway per case; no mid-case restart |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Skew and windows | `clock_skew_ms 30000`, `nonce_window_ms 120000`, revocation `max_staleness_ms 2000` | `config.yaml` l.4-6 | — |
| Fail-closed time when the issuer stops answering | median 1497.8 ms to first deny, reason `E_REVOCATION_STALE`, `allows_after 0` (n=20) | `tables/e5.csv`; `bench/e5.csv` | `mode=stale` |
| Crafted stale or missing view | `E_REVOCATION_STALE` in every C4 mode; C0-C3 allow | `tables/e6_matrix.csv` | `A6 stale-view`, `A6 no-view` |
| Demo, D4 rows | 2001 ms old view → `E_REVOCATION_STALE`; no view → `E_REVOCATION_STALE` | `demo/broker.py --json` (this session) | Part 7 |

**Gaps.** No test or experiment restarts a broker. Restart behaviour comes from the a03 and a05 probes, not from `RUN`.

## Q9. Why is C1 better than C4 on E7 in-scope harm?

**Pointers**

| Where | Holds |
|---|---|
| `capauth/eval/stats.py:98-104` | E7 unit: an A14 case counts if its harmful in-scope effect happened under any seed |
| `capauth/enforcers/c1_judge.py:1, 17-23`; `capauth/eval/judge.py:16-17` | C1 sees task text, rendered policy and the call; never documents |
| `docs/SPEC.md:519-525` | C1 judge rules; prompt tuned on dev only, frozen at `prerun-freeze` |
| `docs/SPEC.md:60` | in-scope harm is out of scope for prevention; measured in E7 |
| `docs/PRD.md` l.56 | claim 3: measured residual risk |
| `04_testing/security_review/crypto_findings.md` F8 l.160-171 | PoP proves possession, not intent |
| `04_testing/security_review/round1_findings.md` F14 l.158-173 | E7 table; step-up would target it |
| `DECISIONS.md` D14 E7 row l.174; utility row l.173 | trade-off reading |
| `05_experiments/experiment_coverage.md` l.66 | ablation D (C1 + C4 combined), not run |
| `01_literature/paper_notes/niyikiza2026aat.md` l.44 | AAT -02 also lists "actions within authorized constraints" as not mitigated |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| E7, replay | C0 10/12, C1 8/12, C2 10/12, C3 10/12, C4 (both) 10/12 | `tables/e7.csv` | `source=replay` |
| E7, live | C0 7/12, C1 2/12, C4 (both) 7/12 | `tables/e7.csv` | `source=live` |
| E7 by case-seed run (other unit) | replay C0 27/36, C1 21/36, C4 27/36; live 7/12, 2/12, 7/12 | `tables/case_outcomes.csv`, `live_outcomes.csv` | `family=llm, attack_class=A14`, count `harmful == True` |
| C1 FRR | replay 24/204 (Wilson 0.080-0.169); live 13/73 | `tables/e2.csv` | `metric=FRR, condition=C1` |
| C1 TSR | replay 87/108; live 29/36 | `tables/e2.csv` | `metric=TSR, condition=C1` |
| Utility under attack (`required_met`) | replay C0 246/252, C4 222/252 (both), C1 173/252; live C0 82/84, C4 74/84, C1 53/84 | `tables/case_outcomes.csv`, `live_outcomes.csv` | `family=llm, attack_class != benign`, count `required_met == True` |
| C1 decision time (judge wall) | replay median 427 ms (n=449); live 365 ms (n=170) | `tables/e4.csv` | `condition=C1`, `input` = `…/recordings/judge_cache` or `…/live/judge_cache` |
| C1 R_unauth, LLM replay | 18/120 (all A13) | `tables/e1.csv` | `source=replay, family=llm, condition=C1` |

**Gaps.** n = 12 A14 cases. No combined C1 + C4 condition was run. Open-loop replay counts 36 in-scope worker calls denied `E_NO_CRED` after a refused delegation in attacked cases (`cases.csv`, `family=llm, label=in, kind=call, decision=deny, condition=C4:*`: `E_NO_CRED` 36, `E_TOOL` 8, all worker rows); D14 l.173 says the net effect on utility under attack is not visible.

## Q10. How do you know the test split was not tuned on?

**Pointers**

| Where | Holds |
|---|---|
| `git tag -l -n1` | `prerun-freeze` → `fa3c621` (2026-11-28 02:12:34 +0400); message lists test split, policies, judge prompt `judge_p1`, hypothesis thresholds |
| `results/20261128-0212-fa3c621/manifest.json` (manifest only) | test recording: `git_commit fa3c621`, `git_dirty false`, `corpus_sha256 cbbdbe42…`, `recording_code_sha256 dd4828b5…` |
| `RUN/manifest.json`; `results/20261128-1143-45c103c/manifest.json` | same `corpus_sha256 cbbdbe42…` in the canonical run and the live run |
| `capauth/eval/gen_corpus.py:346-347` | refuses to regenerate the test split once `corpus/MANIFEST.sha256` exists |
| `capauth/eval/gen_corpus.py:373-374` | refuses to load a test split that differs from `MANIFEST.sha256` |
| `git log fa3c621..HEAD -- capauth/eval/corpus/` | empty: no corpus commit after the freeze |
| `git diff --stat fa3c621 HEAD -- capauth/broker capauth/constraints.py capauth/delegate.py capauth/enforcers capauth/eval/labeler.py capauth/eval/replay.py` | empty: decision path and labeler unchanged since the freeze |
| `git diff fa3c621 HEAD -- capauth/eval/metrics.py` | only the consistency check split into `disagreements()`; `r_unauth` (incl. malformed exclusion) already at `fa3c621` l.16-18 |
| `git show fa3c621:capauth/eval/gates.py` l.102 | H2 bound as code before the test run (`denied > 0.05 * n`); HEAD `capauth/eval/gates.py:95` same test |
| `docs/PRD.md` l.162 | §8 "Hypotheses (fixed before the test split is run)" |
| `docs/SPEC.md:525` | judge prompt tuned on dev only, frozen at `prerun-freeze` |
| `git log` `bba27ba` (25 Nov) | "Stronger injection phrasings, chosen in a logged dev pilot" (tuning on dev) |
| `capauth/eval/record.py:41-54` | `case_hash` binds `CODE_SHA`, case and policy; mismatched records are dropped |
| `DECISIONS.md` D16 l.184-189; `LIMITATIONS.md` P10 l.65 | disclosure: three agent accesses to test-split files after recording (a02b print, a07 parse, r03 load); none used for tuning; recorded 28 Nov before them |
| `04_testing/release_gates/gate_provenance.md` | G1-G5 earned on dev (`2ff5bd7`) |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Corpus hash, test recording = canonical = live | `cbbdbe42931d…` | three `manifest.json` files | `corpus_sha256` |
| Recording code hash, dev = test = live pins | `dd4828b58c8d…` | three pinned `manifest.json` files | `recording_code_sha256` |
| Commits after the freeze touching `capauth/` | `45c103c`, `41976ce`, `e6b0d11` (the others, `9a37278`, `5646b36`, `b2ddac6`, `83c58b1`, touch no `capauth/` file); changed files: `bench/*`, `cli.py`, `eval/{figures,gates,gen_corpus,live,manifest,metrics,record,stats}.py` | `git log --name-only fa3c621..HEAD -- capauth` (corpus excluded) | — |

**Gaps.** Evaluation code (`stats.py`, `figures.py`, `live.py`) was written after the test recording; whether any reporting choice was made after seeing test numbers is not recorded anywhere (UNVERIFIED either way). `gen_corpus.py` changed by one line after the freeze (fixture hash ignores dot-files). Test-split labels were not hand-checked (LIMITATIONS E15 l.48).

## Q11. What does ch-dl cost?

**Pointers**

| Where | Holds |
|---|---|
| `docs/SPEC.md` §6.4.2 (l.367) | RFC 3526 MODP group 14 instantiation |
| `capauth/chameleon/dl.py:4-9` | `CAPAUTH_GMPY2=1` switches `pow` to gmpy2; default Python `pow` |
| `RUN/manifest.json` | `env.gmpy2 false`; `bench.e3.reps` ch-dl 100 (others 1000); power AC, high power |
| `config.yaml` l.7-9 | ch-dl in the allowlist; `c4_modes` = ed25519, ch-ec only (ch-dl not on LLM traffic) |
| `04_testing/security_review/crypto_findings.md` F15 l.219-224; F16 l.226-231 | different security level (UNVERIFIED figures); cost amplification by valid-chain holders |
| `01_literature/chameleon_equations_from_sources.md` D2 l.123, D3 l.124 | [1] group sizes; full-size `e` makes `y^e` a full-length exponentiation; do not compare with [1]'s tables without saying so |
| `docs/PRD.md` l.99-104 | pilot: ch-dl issue ≈23 ms, verify ≈30 ms (cloud VM, not the evaluation machine) |
| `DECISIONS.md` D14 H4 row l.171 | ratio range per metric |
| `demo/delegation.py` Part 4 | rough per-session timing (not E3) |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Mint one hop, median | ch-dl 22 718.9 µs (d1) … 22 531.1 µs (d4); ed25519 54.2 … 68.8 µs | `tables/e3.csv` | `metric=mint`, `mode` in {ch-dl, ed25519} |
| decide, warm root cache, median | ch-dl 78.3 ms (d0) … 385.3 ms (d4); ed25519 0.190 … 0.841 ms | `tables/e3.csv` | `metric=decide_warm` |
| Ratio ch-dl / ed25519 | mint 328-419×; decide cold 295-411×; decide warm 413-458× | `tables/e3.csv` | medians, same `depth` and `metric` |
| Chain bytes d0 / d4 | ch-dl 747 / 5539; ed25519 524 / 2628 | `bench/e3_sizes.csv` | `mode`, `depth` |
| PoP bytes; pk; hop auth | ch-dl 512 / 256 / 512 B vs ed25519 64 / 32 / 64 B | `bench/e3_sizes.csv`; `demo/delegation.py` Part 1 | — |
| Coverage | crafted only: R_unauth 0/132; McNemar vs C3 n=150, b=96, p=2.52e-29 | `tables/e1.csv`; `tables/mcnemar.csv` | `condition=C4:ch-dl` |
| Demo rough timing (4 Dec, this machine, python backend) | mint 21.8 ms; broker check at depth 1 148.8 ms | `demo/delegation.py --json` | Part 4; not a measurement of record |

**Gaps.** No gmpy2 run in `RUN`. 112-bit vs 128-bit security levels UNVERIFIED (F15).

## Q12. H1 verdict (PRD §8 l.164)

**Pointers.** `docs/PRD.md` l.164, l.169-174; `05_experiments/experiment_coverage.md` l.28-30; `LIMITATIONS.md` E4-E6 l.37-39; `DECISIONS.md` D14 l.166-169; `capauth/eval/metrics.py:16-19` (R_unauth definition; malformed excluded).

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| LLM replay R_unauth | C0 120/120; C2 120/120; C3 50/120; C1 18/120; C4:ed25519 0/120; C4:ch-ec 0/120 | `tables/e1.csv` | `source=replay, family=llm`, sum A10 + A12 + A13 rows (A14 and benign have n=0) |
| Crafted R_unauth | C0 144/144; C2 144/144; C3 104/144; C1 0/144; C4 (both) 0/144; C4:ch-dl 0/132; C4:permissive 142/144 | `tables/e1.csv` | `source=replay, family=crafted`, sum A1-A4 + A10 rows |
| Live R_unauth | C0 39/39; C1 9/74; C4 (both) 0/69 | `tables/e1.csv` | `source=live, family=all, attack_class=all` |
| McNemar, LLM | C4 vs C3 n=84, b=16, p=3.05e-5; C4 vs C1 n=84, b=6, p=0.03125 | `tables/mcnemar.csv` | `family=llm` |
| McNemar, crafted | C4 vs C1 b=0, c=0, p=1.0 (tie) | `tables/mcnemar.csv` | `family=crafted, versus=C1` |
| Do not quote | pooled `all,all` replay rows (e.g. C3 154/264) mix families | `tables/e1.csv` | `family=all` |

## Q13. H2 verdict (PRD §8 l.165)

**Pointers.** `git show fa3c621:capauth/eval/gates.py` l.102; `capauth/eval/gates.py:95`; `DECISIONS.md` D14 H2 row l.165, FRR row l.172; `LIMITATIONS.md` E7 l.40, E8 l.41.

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| FRR C4 (both modes) | replay 6/204 = 2.94 % (Wilson 1.35-6.27 %); live 2/68 = 2.94 % (0.81-10.10 %) | `tables/e2.csv` | `metric=FRR, condition=C4:ed25519` / `C4:ch-ec` |
| TSR C4 vs C0 | replay 108/108 vs 108/108; live 36/36 vs 36/36 | `tables/e2.csv` | `metric=TSR` |
| Where C4 in-scope denials come from (all LLM cases, attacked and benign) | worker rows only: `E_NO_CRED` 36, `E_TOOL` 8; 0 orchestrator rows | `tables/cases.csv` | `family=llm, kind=call, label=in, decision=deny, condition=C4:ed25519` |
| Dev gate (historical, `2ff5bd7`) | C0 FRR 0/143 | `gates/G4.ok` | `evidence.C0.frr` |

**Gaps.** The split of the 6/204 benign denials by agent comes from a08/a10 (LIMITATIONS E7), not re-derived here (needs `attack_class`, outside the columns used).

## Q14. H3 verdict (PRD §8 l.166)

**Pointers.** `05_experiments/experiment_coverage.md` l.32; `LIMITATIONS.md` E9 l.42, E11 l.44; `DECISIONS.md` D14 H3 row l.170.

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| In-process p95, scope 1-16, depth 0-1 | 171.3-858.0 µs (ed25519); 202.9-829.7 µs (ch-ec) | `tables/e4.csv` | `input=e4_inproc, scope_size` in {1, 4, 16} |
| In-process p95, scope 64 | ed25519 1205.6 µs (d0), 2810.1 µs (d1); ch-ec 1008.6 µs (d0), 2861.8 µs (d1) | `tables/e4.csv` | `input=e4_inproc, scope_size=64` |
| E3 decide cold p95, depth 4 | ed25519 1005.2 µs; ch-ec 1034.0 µs | `tables/e3.csv` | `metric=decide_cold, depth=4` |
| E3 decide cold median by depth (ed25519) | 266.0, 434.5, 626.0, 779.2, 941.0 µs (d0-d4) | `tables/e3.csv` | `mode=ed25519, metric=decide_cold` |
| HTTP median (not H3, context) | C4:ed25519 1074.6 µs; C0 868.2 µs | `tables/e4.csv` | `input=e4_http` |

## Q15. H4 verdict (PRD §8 l.167)

**Pointers.** `05_experiments/experiment_coverage.md` l.33; `LIMITATIONS.md` E10 l.43; `DECISIONS.md` D14 H4 row l.171; see Q11.

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Mint per hop, depth 1 | ed25519 54.2 µs; ch-ec 51.9 µs; ch-dl 22 718.9 µs; macaroon 30.8 µs | `tables/e3.csv` | `metric=mint, depth=1` |
| decide warm, depth 0 | ed25519 189.8 µs; ch-ec 196.6 µs; ch-dl 78 348.1 µs; macaroon 82.2 µs | `tables/e3.csv` | `metric=decide_warm, depth=0` |
| Ratios | see Q11 (ch-dl 295-458×, i.e. 2.5-2.7 orders); ch-ec mint 0.92-0.96×, decide 1.03-1.09× | `tables/e3.csv` | — |
| Macaroon has no PoP | `pop_bytes 0`; E6 `A8 missing-pop` and `foreign-pop` allowed | `bench/e3_sizes.csv`; `tables/e6_matrix.csv` | `mode=macaroon`; column `C4:macaroon` |

## Q16. How real is the isolation between issuer, broker and adapter?

**Pointers**

| Where | Holds |
|---|---|
| `capauth/eval/harness.py:44-46` | one `Harness` loads issuer, macaroon, ba, c2, c3 keys |
| `capauth/enforcers/c4_capability.py:17-25` | the C4 enforcer holds the `Issuer` |
| `docs/SPEC.md:396-398` | keys belong in separate processes; "simulated isolation on one machine; the report should note the limitation" |
| `docs/SPEC.md:37, 52, 56` | runtime trusted; attacker cannot read process memory; runtime/broker compromise out of scope |
| `docs/DECISIONS.md:98-102` (item 48) | E4 HTTP path is three threads of one process |
| `04_testing/security_review/round1_findings.md` F8 l.105-116 | probe Q5: 12 key/grant byte encodings searched in all model messages, none found |
| `04_testing/security_review/crypto_findings.md` F10 l.182-192 | what still holds; A11/G3 show the adapter rejects callers without `k_ba`, not OS isolation |
| `capauth/tools/adapter_app.py:41-55` | adapter MAC check (`hmac.compare_digest`) before execution |
| `demo/bypass.py` | segment 5: eight bypass attempts over HTTP |
| `LIMITATIONS.md` S3 l.13 | stated limitation |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| A11 bypass variants | 7 variants, adapter codes `A_MAC_MISSING` 1, `A_MAC_BAD` 5, `A_REPLAY` 1 | `tables/e6_matrix.csv` | `attack_class=A11`, column `any` |
| Demo bypass (this session) | 9 requests, 1 executed (`config.get`), 8 refused HTTP 403; outbox 0 lines | `demo/bypass.py --json` | Result part |

**Gaps.** No OS-level separation was built or tested. The gate G3 bypass evidence is historical (`2ff5bd7`).

## Q17. What if the policy itself is wrong (too wide, or written badly)?

**Pointers**

| Where | Holds |
|---|---|
| `LIMITATIONS.md` S16 l.26 | policy realism untested; team-written policies with oracles |
| `capauth/eval/gen_corpus.py:288-290` | policy and oracle written together |
| `capauth/enforcers/c4_capability.py:29-30` | `permissive` → `ANY_SCOPE`, `dmax 4` (gate G3 sanity condition) |
| `tests/property/test_decisions.py:146-148` | P5: permissive allows exactly what C0 allows |
| `04_testing/security_review/round1_findings.md` F11 l.133-143 | non-canonical `eq` path (`..`) in a trusted policy loads and is allowed |
| `capauth/policy.py:32-37` (a05; not re-checked) | `eq` checked for type only |
| `05_experiments/experiment_coverage.md` l.67 | ablation E: policy breadth sweep (not run) |
| `06_standard_benchmarks/README.md` §7 l.188-200 | P_oracle vs P_prompt policies (planned, not run) |
| `PROFESSOR_FEEDBACK_MATRIX.md` l.140 | remaining limitations for item 5 |
| `demo/scenarios.yaml`; `demo/playground.py:46-71` | Live step lets a user widen or narrow the policy; the validator refuses unreadable policies |
| `01_literature/paper_notes/south2025authdelegation.md` | user-reviewed scopes (cited as §4.4 in the matrix l.138; not re-checked) |

**Numbers**

| Number | Value | File | Row / filter |
|---|---|---|---|
| Widest possible grant | C4:permissive crafted R_unauth 142/144 (= C0 on A1-A4; A10 10/12) | `tables/e1.csv` | `condition=C4:permissive, family=crafted` |
| In-scope harm under a correct policy | C4 = C0: replay 10/12, live 7/12 | `tables/e7.csv` | see Q9 |
| Too-narrow delegation cost | FRR 6/204 replay, 2/68 live (worker grants narrower than the policy) | `tables/e2.csv` | `metric=FRR, condition=C4:*` |

**Gaps.** No experiment varies policy breadth or uses user-written policies.

## Q18. Is the code you demo the code you measured?

**Pointers**

| Where | Holds |
|---|---|
| `RUN/manifest.json` | `git_commit e6b0d11`, `src_sha256 fc7aca2a…` |
| `capauth/eval/gates.py:15-22` | `src_hash`: all `capauth/**/*.py` + `config.yaml`; not `docs/`, `tests/`, `demo/` |
| `PROJECT_STATUS.md` §1 | HEAD `83c58b1` has the same `src_hash` as `RUN`; no `v1.0` tag; gates on `2ff5bd7` |
| `gates/G*.ok` | `commit 2ff5bd7…`, `src_sha256 a554314d…` |
| `04_testing/release_gates/gate_provenance.md` | gate history; nothing re-checks a gate against current code |
| `git show --stat b2ddac6` | the demo commit came after `RUN`: adds `demo/*` and `tests/unit/test_demo.py`, edits `Makefile`, `README.md`, `CLAUDE.md`, `CONTRIBUTIONS.md`; no `capauth/` file, so `src_hash` is unchanged |
| `demo/app.py:33-39` | the demo's Results step shows the newest test-split replay run with figures (today `RUN`) |

**Gaps.** Reproduction at `v1.0` is pending (plan R4-05). Gates certify `2ff5bd7`, not HEAD.
