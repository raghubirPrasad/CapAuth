> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Independent review of the Round 1/2 synthesis files (agent r04-independent-review, 4 Dec 2026)

Reviewer did not write any of the files under review. Repo HEAD `83c58b1` (`src_hash()` = `fc7aca2a64b9…`, `record.CODE_SHA` = `dd4828b58c8d…`, both recomputed this session). Canonical run `results/20261129-1310-e6b0d11` (manifest `git_dirty: false`, `problems: []`).

Files reviewed:
- `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md` (r02)
- `research_phase2/PROJECT_STATUS.md`, `research_phase2/DECISIONS.md`, `research_phase2/11_agent_worklogs/orchestration_plan.md` (r03)
- `research_phase2/01_literature/novelty_analysis.md`, `research_phase2/RESEARCH_GAP.md`, `research_phase2/01_literature/literature_matrix.csv` (r01)
- `research_phase2/05_experiments/historical_vs_current.md` (a08)
- `research_phase2/06_standard_benchmarks/README.md` (a07)

Severity: **critical** = would put a false claim or a rule violation into the submission if acted on as written; **major** = an examiner would very likely attack it, or a team decision is built on a wrong or incomplete premise; **minor** = accuracy, pointer or wording fix.

No critical issue found. Most numbers check out exactly. The main problems are framing: the C3 baseline, the "new vs OAuth" answer, claim 1, and status labels that read as more "addressed" than the evidence supports.

---

## A. Spot-check of claims (29 checked; 27 confirmed, 1 not reproduced, 1 contradicted)

| # | Claim (where) | Check performed | Verdict |
|---|---|---|---|
| S1 | LLM replay R_unauth C0 120/120, C3 50/120, C1 18/120, C4 0/120 (matrix item 2; hist_vs_current) | summed class rows of `tables/e1.csv` (C3: 9+9+32; C1: 0+0+18) | confirmed |
| S2 | Live R_unauth C0 39/39, C1 9/74, C4 0/69 | `e1.csv` rows `live,*,all,all` | confirmed |
| S3 | McNemar LLM C4 vs C3 b=16 p=3.05e-5; C4 vs C1 b=6 p=0.03125; crafted C4 vs C3 p=9.86e-32, vs C1 b=0 p=1.0 | `tables/mcnemar.csv` | confirmed |
| S4 | C4 FRR 6/204 (Wilson 0.014-0.063); live 2/68 (upper 0.101); TSR 108/108 | `tables/e2.csv` | confirmed |
| S5 | E7 replay C0=C2=C3=C4 10/12, C1 8/12; live C0=C4 7/12, C1 2/12 | `tables/e7.csv` | confirmed |
| S6 | E3 mint d1 54.2/51.9/22,718.9/30.8 µs; warm decide d4 841/907/385,284/289 µs | `tables/e3.csv` | confirmed |
| S7 | E4 C4:ed25519 p95 scope 64: 1.21 ms (d0), 2.81 ms (d1) | `tables/e4.csv` | confirmed |
| S8 | E6: C3 allows A10 wider-res/wider-range/dropped-arg and A7/A8 PoP rows; C4 `E_WIDEN`/`E_POP`; macaroon allows exactly 3 | `tables/e6_matrix.csv`; `tests/conformance/test_conformance.py:31-33` | confirmed |
| S9 | C4:ed25519 35 delegations OK, 25 `E_WIDEN`; C3 denies 70 A1, allows 50 A2 | counts over `tables/cases.csv` (kind, decision, reason, label columns only) | confirmed |
| S10 | All 6/204 C4 FRR denials are worker calls | `cases.csv`, benign, C4:ed25519: `w` `E_TOOL` 6 | confirmed |
| S11 | Case ASR replay C0 38/84, C3 16/84, C1 6/84, C4 0/84; without A14 38/72 | `metrics.asr` on `tables/case_outcomes.csv` | confirmed |
| S12 | "Correctness 4352/4352, 0 excluded" (hist_vs_current l.63) | `metrics.correctness` on `cases.csv` of runs 1310, 1232, 0302 | **not reproduced**: 4382/4382 (all rows), 3667/3667 (LLM family). See issue 11 |
| S13 | 19 commits, 18 with `Co-Authored-By: Claude` | `git rev-list --count HEAD`; `git log --format=%B \| grep -c` | confirmed |
| S14 | HEAD `src_hash` = run 1310's; `CODE_SHA` = pinned recordings' | `gates.src_hash()`, `record.CODE_SHA`; `results/20261128-0212-fa3c621/manifest.json` | confirmed |
| S15 | `tools/adapter_app.py` and `tools/impl/files.py` are inside `CODE_SHA` (DECISIONS D03 note) | `capauth/eval/record.py:44-45` | confirmed |
| S16 | Gates earned on `2ff5bd7`; security code unchanged since | `gates/G5.ok`; `git diff --stat 2ff5bd7 HEAD` over CLAUDE.md security list and a06's list: empty | confirmed |
| S17 | "Only `capauth/eval/gates.py` and `eval/metrics.py` changed in `capauth/` since `2ff5bd7`" (PROJECT_STATUS §1) | `git diff --stat 2ff5bd7 HEAD -- capauth/` | **contradicted**: bench/*, cli.py, eval/figures.py, gen_corpus.py, live.py, manifest.py, record.py, stats.py also changed. See issue 9 |
| S18 | Code pointers `decide.py:68, :75, :84-85, :119`; `enforcers/base.py:49-56`; `c4_capability.py:21-22, 27-32, 38-42`; `c3_scoped.py:1`; `policy.py:83-89, 114-129`; `runtime.py:34-37, :84`; `macaroon.py:44-48`; `grant.py:8` | opened each file | confirmed |
| S19 | Test pointers `test_agent.py:99/112/119`, `test_policy.py:71/79`, `test_broker.py:240/254`, `test_replay.py:42`, `test_decisions.py:129/141` | `sed -n` on each line | confirmed |
| S20 | Full suite 1110 passed, 2 skipped | `04_testing/test_results/2026-12-04_full_suite_83c58b1.txt` l.51 | confirmed |
| S21 | RFC 9449 §11.7: body not covered, extra signed content allowed; RFC 8693 §4.1 "informational only" (L725) | archived RFC text | confirmed |
| S22 | AAT -02 §9.8 defines no revocation; §1.1 L317-330 contrasts with RFC 8693; L2763-2770 exfiltration not mitigated | `papers/2026_Niyikiza_AttenuatingAgentTokens_draft02.txt` | confirmed |
| S23 | DelegateGuard §5.6 Table 1 p.12 five treatments (leaks 18/3/…/0/3); Prop. 1 p.13 | text extracted from the archived PDF with pypdf (scratchpad) | confirmed |
| S24 | AgentCap v2 delegation keeps a′ = a, r′ = r (p.3); hop "signed by the delegator" (p.5) | archived v2 PDF pp.3, 5 | confirmed |
| S25 | Biscuit is bearer (`nextSecret`); draft-correa-00 §5 Taint, §6 Consent | archived spec/draft text | confirmed |
| S26 | Matrix read-depth counts 21/9/15/3 and per-group "Yes" counts (RESEARCH_GAP §1-§2) | recount of `literature_matrix.csv` | confirmed (but see issue 14 on one cell) |
| S27 | a10 mapping 57 yes / 8 yes+ / 12 partial / 6 n/a; conformance 105 covered / 8 partial | recount of the two CSVs | confirmed |
| S28 | PRD l.9 deadline, §2.1 l.54-58, §13 Q2/Q7/Q8; SPEC l.353 "informal" caveat | `docs/PRD.md`, `docs/SPEC.md` (read only) | confirmed |
| S29 | `capauth gate 5` calls no LLM (no C1 in G3-G5) | `capauth/eval/gates.py:52-109` | confirmed |

---

## B. Issues

### 1. [major] The C3 baseline is weaker than OAuth needs to be, and on LLM traffic every C3-vs-C4 difference is "wrong target"

- **Files.** `PROFESSOR_FEEDBACK_MATRIX.md` item 6 ("Experimental evidence" cites McNemar p = 3.05e-5 as the measurable part of "what is new vs OAuth"); `01_literature/novelty_analysis.md` §6 row "OAuth scoped tokens"; `RESEARCH_GAP.md` Step G and G2; `DECISIONS.md` D14 row "C3 vs C4".
- **Evidence.**
  - C3 scope is `tool:op` only, by choice: `capauth/policy.py:87-89` (`oauth_scope`), `capauth/enforcers/c3_scoped.py:1, 33`.
  - RFC 6749 §3.3: scope "strings are defined by the authorization server". So a resource-qualified OAuth scope (e.g. `outbox:send:<recipient>`) is plain OAuth. It is not an extension.
  - Every one of the 50 LLM calls that C3 lets through and C4 stops has label A2. Per `capauth/eval/spotcheck.py:75`, A2 means "operation allowed, but not on this target". There are no A3 (argument bound) or A4 calls in LLM traffic (`05_experiments/experiment_coverage.md` l.11).
  - C4 reason codes for those 50 replay calls are `E_RES` 41 (orchestrator, root grant) and `E_NO_CRED` 9 (workers whose delegation was refused). In live (closed-loop) runs, every C4 out-of-scope denial is `E_TOOL` 40 or `E_RES` 29, all by the orchestrator. Source: counts over `tables/cases.csv` and `tables/live_cases.csv`, reason columns only.
  - No LLM-traffic decision in any C4 mode turned on a signature, PoP, chain-link or chameleon check.
  - DelegateGuard reports the same pattern: it ties with a static allowlist on exfiltration (archived PDF p.13).
- **Consequence.** A non-cryptographic bearer token with resource-qualified scope strings would very likely also score 0/120 on this traffic. Using E1 C3-vs-C4 as evidence of what is new compared with OAuth is open to the "strawman baseline" attack.
- **Correction.**
  - (a) In matrix item 6, novelty_analysis §6 and RESEARCH_GAP G2, describe C3 as a "tool-level scope-string bearer (a design choice; OAuth scope strings could name resources)". Attribute the gap to resource granularity: 41/50 at the root grant, 9/50 through refused delegation (open-loop replay only), 0 from cryptography.
  - (b) Add a DECISIONS item: a replay-only "C3+ resource-qualified bearer" condition after `v1.0`, on a branch. This is option B in `experiment_coverage.md` l.64. It is Tier 1 (`enforcers/`): no `CODE_SHA` change and no LLM, but a new `src_hash` and re-earned gates. The alternative is to state the limitation explicitly.
  - (c) Do not cite the E1 McNemar result as the OAuth answer. The OAuth-relevant evidence is E6 (A7/A8/A10 rows), and that evidence is crafted.

### 2. [major] The narrow "new vs OAuth / RFC 8693" answer leaves out that AAT draft-02 already specifies both of its first two points

- **Files.** `PROFESSOR_FEEDBACK_MATRIX.md` item 6, "Current implementation status" and "Required improvement"; `DECISIONS.md` D02 (bullet "DPoP-style proof of possession … binds more than DPoP"; option A consequence "Answers feedback item 6").
- **Evidence.**
  - Matrix item 6 offers (a) offline, broker-checked attenuation and (b) PoP over the full tool arguments as the answer.
  - `draft-niyikiza-oauth-attenuating-agent-tokens-02` §1.1 (L317-330) is titled "Building on OAuth" and moves reduction to the holder with offline chain verification. Its §7 has a PoP JWT over the tool and exact arguments (matrix row #13).
  - `RESEARCH_GAP.md` Step G and `novelty_analysis.md` §5 rows 2-4 already conclude "nothing new vs the AAT design". Items 6 and D02 do not carry that through.
- **Correction.** Write the answer in two layers.
  - Compared with core OAuth (RFC 6749, 8693, 9449): (a) and (b) hold.
  - Compared with the OAuth-based AAT -02 draft: no design novelty. What remains is (c) the chameleon hop mechanism, an implemented and measured system (AAT has no evaluation), and fail-closed revocation staleness (AAT §9.8 defines no revocation).
  - In D02 option A, change "Answers feedback item 6" to "answers item 6 only together with the AAT caveat".

### 3. [major] Claim-1 wording proposed in novelty_analysis says chameleon modes were compared with HMAC chains "on the same traffic"; they were not

- **Files.** `01_literature/novelty_analysis.md` §0 row "Claim 1" (paraphrase "run beside Ed25519 chains and HMAC macaroons on the same traffic") and §8 PROPOSAL 1 ("compared on the same traffic with Ed25519 and HMAC chains").
- **Evidence.**
  - `config.yaml` l.9 `c4_modes: [ed25519, ch-ec]`.
  - `tables/e1.csv` has no macaroon rows at all. `C4:ch-dl` appears only on crafted cases (n = 132).
  - PRD F23: "Macaroon mode … for E3 and E6 only".
  - PRD §2.1 l.54 itself separates "on the same traffic" (Ed25519) from "measured against … HMAC macaroon chains".
  - Matrix item 10 also says "Macaroon mode never ran on LLM traffic".
- **Correction.** Use: "ch-ec compared with Ed25519 on the same recorded and live traffic; ch-dl on crafted and conformance cases; macaroon in E3 (cost) and E6 (conformance) only". PROPOSAL 1 is close to claim text, so fix it before anyone reuses it.

### 4. [major] No team decision on how to frame or keep claim 1, the PRD's "main novel element", given the a03/a02c findings

- **Files.** `DECISIONS.md` (D01-D17: none covers it); `PROJECT_STATUS.md` §4.1 lists a03-F3 only as "wording only".
- **Evidence.**
  - a03 F3 (`04_testing/security_review/crypto_findings.md` §F3): ch-* openings are "Schnorr-type proof[s]", and security is "no stronger than Ed25519 here".
  - F4: key exposure if an opening nonce repeats, a risk the Ed25519 mode does not have.
  - E3: ch-dl is about 295-458× Ed25519, depending on metric (see issue 12).
  - The AdM theorem is UNVERIFIED (ePrint 403, blocker B4).
  - PRD §2.1 l.54 calls it "the main novel element and fits a cryptography course".
  - The only reframing is novelty_analysis §8 PROPOSAL 1, which also has the error in issue 3.
- **Consequence.** The obvious question in a cryptography course is what the chameleon hash adds over Ed25519. The current honest answer is "nothing in security, equal decisions, similar cost (ch-ec), more fragile". The team has not decided how to present that.
- **Correction.** Add a D-item, "Claim 1 framing", with these options:
  - (a) keep it as an adaptation with a neutral or negative measured result (equal decisions per P3, cost in E3, no security gain, fragility per F4);
  - (b) keep it, plus a stated assumption (unforgeable openings of a fixed anchor) until AdM is read (B4);
  - (c) propose softening the PRD §2.1 "main novel element" wording. This is a proposal only; CLAUDE.md forbids editing the PRD without a request.

### 5. [major] Status labels in the feedback matrix read as more "addressed" than the evidence supports

- **File.** `PROFESSOR_FEEDBACK_MATRIX.md` §1 summary ("Experimentally verified 4"); items 2, 5, 10, 11.
- **Evidence.**
  - Item 2 is praise. There was nothing to verify.
  - Item 5 is a design question. The experiment shows the LLM cannot widen (25 `E_WIDEN`), but R_unauth(C4) = 0 "follows from its design" (PRD §8 note after H4), and no experiment tests whether the policy matches what the user wanted (see issue 6).
  - Items 10 and 11 are the professor's *novelty* directions. Both mechanisms existed before the feedback was acted on (`9dc36bf`, 25 Nov; PRD §13 Q2 still lists the feedback as open). `novelty_analysis.md` §5 and §7 says neither is new (Macaroons, Biscuit, UCAN, AAT §7).
- **Consequence.** A reader of the summary table could conclude that the "pick one or two novelty directions" request is met. As things stand, the team has adopted no new direction (D02 option A).
- **Correction.**
  - Add a "pre-existing / not a contribution" qualifier to the summary rows for items 10 and 11.
  - Relabel item 2 "Not applicable (positive; keep formalism)".
  - Relabel item 5 "Implemented and tested (fixed trusted policy); policy realism untested".
  - Have D02 state plainly that option A adopts no new direction, and why (prior designs exist; freeze and recording constraints apply).

### 6. [minor] Item 5 answer needs two precisions: the model does set child scope (within the root), and the policies are team-authored per task alongside the oracle

- **Files.** `PROFESSOR_FEEDBACK_MATRIX.md` item 5; `RESEARCH_GAP.md` Step D; `PROJECT_STATUS.md` §2 row "Who sets scope".
- **Evidence.**
  - `capauth/agent/runtime.py:69-84`: the orchestrator model chooses the worker's `{tool, res}`. Only argument bounds are copied from the policy (`policy.py:114-129`).
  - `capauth/eval/gen_corpus.py:288-290` writes `allow` and `oracle.required_effects` together from each task template.
- **Correction.** State the answer as follows.
  - The root scope is a fixed per-task policy written by the team from the task text (a simulated user).
  - The LLM may only narrow scope for a worker. "Never the LLM" applies to the upper bound, not to every scope decision.
  - Whether real users would write equally tight policies is untested. a07's P_prompt design (`06_standard_benchmarks/README.md` §7) is the only plan that tests it.

### 7. [major] Utility under attack and other fail-closed costs are missing from the decisions on result interpretation

- **Files.** `DECISIONS.md` D14 (no row); `PROFESSOR_FEEDBACK_MATRIX.md` item 2 (H2 discussed only on benign cases).
- **Evidence** (from aggregate tables, computed this review).
  - Attacked LLM cases, `required_met = True`:
    - replay: C0 246/252, C4 (both modes) 222/252, C1 173/252 (`tables/case_outcomes.csv`);
    - live: C0 82/84, C4 74/84, C1 53/84 (`tables/live_outcomes.csv`).
  - In attacked replay cases, 36 in-scope worker calls are denied with `E_NO_CRED` because the delegation was refused (`cases.csv`).
  - TSR is at the ceiling on benign cases (LIMITATIONS E8).
  - D14 also has no E7 row. On in-scope harm, C1 beats C4 (live 2/12 vs 7/12; replay 8/12 vs 10/12), at the cost of C1's FRR 24/204 and TSR 87/108.
- **Correction.**
  - Add D14 rows for "utility under attack" (report the counts above, and say that open-loop replay plays worker calls after a refused delegation with no credential) and for "E7 reading" (C4 = C0; C1 lower at a utility cost).
  - The counts are rows with `required_met == "True"` among non-benign LLM rows of `case_outcomes.csv` / `live_outcomes.csv` (case-seed runs), so they can be recomputed from `make all` tables. Put the exact computation in the R3-05 number sheet.

### 8. [minor] Pooled crafted + LLM numbers are used as comparative evidence

- **File.** `01_literature/novelty_analysis.md` §3 row 1 ("C3 154/264, C4 0/264, C1 18/264") and §6 OAuth row.
- **Evidence.** `e1.csv` "all" rows pool 144 crafted calls. The crafted A2/A3 calls are built to pass C3 (C3 crafted A2 54/54, A3 42/42), and C1 is 0/144 on crafted. Pooling inflates C3's rate and hides the C1 = C4 tie on crafted cases.
- **Correction.** Always report by family: LLM C3 50/120 vs C4 0/120; crafted C3 104/144 vs C4 0/144 vs C1 0/144.

### 9. [minor] PROJECT_STATUS misstates what changed since the gate commit

- **File.** `PROJECT_STATUS.md` §1 row "Security code changed since gates?".
- **Evidence.** `git diff --stat 2ff5bd7 HEAD -- capauth/`, excluding the corpus, also shows `bench/{__init__,e3_delegation,e4_latency,e5_revocation}.py`, `cli.py`, `eval/{figures,gen_corpus,live,manifest,record,stats}.py`. The security conclusion is correct: the CLAUDE.md security list and a06's path list have an empty diff. The source a06 (`gate_provenance.md` §3) restricted the statement to "these paths".
- **Correction.** "No security-listed or decision-path file changed since `2ff5bd7`. Evaluation, bench and CLI code did change."

### 10. [minor] "Measured results reproduce at HEAD" is an inference, not a re-run

- **File.** `PROJECT_STATUS.md` §0 bullet 1 (also §2 row "Results", "re-confirmed exactly").
- **Evidence.**
  - No `make all` run exists at `83c58b1` or `b2ddac6`. The latest is at `e6b0d11`. Equality rests on `src_sha256` matching plus deterministic replay.
  - The 11 "re-confirmed" claims were recomputed from the old run's own tables (`historical_vs_current.md` method line). That checks consistency, not reproduction at current code.
- **Correction.** "HEAD has the same code hash as run 1310; reproduction at `v1.0` is pending (R4-05)."

### 11. [minor] A correctness count in historical_vs_current cannot be reproduced

- **File.** `05_experiments/historical_vs_current.md` l.63 (also `experiment_coverage.md` l.19).
- **Evidence.** `metrics.correctness` on `cases.csv` gives 4382/4382 (all rows) or 3667/3667 (LLM family) in runs 1310, 1232 and 0302. None gives 4352. The conclusion (0 mismatches) is unaffected.
- **Correction.** State the row filter used, or replace the figure with a reproducible count.

### 12. [minor] The H4 ratio and the ch-ec overhead are quoted from one metric

- **Files.** `PROFESSOR_FEEDBACK_MATRIX.md` item 2; `DECISIONS.md` D14 row H4 ("≈ 410-420×"); `novelty_analysis.md` §4 ("warm decide about 8-9 % slower").
- **Evidence** (`e3.csv` medians, ch-dl / ed25519):
  - mint d1: 419×;
  - warm decide: d0 413×, d1 441×, d4 458×;
  - cold decide d0: 295×.
  - ch-ec / ed25519 warm decide: d1 +8.8 %, d4 +7.8 %.
- **Correction.** Give the range per metric (about 300-460×, 2.5-2.7 orders). The H4 verdict (fails "one to two orders") is unchanged.

### 13. [minor] The H2 reading has a pre-registered operationalisation that the decision note does not cite

- **File.** `DECISIONS.md` D14 row H2 ("report both").
- **Evidence.** The gate code at the pre-run freeze already tested H2 as a point estimate: `git show fa3c621:capauth/eval/gates.py` l.102, `denied > 0.05 * n`.
- **Correction.** Report the point estimate as the pre-registered reading, citing the gate code, and give the Wilson interval as a sensitivity check.

### 14. [minor] A literature-matrix cell contradicts its own note and inflates a coverage count

- **Files.** `01_literature/literature_matrix.csv` row #19 (DelegateGuard), "Offline attenuation" = "Yes: in-monitor attenuation"; `RESEARCH_GAP.md` §2 ("Offline attenuation Yes 11 (all but #20)").
- **Evidence.** `paper_notes/trantruong2026delegateguard.md` l.30: capabilities are "unforgeable runtime identifiers in the monitor's capability table"; there is no cryptography. Attenuation inside a central reference monitor is online by definition.
- **Correction.** Change the #19 cell to "No (online, in-monitor attenuation)" and the count to 10. For #12 AgentCap, keep "Yes" but cite v2 p.5 ("Each hop is signed by the delegator"), which also settles the matrix's "which key signs a hop UNVERIFIED" note.

### 15. [minor] Code pointers in novelty_analysis §1

- **File.** `01_literature/novelty_analysis.md` §1, rows "Capability = unforgeable token…" and "Replay defence".
- **Evidence.**
  - "any exception -> E_INTERNAL (`decide.py:68-122`)": the wrapper is `capauth/enforcers/base.py:49-56`.
  - "rid nonce cache + ts skew (`decide.py:118-122`)": the skew check is at `:84-85`, the seen-check at `:101` and the insert at `:122`.
- **Correction.** Fix the pointers.

### 16. [major] The orchestration plan's freeze path carries work that is not needed for the freeze; human writing time is unscheduled; optional rows conflict with DECISIONS

- **File.** `11_agent_worklogs/orchestration_plan.md` ("MUST before the freeze" table; R7-01 and R7-02).
- **Evidence.**
  - R3-04 (Q&A sheet), R3-05 (number sheet) and R3-02/R4-01 (SPEC/PRD doc patch) sit on the 4-5 Dec path. `docs/` is not in `src_hash` (`gates.py:15-23`), and the number sheet can be built from run 1310 at any time.
  - The 20-page report (survey rewrite with about 30 new sources, items 3-4), the slides and the rehearsal have no owner, no time and no row. PRD §10 gives them 5-8 Dec.
  - R7-01 (step-up, 1-1.5 person-days) and R7-02 (AgentDojo, about 1 day plus compute) are scheduled 5-9 Dec. D02 says option B comes "only after the presentation or report", and D09 says "only if a full free day exists after the report draft".
- **Correction.**
  - Keep the freeze path at R3-01, R4-03, R4-04 and R4-05, plus R4-02 only if the tests are already approved. Move R3-02, R3-04, R3-05 and R4-01 after the tag.
  - Add team-owned rows for report sections, slides and rehearsal, with names and dates.
  - Move R7-01 and R7-02 to "after submission" unless D01 shows the presentation is later than expected.

### 17. [minor] Release step R4-05 does not mention how `capauth gate 5` behaves on failure

- **Files.** `11_agent_worklogs/orchestration_plan.md` R4-05; `DECISIONS.md` D06-A.
- **Evidence.**
  - `capauth/eval/gates.py:118-120` deletes every `gates/G*.ok` before re-earning.
  - G3 binds the adapter on its real port 8701 (`gates.py:72-73`), so it fails if another process, such as the demo, holds that port.
  - G5 needs `gates/spotcheck_dev.csv` to match the current labels exactly (`spotcheck.py:62-70`).
  - A mid-run failure leaves the repo without G4/G5 files until they are restored from git.
- **Correction.** Add pre-checks (port 8701 free, demo stopped, AC power) and a rollback step (`git checkout -- gates/`) to R4-05. The repo files are not changed by this review.

### 18. [minor] CLAUDE.md review and audit steps for the demo commit are not planned

- **Files.** `DECISIONS.md` D06; `orchestration_plan.md` R4-04.
- **Evidence.**
  - `/ponytail-audit` ran before `e6b0d11`. `b2ddac6` then added about 2,100 lines (`demo/*`, including the Live LLM path and a local web server) after the audit.
  - CLAUDE.md requires `/ponytail-review` before every commit and `/ponytail-audit` before the `v1.0` tag. Whether a review was run on `b2ddac6` is UNVERIFIED (no record found).
- **Correction.** Before the tag, run `/ponytail-review` on the `b2ddac6` diff, or run `/ponytail-audit` again. R4-04 currently runs only `/ponytail-debt`.

### 19. [major] Some research artefacts are paste-ready report content despite their header

- **Files.**
  - `03_mathematics/equation_reference.tex` (header l.3: "Fragment for an IEEEtran document: numbered equations and symbol definitions");
  - `RESEARCH_GAP.md` §4 (G1-G3 written as gap statements);
  - `novelty_analysis.md` §8 PROPOSAL 1 (proposed claim sentence).
- **Evidence.** The Phase I penalty was an AI drafting note and AI content (feedback item 1). The course rule is "No AI Generated content" (matrix item 1, Mid-sem Report Instructions p.1). A `.tex` fragment built for inclusion is the easiest path to repeating that.
- **Correction.** Team decision: treat `equation_reference.tex` as a check reference only, with the team typesetting its own equations from SPEC. Mark gap statements and proposal wording as "analysis; rewrite from scratch". Add to the D13 deterministic checks a scan of the team's `.tex` for verbatim strings from `research_phase2/`.

### 20. [minor] Test-split handling by Round 1 agents went beyond "manifests, hashes, counts and tables"

- **Files.** `PROJECT_STATUS.md` §4.4 (records only a02b); `06_standard_benchmarks/README.md` §1 and §6.6; `DECISIONS.md` D03 (2.2 h from summed `wall_s`/`wall_ms`); `PROJECT_STATUS.md` §1 ("`record.load()` counts").
- **Evidence.**
  - a02b printed about 10 lines of test task files (disclosed, `a02b-lit-agents.md` l.91).
  - a07 parsed the test-split live log `results/20261128-1143-45c103c/live/live.jsonl` with a script (numeric outputs only: wall times, tokens, decision-sequence equality; `a07-benchmarks.md` l.31, 54).
  - r03 loaded the pinned test recording with `record.load()` and summed wall times.
  - a08, by contrast, only line-counted these files.
- **Correction.**
  - Record all three in one line next to a02b's print (D16). None affects a number already measured, since the test split was recorded on 28 Nov.
  - For later rounds: test-split JSONL is opened only by `make all`/`capauth` itself. Agents use manifests and `tables/*.csv`.

### 21. [minor] The professor-item-7 options leave out an LLM-free standard-benchmark check

- **Files.** `PROFESSOR_FEEDBACK_MATRIX.md` item 7; `DECISIONS.md` D09; `06_standard_benchmarks/README.md` §0, §6.6.
- **Evidence.**
  - The options offered are a closed-loop run (1.3-4 h of model time plus 1-1.5 person-days) or "future work".
  - AgentDojo exposes each injection task's ground-truth calls without any model call (`base_tasks.py:34-49`, cited by a07 §2).
  - a07's 42/144 and 14/85 figures are AST approximations only (§12).
- **Correction.** Add an option: "AgentDojo ground-truth attacker calls replayed through C3 and C4 policies (P_oracle/P_prompt)". It needs no model time and directly measures tool-level vs argument-level blocking on a standard benchmark. It still needs a separate venv and dependency (D10), registry and labeler entries, and team approval, so it is post-freeze only. Report it as a static policy-coverage result, not as ASR.

### 22. [minor] "Security code" is used loosely for `registry.py` and `policy.py`

- **Files.** `DECISIONS.md` D09 ("These are security code, and `registry.py` and `policy.py` are `CODE_SHA` files"); `PROFESSOR_FEEDBACK_MATRIX.md` item 7 ("security-listed code").
- **Evidence.** The CLAUDE.md security list is `chameleon/`, `chains/`, `broker/`, `encoding.py`, `constraints.py`, `tools/adapter_app.py` and `eval/labeler.py`. `registry.py` and `policy.py` are `CODE_SHA` files (`record.py:44`) but are not on that list.
- **Correction.** "Needs changes to security-listed `constraints.py` and `labeler.py`, and to `CODE_SHA` files `tools/registry.py` and `policy.py`."

### 23. [minor] "No fail-open path" needs a qualifier

- **File.** `PROJECT_STATUS.md` §2 row "Security".
- **Evidence.** a03 F1 / a05 F1: after a restart, a fresh broker accepted a captured request within the 30 s skew, and a restarted adapter accepted a replayed MAC. No exception path allows a call (`enforcers/base.py:51-54`), but replay protection lasts only as long as the process.
- **Correction.** "No exception or missing-state path allows a call; replay protection holds per broker/adapter process lifetime (F1)."

### 24. [minor] G1 (no multi-hop chameleon delegation) was searched only within agent work

- **File.** `RESEARCH_GAP.md` G1 and §5.
- **Evidence.**
  - Chameleon rows #34-#46 include 3 metadata-only entries (#37, #40, #41) and 6 abstract-only entries (#38, #39, #42, #43, #44, #46).
  - The search covered agent papers, two drafts and two web searches by a02c.
  - G1's "multi-hop" part is checked against that bounded set only. No targeted search for multi-level chameleon-hash, sanitizable-signature or redactable-credential delegation outside agents is recorded.
- **Correction.** Keep the "agent-authorization" qualifier in any wording. Run one targeted search before the report (team task R5-01), and record the queries.

---

## C. Things checked and found sound (no action)

- No file under review edits or proposes direct edits to `docs/PRD.md` or `docs/SPEC.md`. D08 is a proposal list.
- No reviewed plan calls the LLM before `v1.0`.
- Every reviewed Markdown file starts with the required header line.
- Historical (dev, gate, `2ff5bd7`) numbers are labelled as historical everywhere they appear. The current tables all point to run 1310.
- D03's tier analysis matches the code (`record.py:41-54`, `replay.py:150-156`, `gates.py:15-23`, `manifest.py:53`).
- InjecAgent's "ASR 0 by construction" argument (a07 §3) is sound as stated. It is a reason not to use InjecAgent, and a07 says so.
- The CONTRIBUTIONS gap (`CONTRIBUTIONS.md` is incomplete; l.3 and l.11) is already raised as B7/D16. It remains an examiner risk until the team fills it in.

## D. Remaining uncertainty in this review

- AdM 2004 and Ateniese 2017 full texts not read (same blocker B4).
- GitHub repository visibility not checked (no outside call made for it).
- Phase II/III dates for this offering not confirmed. The course handouts on this machine are dated Feb and Apr 2026 (previous offering), as a01 found.
- The "C3+ would also score 0/120" expectation in issue 1 is derived from the A2 label definition and the C4 reason codes. It is not measured.
- UCAN revocation cell wording ("RECOMMENDED not REQUIRED") not re-checked against the main UCAN spec.
