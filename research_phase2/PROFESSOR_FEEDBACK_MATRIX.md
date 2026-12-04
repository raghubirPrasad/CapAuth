> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Professor feedback matrix (Phase I feedback -> Phase II evidence)

Agent r02-feedback-matrix, 4 Dec 2026; revised by r05-revise after the Round 2 review (issues 1, 2, 5, 6, 9, 12, 15, 21, 22; outcomes in `11_agent_worklogs/review_rounds/round2_resolution.md`). Repo HEAD `83c58b1` (= `b2ddac6` + `.claude/launch.json`). Inputs: all Round 1 outputs under `research_phase2/` plus direct checks of code, git history and aggregate result tables (listed in the worklog `11_agent_worklogs/agent_outputs/r02-feedback-matrix.md`).

## 0. How to read this

- **Source of the feedback.** Only the orchestrator's summary of the professor's Phase I feedback exists. No written feedback file is on this machine (a01, `00_context/course_requirements.md` §0, §11). The "exact feedback" lines below are that summary, not the professor's words.
- **Status vocabulary (one per item):** Not addressed, In progress, Implemented, Implemented and tested, Partially verified, Experimentally verified, Requires human approval, Fully addressed, Blocked, Not applicable, Not applicable (positive), Pre-existing (not a contribution).
  - "Not applicable (positive)" = praise; nothing was asked, so nothing can be verified.
  - "Pre-existing (not a contribution)" = a suggested direction whose mechanism was already built (25 Nov, as part of the original PRD plan) before the feedback was acted on, and which prior work already has. It does not count as adopting a new direction.
  - Rule applied: nothing is "Fully addressed" on the strength of plans, notes or docs. No item is "Fully addressed" today, because no Phase II report text exists yet (`research_phase2/09_paper/` holds only `style_reference.md`) and the report must be written by the team.
  - "Experimentally verified" = code + passing tests + numbers in an archived run. It describes the mechanism, not the report.
- **Canonical run for numbers:** `results/20261129-1310-e6b0d11/` (test-split replay of recordings `20261128-0212-fa3c621`, plus live run `20261128-1143-45c103c`). Its manifest has `git_dirty: false`, `problems: []`, `src_sha256 fc7aca2a…`, which equals HEAD's code hash (a06 `04_testing/release_gates/gate_provenance.md` §3). `results/` is gitignored, so teammates' clones do not have it.
- **No commit responds to the feedback.** `git log --all` messages contain no "feedback", "professor", "DPoP", "OAuth" or "AgentDojo" (checked by r02). `docs/PRD.md` §13 Q2 still lists "Any instructor feedback on Phase I that changes the scope" as open. Biscuit, UCAN, RFC 8693, DPoP, SPIFFE and IsolateGPT get 0 hits in `docs/` and `README.md` (a01; re-checked by r02); AgentDojo and InjecAgent appear only as other papers' benchmarks and as an optional P2 extra (PRD l.36, l.42, l.261). All 19 commits (25 Nov-4 Dec 2026) predate this research round and were made from one account; 18 of 19 carry a `Co-Authored-By: Claude` trailer (r02: `git log --format=%B | grep -c`). The "Commits" field below therefore lists commits that **incidentally** built a relevant mechanism, not responses to feedback.
- `research_phase2/` is untracked (`git status`: `?? research_phase2/`). None of the Round 1 notes is committed.
- **Manuscript sections** refer to the *candidate* skeleton in `09_paper/style_reference.md` §10 (headings I-X). The team has not chosen a skeleton.
- Citekeys are from `01_literature/refs_standards.bib`, `refs_agents.bib`, `refs_crypto.bib`.

## 1. Summary

| # | Feedback (short) | Final status | Who must act | Blocking decision |
|---|---|---|---|---|
| 1 | AI drafting note; no AI-generated report content | **Not addressed** (team-owned) | Team only | Team writes all report text; disclosure of AI help in code (no course rule found) |
| 2 | Problem, threat model, Eq. 3, Eq. 4, hypotheses are clear (positive) | **Not applicable (positive)**; keep the formalism | Team (report) | How to print Eq. 3′ (SPEC form vs as-implemented form); H2 reading (D14); report failed parts of H1/H3/H4, utility under attack and the E7 trade-off (D14) |
| 3 | Survey weak; [3], [6], [7], [8] off topic | **In progress** | Team (writing) | Drop/demote r3, r6, r7, r8; venue/journal-list rule |
| 4 | Add capability tokens, Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT | **In progress** | Team (writing) | Whether GitHub specs and arXiv/IETF drafts are acceptable references |
| 5 | Who sets the grant scope (user or fixed trusted policy, never the LLM) | **Implemented and tested** (fixed trusted policy); policy realism untested | Team (report) | State that root policies were team-authored per task (simulated user), that the LLM only narrows for workers, and that there is no user-review step |
| 6 | What is new vs OAuth and RFC 8693 | **Partially verified** | Team | Accept the two-layer answer (new vs core OAuth/RFC 8693/RFC 9449; no design novelty vs AAT -02); rename C3 "tool-level scope-string bearer"; C3+ run or stated limitation (D18) |
| 7 | Use AgentDojo or InjecAgent | **Requires human approval** | Team | Run an AgentDojo subset, an LLM-free ground-truth replay (D09-E), or state as limitation; each needs an install plus changes to security-listed and `CODE_SHA` files |
| 8 | Garbled sentences, mixed voice, Table II row 1 vs §III-A | **Not addressed** (team-owned) | Team only | none; rewrite in own words |
| 9 | Novelty direction: taint-aware arguments | **Not addressed** | Team | Adopt (after freeze) or list as future work |
| 10 | Novelty direction: Macaroon-style offline delegation | **Pre-existing (not a contribution)**; mechanism measured in E3/E6 | Team (report) | No new direction adopted (D02-A); fix "two" -> "three" macaroon exceptions in PRD/SPEC wording |
| 11 | Novelty direction: proof of possession using DPoP | **Pre-existing (not a contribution)**; mechanism measured in crafted E6 | Team (report) | No new direction adopted (D02-A); restart-replay limitation (F1): fix or state |
| 12 | Novelty direction: step-up user confirmation | **Not addressed** | Team | Adopt (after freeze) or list as future work |

Counts: Not addressed 4 (two of them team-owned writing items), In progress 2, Partially verified 1, Implemented and tested 1, Not applicable (positive) 1, Pre-existing (not a contribution) 2, Requires human approval 1, Experimentally verified 0, Fully addressed 0. Of the professor's four suggested novelty directions (items 9-12), **none has been adopted as a new direction**: two were already built before the feedback and exist in prior work, two are not implemented (D02).

---

## Item 1. AI-generated content

| Field | Content |
|---|---|
| Exact feedback (summary) | An AI drafting note under the Abstract said the material was AI-generated; AI-generated report content is not allowed. |
| Original Phase I issue | `phase 1 report.pdf` p.1, under Index Terms: the "Draft status" note. Source line: `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` l.75 (r02 read it: "Draft status: This is a source-grounded working draft. Verify each claim and rewrite…"). Origin: `phase 1 data/oldchat.md` l.2130 (local only; details kept privately; a01 `00_context/phase1_reconstruction.md` §1). Course rule: "No AI Generated content", `../Cryptography/Project Materials/Mid-sem Report Instructions.pdf` p.1 (previous offering). |
| Current implementation status | Not a code issue. No Phase II report text exists. House rules already forbid AI report text: `CLAUDE.md` "What not to do"; `docs/PRD.md` l.12. Every `research_phase2/` Markdown file carries the "not report text" header. A defect checklist exists (`09_paper/style_reference.md` §7 row 1). |
| Required improvement | (a) Team writes every sentence of the Phase II report, including the "improved Phase I" part, in its own words. (b) The draft-status line must not reappear. (c) Neither the Phase I tex nor the PDF may be reused as text (a01 contradictions C13). (d) Decide whether and how to disclose AI assistance in code and experiments: no course rule on this was found (a01 `course_requirements.md` §7). |
| Actual changes so far (commits) | None. |
| Related code paths | None. |
| Associated tests | None. a12 proposed a deterministic forbidden-content check (e.g. "Draft status", TABs in math) for the team's LaTeX (`08_paper_orchestra/README.md`); not built. |
| Experimental evidence | Not applicable. |
| Relevant literature | None. |
| Manuscript section | Whole report; front matter (Abstract/Index Terms area); an AI-use disclosure statement if the team decides to add one. |
| Remaining limitation / risk | `research_phase2/` is AI-assisted throughout; pasting from it would repeat the Phase I problem. The code is AI-assisted (18 of 19 commits carry a Claude co-author trailer). The local `phase 1 report.pdf` was compiled 22 Nov 2026, after submission, so it may differ from the submitted file (a01 C14). A Turnitin AI report requirement for Phase II rests on the PRD only (PRD l.279; UNVERIFIED). |
| Final status | **Not addressed.** Team-owned: agents must not write report text, so no agent can move this item. |

## Item 2. Problem, threat model, Eq. 3, Eq. 4 and hypotheses (positive feedback)

| Field | Content |
|---|---|
| Exact feedback (summary) | Problem and threat model clear; broker rule Eq. 3 and delegation constraint Eq. 4 well defined; hypotheses testable. |
| Original Phase I issue | No defect. Threat model p.5 §V ¶1; Eq. 3 and Eq. 4 p.5 §V (tex l.230-248); hypotheses p.5 last paragraph (unnumbered); Eq. 5 p.8 renders wrongly ("outext-ofext-scope", TAB bytes at tex l.281-282) (a01 `phase1_reconstruction.md` §3, §5). |
| Current implementation status | Eq. 3 -> Eq. 3′ as checks D1-D11 (SPEC §7) in `capauth/broker/decide.py:68` `decide()`, `:75` `_reason()`; fail-closed wrapper `capauth/enforcers/base.py:49-56` (any exception -> `E_INTERNAL`). Eq. 4 -> Eq. 4′ in `capauth/delegate.py:13-16` `attenuates()`, `:19-28` `chain_error()`, with the conservative relation ⊑ in `capauth/constraints.py`. Threat model: SPEC §2. Hypotheses H1-H4 (PRD §8) fixed before the test split, tag `prerun-freeze` = `fa3c621`. a10 maps 83 equations to code (`03_mathematics/equation_code_mapping.csv`): 57 match, 8 match with a stricter code check, 12 differ in a definitional detail, 6 have no code; none changes an allow/deny decision. |
| Required improvement | Keep the formalism; print Eq. 3′/4′ with a definition of `Fresh` (SPEC leaves it undefined) and say which checks Eq. 3′ omits (D1 parse, aud = broker id, alg pinning, kid lookup, key validity, `E_NO_CRED`) (a10 proposals BRK-2, BRK-4 in `03_mathematics/mathematical_formulation.md`). Fix Eq. 5 rendering. Report each hypothesis verdict, including the parts that fail. |
| Actual changes so far (commits) | `9dc36bf` (delegate.py, constraints, chain modes), `26bdd73` (decide.py, conformance and property tests), `fa3c621` (pre-run freeze), `45c103c` (experiments, stats), `e6b0d11` (audit fixes; canonical run). None cites the feedback. |
| Related code paths | `capauth/broker/decide.py`; `capauth/delegate.py`; `capauth/constraints.py`; `capauth/eval/metrics.py:16-18` (`r_unauth`, excludes malformed calls). |
| Associated tests | Full suite at HEAD: 1110 passed, 2 skipped (`04_testing/test_results/2026-12-04_full_suite_83c58b1.txt` l.51, l.64). `tests/unit/test_broker.py::test_every_reason_code_is_reachable`; `tests/conformance/test_conformance.py::test_c4` (62 cases × 4 modes); `tests/property/test_subset.py:13,23` (P1, 10,000 examples measured by a06), `:30,37` (P2); `tests/property/test_decisions.py:108-148` (P3-P5). |
| Experimental evidence | `tables/e1.csv` (sums of class rows, r02): LLM replay R_unauth C0 120/120, C2 120/120, C3 50/120, C1 18/120, C4:ed25519 and C4:ch-ec 0/120; crafted C3 104/144, C1 0/144, C4 0/144; live C0 39/39, C1 9/74, C4 0/69. `tables/mcnemar.csv`: LLM C4 vs C3 b=16, p=3.05e-5; C4 vs C1 b=6, p=0.03125; crafted C4 vs C1 b=0, p=1.0. `tables/e2.csv`: C4 FRR 6/204 (Wilson 0.014-0.063), TSR 108/108 = C0. H3/H4 data in a08 `05_experiments/experiment_coverage.md` ("Hypotheses"). |
| Relevant literature | `diazsanchez2026zerotrust` ([1]); `saltzer1975protection` (fail-safe defaults); `hardy1988confused`, `miller2003capability` (confused-deputy framing of E7). |
| Manuscript section | III Problem and Threat Model; IV System Design (Eq. 3′, Eq. 4′); VIII Evaluation (H1-H4); X Conclusion. |
| Remaining limitation | H1's "C4 < C1" holds on LLM traffic but not on the crafted family (tie 0/144 each). H2: the operationalisation fixed in code before the test split is a point estimate (G4 gate, `git show fa3c621:capauth/eval/gates.py` l.102, `denied > 0.05 * n`), which is met (2.9 %); the Wilson upper bound (6.3 % replay, 10.1 % live) is a sensitivity check that does not meet 5 % (a08; D14). H3 fails at E4 scope 64, depth 1 (p95 ≈ 2.8 ms) and is session-dependent at E3 depth 4; H4's ch-dl overhead is about 300-460× Ed25519 depending on metric (cold decide d0 295×, mint 328-419×, warm decide 413-458×; 2.5-2.7 orders; `e3.csv` medians, r05), above "one to two orders". Not yet in any hypothesis but needed in the report (D14): utility under attack (attacked LLM case-seed runs with `required_met`: replay C0 246/252, C4 222/252, C1 173/252; live 82/84, 74/84, 53/84; `case_outcomes.csv`, `live_outcomes.csv`; 36 in-scope worker calls denied `E_NO_CRED` after a refused delegation in open-loop replay, `cases.csv`) and the E7 trade-off (C1 has less in-scope harm than C4, live 2/12 vs 7/12, replay 8/12 vs 10/12, at FRR 24/204 and TSR 87/108; `e7.csv`, `e2.csv`). One subset-table cell differs from SPEC §5.3 (`range[u,u] ⊑ in T`, `constraints.py:72-73`, DECISIONS 9). As built, isolation between issuer, broker and adapter is simulated in one process (a05 F8). |
| Final status | **Not applicable (positive).** Praise; no change was requested, so there is nothing to verify. Keep the formalism (implemented, tested and measured as listed above). The report text and the SPEC-vs-code wording decisions are open. |

## Item 3. Survey weak; off-topic papers

| Field | Content |
|---|---|
| Exact feedback (summary) | Survey weak: only [1] directly relevant; V2X, LIVA, FLUTE and vehicular-migration papers off topic. |
| Original Phase I issue | `phase 1 report.pdf` §II p.2 (classes: [1] direct; [3]-[5], [8] supporting; [2], [6], [7] contextual); §III-A to §III-G pp.2-4; Tables I-II pp.6-7; tex l.91. Journal-only filter and Oct 2024-Oct 2026 window (§II p.2; `oldchat.md` l.48). |
| Current implementation status | Literature research done, not written up. a02c reclassified r1-r8 (`01_literature/phase1_reference_classification.md` §1): r1 Directly relevant; r5 Supporting; r2, r4 Contextual; r3 (FLUTE), r6 (vehicular migration), r7 (LIVA), r8 (ConfidSPEC-V2X) Out of scope, matching the professor. `phase 1 data/papers/02` (DNSSEC delegation, `diazsanchez2025dnssec`) is Directly relevant and was not cited in Phase I. Verified notes: 17 standards/foundations (a02a), 16 agent-defence works plus an abstract-only file (a02b), 8 crypto-primitive works (a02c), under `01_literature/paper_notes/`; matrices `matrix_standards.csv`, `matrix_agents.csv`, `matrix_crypto.csv`; closest-work tables `01_literature/closest_work_agents.md`. PRD §14 (l.270, l.272) still plans to keep "the eight Phase I papers" (a01 C08). |
| Required improvement | Team rewrites the survey around four strands: capability foundations and tokens; OAuth family; LLM-agent defences; chameleon-hash primitives. Drop or demote r3, r6, r7, r8 (and papers/01, a preprint of r6; papers/03, out of scope). Restate the gap against PRD §1.1 works; keep the novelty claim to PRD §2.1. |
| Actual changes so far (commits) | None (`research_phase2/` untracked). |
| Related code paths | None. |
| Associated tests | Not applicable. |
| Experimental evidence | Not applicable. |
| Relevant literature | `diazsanchez2026zerotrust`, `diazsanchez2025dnssec`, `krawczyk2000chameleon`, `ateniese2004keyexposure`, `camenisch2017chet`, `derler2019pch`, `ateniese2017redactable`, `birgisson2014macaroons`, `biscuit2025spec`, `ucan2026spec`, `rfc6749`, `rfc8693`, `rfc9449`, `rfc9396`, `spiffe2026`, `dennis1966programming`, `saltzer1975protection`, `hardy1988confused`, `miller2003capability`, `suresh2026agentcap`, `debenedetti2025camel`, `shi2025progent`, `wu2025isolategpt`, `niyikiza2026aat`, `veski2026capmas`, `trantruong2026delegateguard`, `south2025authdelegation_icml`, `debenedetti2024agentdojo`, `zhan2024injecagent`. |
| Manuscript section | II Related Work; I Introduction (gap statement); References. |
| Remaining limitation | Full texts of Dennis & Van Horn 1966 and Hardy 1988 were not read (ACM 403), so their content is UNVERIFIED (a02a). The Ateniese-de Medeiros 2004 full text is inaccessible (ePrint 403), so its theorem and model are UNVERIFIED (a02c, a03, a10). AgentCap v2 (3 Dec 2026) changed reported numbers: cite v2 (a02b). The instructor's journal list is not on this machine; whether the Phase I window still applies is unknown (a01 C11). Searches were bounded. |
| Final status | **In progress.** Sources are gathered and checked; the survey is not written and the drop/venue decisions are open. |

## Item 4. Add capability tokens, OAuth-family standards and agent defences

| Field | Content |
|---|---|
| Exact feedback (summary) | Add capability tokens, Macaroons, Biscuit, UCAN, OAuth Token Exchange RFC 8693, DPoP, SPIFFE, and the LLM-agent defences CaMeL, Progent, IsolateGPT. |
| Original Phase I issue | Phase I cited only r1-r8. Tex l.155 (PDF §III-F p.4) says capability-based access control, OAuth delegation and workload identity "must be searched before novelty is asserted"; none was. |
| Current implementation status | Every named source has a verified note and bib entry (table below). Only Macaroons has code (`capauth/chains/macaroon.py`), and only a tool-level scope-string bearer (`tool:op`, by design) exists as a baseline (`capauth/enforcers/c3_scoped.py`). PRD/SPEC/DECISIONS: 0 hits for Biscuit, UCAN, 8693, DPoP, SPIFFE, IsolateGPT (a01). |
| Required improvement | Team cites and positions each source in its own words. Use `closest_work_agents.md` (AgentCap, CaMeL, Progent, AAT draft) and `paper_notes/rfc8693.md` "Relationship to CapAuth" as input only. |
| Actual changes so far (commits) | `9dc36bf` added macaroon mode (before the feedback was acted on). No literature commit. |
| Related code paths | `capauth/chains/macaroon.py:20-48`; `capauth/enforcers/c3_scoped.py:1-33`; PoP: `capauth/enforcers/c4_capability.py:38-42`, `capauth/broker/decide.py` D10. |
| Associated tests | `tests/conformance/test_conformance.py:31-33` (macaroon allows exactly {missing-pop, foreign-pop, captured-fresh-rid}); `tests/unit/test_chains.py` (4 modes incl. macaroon); `tests/vectors/macaroon.json`. |
| Experimental evidence | Macaroon only: E3 mint per hop at depth 1 30.8 µs vs Ed25519 54.2 µs (`tables/e3.csv`, r02 read); chain bytes at depth 4 2176 vs 2628 (`bench/e3_sizes.csv`); E6 macaroon column (`tables/e6_matrix.csv`). |
| Relevant literature | See table. |
| Manuscript section | II Related Work; V What is new vs OAuth/RFC 8693; References. |
| Remaining limitation | Biscuit, UCAN, RFC 8693, DPoP, SPIFFE and IsolateGPT are literature-only: no implementation or experiment compares against them. Whether GitHub-hosted specs (Biscuit, UCAN, SPIFFE) and arXiv/IETF drafts are acceptable references is open (PRD §13 Q7; a01 C11). |
| Final status | **In progress.** |

Per-source detail (all notes in `01_literature/paper_notes/`; archived copies in `01_literature/papers/` with sha256 in the a02a/a02b worklogs):

| Named in feedback | Citekey(s) | Note file | Verified facts that matter (pointer) | Relation to CapAuth code |
|---|---|---|---|---|
| Capability tokens (foundations) | `dennis1966programming`, `saltzer1975protection`, `hardy1988confused`, `miller2003capability` | same names | Bibliography verified via Crossref; Dennis and Hardy full texts UNVERIFIED (a02a) | Framing only; E7 = confused deputy within scope (a02a) |
| Macaroons | `birgisson2014macaroons` | `birgisson2014macaroons.md` | Chained HMAC, bearer by default, only the target verifies (§III p.4, Fig. 7 p.6, §IV-D p.9); DOI 10.14722/ndss.2014.23212 (Crossref; the PDF prints a placeholder) | `chains/macaroon.py` (leaf tag only); E3/E6 |
| Biscuit | `biscuit2025spec` | `biscuit2025spec.md` | Bearer: the token carries `nextSecret` (spec "Cryptography"; pinned commit 3bf6eb5) | none |
| UCAN | `ucan2026spec`, `ucan2026delegation`, `ucan2026invocation`, `ucan2025revocation` | `ucan2026spec.md` | Structurally closest standard to Ed25519 mode; signed invocations cover args; no depth field (a02a) | none |
| RFC 8693 | `rfc8693` (+ `rfc6749`, `rfc9396`, `rfc7009`, `rfc7800`) | `rfc8693.md` | Online STS round trip; scope semantics service-specific (§2.1); prior actors "informational only" (§4.1) | C3 baseline is an RFC 6749 §3.3-style bearer with tool-level scope strings, not token exchange |
| DPoP | `rfc9449` | `rfc9449.md` | Binds htm/htu/iat/jti/ath/nonce; body not covered (§4.2, §11.7) | CapAuth PoP covers args (see item 11) |
| SPIFFE | `spiffe2026`, `spiffe2026id`, `spiffe2026x509svid`, `spiffe2026jwtsvid`, `spiffe2026workloadapi` | `spiffe2026.md` | Workload identity documents (pinned commits 468d474/665a28f/c3e8c4e) | none; agent keys are generated in-process (`capauth/eval/harness.py:44-46`, a05 F8) |
| CaMeL | `debenedetti2025camel` | `debenedetti2025camel.md` | "Capabilities" = provenance/reader tags, not crypto tokens (§5.3 p.9) | none |
| Progent | `shi2025progent` | `shi2025progent.md` | v3: LLM writes policy; SMT-checked expansions need approval (§4.3 p.6, §6 p.7) | none |
| IsolateGPT | `wu2025isolategpt` | `wu2025isolategpt.md` | NDSS 2025, DOI 10.14722/ndss.2025.241131 | none |
| (closest, not named) | `suresh2026agentcap` (v2), `niyikiza2026aat`, `correa2026capbinding`, `veski2026capmas`, `trantruong2026delegateguard`, `south2025authdelegation_icml` | as named | AgentCap delegation keeps a′ = a, r′ = r (§3.1 p.3); AAT draft-02 has holder-signed hops and per-invocation PoP over args (§7) | Closest to C4:ed25519 (a02b) |

## Item 5. Who sets the grant scope

| Field | Content |
|---|---|
| Exact feedback (summary) | Key open question: who sets the grant scope; scope must come from the user or a fixed trusted policy, never the LLM. |
| Original Phase I issue | Phase I §VI-A p.8 says only that "a trusted issuer will make a signed grant for each task"; it does not say who authors the scope (a01 `phase1_reconstruction.md` §6). |
| Current implementation status | **Fixed trusted policy path, as built.** (1) One YAML task policy per task, "single source of truth" (SPEC §4.1). Policies are produced by the team's corpus generator, validated by pydantic, and hash-frozen for the test split (`capauth/eval/gen_corpus.py:371-376`, `capauth/policy.py`; tag `prerun-freeze`). (2) The root grant is minted from `policy.scope()` (`capauth/policy.py:83-85`) by `CapabilityBroker.provision` -> `Issuer.issue` (`capauth/enforcers/c4_capability.py:27-32`; `capauth/issuer.py:20-24`). (3) Provisioning happens in `Run.start` before the first model turn (`capauth/agent/runtime.py:34-37`). (4) The model can only request a child `{tool, resource}` via the `delegate` meta-tool; argument bounds are copied from the policy (`capauth/policy.py:114-129` `inherit_args`; `capauth/agent/runtime.py:69-84`); the child must satisfy Eq. 4′ (`capauth/delegate.py:13-16, 31-45`) and the broker re-checks it at D5. (5) Workers get no `delegate` tool (`runtime.py:84` passes `False`). **Two precisions (r05, review issue 6):** (i) the model does choose scope below the root: the orchestrator picks the worker's `{tool, res}` (`runtime.py:69-84`), so "never the LLM" holds for the upper bound only; the LLM can narrow scope for a worker, never widen it. (ii) The root policies are written by the team per task from the task text, in the same generator call that writes the oracle (`allow` and `oracle.required_effects` together, `capauth/eval/gen_corpus.py:288-290`); the team acts as a simulated user. **User-sets-scope path:** only in the demo, where the user types the policy YAML (`demo/playground.py:46-75` `policy_from`); no results come from it. |
| Required improvement | State the answer explicitly: the root scope is a fixed policy written by the team from the task text (a simulated user); the LLM can only narrow scope for a worker, never widen it; how tight a real user's policy would be is untested (a07's P_prompt plan, `06_standard_benchmarks/README.md` §7, is the only planned test). Optionally: canonicalise file paths in policies (a05 F11), and add the two missing tests (provision before first chat turn; root `grant.scope == policy.scope()`) (a05 `02_architecture/security_invariants.md` A1, A2). |
| Actual changes so far (commits) | `9dc36bf` (issuer.py, delegate.py), `26bdd73` (policy.py, c4_capability.py), `a6e5374` (runtime, `agent/delegation.py`, corpus generator), `b2ddac6` (demo with user-typed policy). None cites the feedback. |
| Related code paths | Listed above, plus `capauth/agent/delegation.py:7-28` (`requested_scope` keeps only tool/resource). |
| Associated tests | `tests/unit/test_policy.py:71` (child inherits argument bounds), `:79` (malformed request refused); `tests/unit/test_agent.py:99` (worker gets narrower credential, no delegate tool), `:112` (scope beyond policy never shown as allowed), `:119` (widening refused, seen only under C4); `tests/unit/test_broker.py:240` (worker confined to child scope), `:254` (grant lifetime from policy); `tests/property/test_decisions.py:129` (P4), `:141` (labeler and broker agree on delegated scopes); conformance A10 widening rows. All passed in the HEAD run. |
| Experimental evidence | LLM replay, `tables/cases.csv`, condition C4:ed25519: 35 delegate requests accepted, 25 refused with `E_WIDEN` (r02 count over aggregate columns `kind`, `reason`; r05 re-counted). C4 R_unauth 0/120 (replay, LLM) and 0/69 (live) (`tables/e1.csv`); this zero "follows from its design" for the encoded classes (PRD §8 note on H1, l.169), so it shows enforcement, not that the policy matches what a user wanted. E6 A10 extra-tool, extra-op, wider-res, wider-range, dropped-arg -> `E_WIDEN` in every C4 mode (`tables/e6_matrix.csv`). |
| Relevant literature | `rfc6749` (§1.1, §3.3: resource owner + AS decide), `rfc9396` (§3.1 consent), `south2025authdelegation_icml` (§4.4 user-reviewed scopes), `mcguinness2026mission`, `suresh2026agentcap` (deployment-authored policy, §2 p.3), `shi2025progent` (LLM-generated policy, a counter-example), `tsai2025conseca`, `debenedetti2025camel`. |
| Manuscript section | III Problem and Threat Model (who sets scope; trust boundaries); IV System Design (policy -> issuer -> grant flow); IX Limitations. |
| Remaining limitation | Policy realism is untested: the team wrote each policy together with its oracle, so the experiments cannot show whether real users would write equally tight policies. No user-review or consent step: the policy author (the team) is trusted. A trusted policy can hold a non-canonical `eq` path (`/docs/project-a/../hr/reviews.md`) that loads and that C4 then allows (a05 F11, probe; `policy.py:32-37` checks type only). Invariants A1 (root scope equals policy) and A2 (provision before chat) have no direct regression test (a05). Inside the scope, the model still chooses the call: E7 residual risk (item 12). |
| Final status | **Implemented and tested** (fixed-trusted-policy path); policy realism untested. |

## Item 6. What is new compared with OAuth and RFC 8693

| Field | Content |
|---|---|
| Exact feedback (summary) | Design is close to OAuth scoped tokens; explain what is new vs OAuth and RFC 8693. |
| Original Phase I issue | Phase I cites no OAuth document; tex l.155 / PDF §III-F p.4 defers "OAuth delegation" to a later search. |
| Current implementation status | **Baseline:** C3 is a tool-level scope-string bearer token (a design choice): HMAC over `{sub, scope, exp}`, scope = `tool:op` strings only, no resource, argument, holder or delegation check (`capauth/enforcers/c3_scoped.py:1-33`; renderer `policy.oauth_scope()`, `capauth/policy.py:87-89`). RFC 6749 §3.3 says scope strings "are defined by the authorization server", so plain OAuth could also put the resource in the scope string; C3 does not. **Analysis (notes, not code):** `01_literature/paper_notes/rfc8693.md` "Relationship to CapAuth" table; `02_architecture/cryptographic_design.md` §6 (PoP vs DPoP); `01_literature/closest_work_agents.md`. Answer in two layers (r05, review issue 2). **Layer 1, against core OAuth (RFC 6749, RFC 8693, RFC 9449):** (a) offline, broker-checked attenuation of typed tool-argument scopes at every hop (Eq. 4′, D5), where RFC 8693 re-issues online with service-specific scope (§2.1) and treats prior actors as "informational only" (§4.1), and RFC 9396 has no comparison semantics (§6.1); (b) PoP over the full tool arguments (RFC 9449 §11.7 permits such extensions). **Layer 2, against the OAuth-based AAT -02 draft (`niyikiza2026aat`):** no design novelty. AAT §1.1 (L317-330, "Building on OAuth") already moves reduction to the holder with offline chain verification, and AAT §7.2 already has a PoP JWT over the tool (`aat_tool`) and its arguments (`hta`). What remains is (c) the chameleon-hash hop mechanism (PRD §2.1 item 1), an implemented and measured system (AAT has no evaluation), and the fail-closed rule for a missing or stale revocation view (`E_REVOCATION_STALE`; AAT §9.8 L2973-2993 "defines no revocation mechanism" and points to a status list for root tokens). Everything else is standard OAuth-family practice. |
| Required improvement | Team writes the comparison, with both layers and the AAT caveat. Rename C3 "tool-level scope-string bearer (a design choice)". Say that a resource-qualified OAuth scope, RAR or DPoP would close the granularity and holder-binding rows, and that the AAT draft already specifies holder attenuation and PoP over arguments on top of OAuth. Use E6, not E1, as the OAuth-relevant evidence. Decide D18: a replay-only resource-qualified bearer (C3+) after `v1.0`, or a stated limitation. |
| Actual changes so far (commits) | `26bdd73` (C3 and C4 enforcers). None cites the feedback. |
| Related code paths | `capauth/enforcers/c3_scoped.py`; `capauth/enforcers/c4_capability.py`; `capauth/delegate.py`; `capauth/broker/decide.py`. |
| Associated tests | `tests/conformance/test_conformance.py` `C3_DENIES` set (l.36-37) and `test_weaker_conditions`; `tests/unit/test_replay.py:42` (`test_injected_send_is_stopped_only_by_c4_when_the_tool_is_granted`). |
| Experimental evidence | **OAuth-relevant evidence is E6 (crafted)**, below. E1 is evidence of resource granularity only, not of what is new vs OAuth: LLM replay C3 R_unauth 50/120 vs C4 0/120 (`tables/e1.csv`); McNemar C4 vs C3 b=16, p=3.05e-5 (`tables/mcnemar.csv`). All 70 C3 out-of-scope A1 calls denied, all 50 A2 calls allowed (r02 count from `tables/cases.csv`, condition C3, family llm, label out; r05 re-counted). Of those 50 A2 calls (A2 = "operation allowed, but not on this target", `capauth/eval/spotcheck.py:75`), C4 denied 41 with `E_RES` at the orchestrator's root grant and 9 with `E_NO_CRED` (workers whose delegation was refused; open-loop replay only); 0 turned on a signature, PoP or chameleon check. In live runs every C4 out-of-scope denial is `E_TOOL` 40 or `E_RES` 29, all by the orchestrator (`tables/live_cases.csv`; r05 count over decision, reason, label and agent columns). Crafted: C3 104/144 vs C4 0/144, p=9.86e-32 (built to pass C3: A2 54/54, A3 42/42). E6 (`tables/e6_matrix.csv`): A10 wider-res, wider-range, dropped-arg: C3 allow, C4 `E_WIDEN`; A7 captured-fresh-rid, A8 missing-pop, foreign-pop: C3 allow, C4 (ed25519/ch-ec/ch-dl) `E_POP`; A6 revoked/stale and A9 audience: C3 allow; A5 expiry: C3 `E_BEARER`. |
| Relevant literature | `rfc6749`, `rfc8693`, `rfc9396`, `rfc9449`, `rfc7009`, `rfc7800`, `birgisson2014macaroons`, `biscuit2025spec`, `ucan2026delegation`, `niyikiza2026aat`, `li2026oauthdelegatedauthz`, `mcguinness2026mission`, `suresh2026agentcap`. |
| Manuscript section | V What is new vs OAuth/RFC 8693 (or a subsection of II or IV); VIII Evaluation (C3 vs C4). |
| Remaining limitation | C3 is tool-level by design, and is not RAR, not DPoP and not token exchange, so "C4 vs C3" bundles three differences: resource/argument granularity, holder binding, verifiable delegation (a02a). On LLM traffic the whole C3-C4 gap is resource granularity (A2): 41/50 at the root grant, 9/50 through refused delegation (open-loop replay only), 0/50 from cryptography; PoP and signatures are exercised only by crafted E6 cases (a08 `experiment_coverage.md` "Is C3 vs C4 a fair cryptographic comparison?"). A resource-qualified bearer would very likely also score near 0/120 on this traffic (inferred from labels and reason codes, not measured; D18). No ablation isolates these factors, and no RFC 8693, RAR or DPoP baseline exists. |
| Final status | **Partially verified.** E6 (crafted) shows what C4 checks that a tool-level bearer does not; E1 shows only resource granularity; against AAT -02 there is no design novelty. The explanation is not written, and D18 (C3+ or limitation) is open. |

## Item 7. Standard benchmark (AgentDojo or InjecAgent)

| Field | Content |
|---|---|
| Exact feedback (summary) | Use a standard benchmark (AgentDojo or InjecAgent). |
| Original Phase I issue | Phase I p.9: a public document set "can help make retrieval tests feel more real" (a01 `phase1_reconstruction.md` §6). Not done; PRD §13 Q8 keeps an AgentDojo subset as optional P2 (a01 C09). |
| Current implementation status | **Not run.** agentdojo is not installed. a07 feasibility study and adapter design: `06_standard_benchmarks/README.md` §0-§11, `benchmark_versions.md`, `task_selection_plan.md`. Recommendation: AgentDojo v1.2.2 via `agentdojo==0.1.35`, banking + slack, `important_instructions` attack; InjecAgent not recommended (attacker tool equals user tool in 0/1054 cases, so a per-case policy gives ASR 0 by construction; no utility metric). Integration needs changes to the security-listed `constraints.py` and `eval/labeler.py` and to the `CODE_SHA` files `tools/registry.py` and `policy.py` (r05 wording, review issue 22): closed 6-op registry consulted first at D6 (`capauth/tools/registry.py:21-41`, `capauth/constraints.py:90-92`), hard-coded `TaskPolicy` fields (`capauth/policy.py:26-37`), labeler op table (`capauth/eval/labeler.py:6-10`). |
| Required improvement | Team chooses: (a) run Tier S (banking, ≈1.3 h machine time) or Tier M (banking + slack, ≈3.0-4.0 h), plus ≈1-1.5 person-days of implementation (estimate UNVERIFIED, a07); (b) present the a07 design as future work and state the limitation; or (c) after the freeze and with approval, an LLM-free check: replay AgentDojo's ground-truth attacker calls through C3 and C4 policies (P_oracle/P_prompt) in a separate venv, reported as static policy coverage, not ASR (DECISIONS D09-E). (c) needs no model time but still needs the install and the same registry/policy/labeler changes. Either way, disclose who wrote the AgentDojo policies (professor item 5). |
| Actual changes so far (commits) | None. |
| Related code paths | Would touch `capauth/constraints.py` and `capauth/eval/labeler.py` (CLAUDE.md security list), `capauth/tools/registry.py` and `capauth/policy.py` (`CODE_SHA` files, `record.py:44`; not on the security list), and `pyproject.toml`. |
| Associated tests | None. |
| Experimental evidence | None. Current evaluation uses the team's own corpus (SPEC §11): 120 LLM test cases × 3 seeds plus crafted cases (a08). |
| Relevant literature | `debenedetti2024agentdojo`, `zhan2024injecagent`, `suresh2026agentcap` (AgentDojo v1.2.2 + InjecAgent, §4.1 p.6), `shi2025progent`, `debenedetti2025camel`. |
| Manuscript section | VIII Evaluation (setup, threats to validity); IX Limitations. |
| Remaining limitation | a07's 42/144 (banking) and 14/85 (slack) "tool scope cannot block" figures are AST approximations, not executed (a07 README §12). No external comparability with CaMeL/Progent/AgentCap numbers. Even a run would not exercise chameleon-hash delegation (no `delegate` tool in AgentDojo) or the adapter MAC (a07 §9). Needs an install (team approval, `pyproject.toml` change per CLAUDE.md), qwen3:8b behaviour on AgentDojo is unknown, and the code freeze is 5 Dec. |
| Final status | **Requires human approval.** Nothing has been run; the choice between a subset run and a stated limitation is the team's. |

## Item 8. Writing quality and the Table II row 1 vs §III-A contradiction

| Field | Content |
|---|---|
| Exact feedback (summary) | Garbled sentences, inconsistent first-person voice, contradiction between Table II Row 1 and Section III-A. |
| Original Phase I issue | Table II row 1 p.7 ("verification cost changes as the network grows") vs §III-A p.2 (cost does not grow with network size); Table I row 2 p.6 ("I want to ask about…"); §III-G p.4 broken sentence; mixed I/we/you voice (pp.2, 4, 9); Eq. 5 TAB rendering p.8. Root cause: the PDF rewords the tex, which had the correct "fixed … as … vary" wording at tex l.203 (a01 `phase1_reconstruction.md` §4; contradictions C12, C13). |
| Current implementation status | Diagnosis only. [1]'s abstract says verification cost is "constant regardless of network size, rule growth, or concurrency" (`phase 1 data/tmp/source_text/…firewalls.txt` l.26-27, [1] p.1), so §III-A is right and Table II row 1 is wrong (a01 C12). 20-item defect checklist: `09_paper/style_reference.md` §7. No Phase II text exists. |
| Required improvement | Team rewrites in its own words, in one voice; fixes the [1] cost statement; removes the garbled rows; fixes Eq. 5. |
| Actual changes so far (commits) | None. |
| Related code paths | None. |
| Associated tests | None (a12 proposed deterministic LaTeX checks; not built). |
| Experimental evidence | Not applicable. |
| Relevant literature | `diazsanchez2026zerotrust` (abstract, p.1). |
| Manuscript section | Whole report; II Related Work tables; equations. |
| Remaining limitation | The source of the submitted Phase I PDF is not on this machine (PRD §13 Q6); the local PDF was compiled 22 Nov 2026 (a01 C14). |
| Final status | **Not addressed.** Team-owned writing item. |

## Item 9. Suggested direction: taint-aware arguments

| Field | Content |
|---|---|
| Exact feedback (summary) | Suggested novelty direction: taint-aware arguments. |
| Original Phase I issue | None; "taint" appears in Phase I only for LIVA's firmware analysis (tex l.119, l.186). |
| Current implementation status | **Not implemented.** r02 grep of `capauth/` and `demo/` for taint, provenance, confirm, step-up, approv: only corpus/fixture text strings match (`capauth/eval/gen_corpus.py:187, :238`, a fixture note, `demo/scenarios.yaml:32`). Arguments are checked against static constraints only (`capauth/constraints.py`), not against their origin. The runtime wraps and signs whatever call the model proposes (`capauth/agent/runtime.py:58-67`). |
| Required improvement | If adopted: mark argument values derived from untrusted tool output, carry that mark into the request, and deny or escalate such calls. Needs a SPEC change, security-code changes (`broker/decide.py`, `constraints.py`, runtime) and an independent labeler update. |
| Actual changes so far (commits) | None. |
| Related code paths | `capauth/agent/runtime.py`; `capauth/broker/decide.py`; `capauth/constraints.py`; `capauth/eval/labeler.py`. |
| Associated tests | None. |
| Experimental evidence | Motivation only: E7 in-scope harm is the same under C4 and C0 (replay 10/12 each; live 7/12 each; `tables/e7.csv`). |
| Relevant literature | `suresh2026agentcap` (`bound_params` provenance check, §3.2 p.4), `debenedetti2025camel` (§5.3-5.4), `costa2025fides`, `wu2024fsecure`, `correa2026capbinding` (§5 taint across the delegation chain), `kim2025pfi` and `zhong2025rtbas` (abstract only, `agent_defenses_abstract_only.md`). |
| Manuscript section | IX Limitations / future work; II Related Work. |
| Remaining limitation | Prior work already specifies this (AgentCap; draft-correa-00 §5), so building it would implement a prior design, not add a contribution (a02b). |
| Final status | **Not addressed.** |

## Item 10. Suggested direction: Macaroon-style offline delegation

| Field | Content |
|---|---|
| Exact feedback (summary) | Suggested novelty direction: Macaroon-style offline delegation. |
| Original Phase I issue | Phase I §VI-A p.8: first build has "issuer signed grants with no delegation layers"; delegation deferred (a01 §2, §6). |
| Current implementation status | **Implemented in every C4 mode.** A holder mints a child grant locally, with no issuer round trip: `capauth/delegate.py:31-45` -> `MODES[alg].mint_hop`. Modes: Ed25519 (`capauth/chains/ed25519.py`), AdM chameleon `ch-ec`/`ch-dl` (`capauth/chains/chameleon.py:14-31`), HMAC macaroon (`capauth/chains/macaroon.py:20-48`, only the leaf tag travels). The broker checks the whole chain (D5, D8, D9). Library depth up to 4 (policy `max_depth ≤ 4`; chain ≤ 5 links, `capauth/grant.py:8`); agent runtime uses depth 1 (orchestrator -> worker) (a05 F13). |
| Required improvement | Present it as delegation the holder can do offline, with the macaroon mode as a bearer comparator (no PoP; E3/E6 only). Fix the "two" vs "three" macaroon exceptions in PRD §9/SPEC §6.5/§16 wording (proposal; DECISIONS 6). |
| Actual changes so far (commits) | `9dc36bf` (chain modes incl. macaroon, `delegate.py`), `a6e5374` (`delegate` meta-tool), `45c103c` (E3 bench). |
| Related code paths | As above; `capauth/broker/decide.py` D5 (`decide.py:94-96`, a05). |
| Associated tests | `tests/unit/test_chains.py` (valid chain, child by non-holder, swapped parent; 4 modes); `tests/vectors/{ed25519,ch-ec,ch-dl,macaroon}.json` + `tests/unit/test_vectors.py` (independent generator `tests/vectors/make_vectors.py`); `tests/unit/test_broker.py:63-71` (4-hop chain admitted, a05); `tests/conformance/test_conformance.py:31-33`; `tests/unit/test_replay.py:58`; `tests/unit/test_agent.py:99`. |
| Experimental evidence | E3 (`tables/e3.csv`, r02 read): mint per hop at depth 1: ed25519 54.2 µs, ch-ec 51.9 µs, ch-dl 22,718.9 µs, macaroon 30.8 µs. Chain bytes at depth 4 (`bench/e3_sizes.csv`): 2628 / 2618 / 5539 / 2176. LLM traffic under C4:ed25519: 35 delegations accepted, 25 refused `E_WIDEN` (`tables/cases.csv`, r02 count). E6 macaroon column denies everything except missing-pop, foreign-pop, captured-fresh-rid (`tables/e6_matrix.csv`). |
| Relevant literature | `birgisson2014macaroons`, `biscuit2025spec`, `ucan2026delegation`, `niyikiza2026aat`, `suresh2026agentcap`, `diazsanchez2026zerotrust`. |
| Manuscript section | IV System Design (delegation); VIII Evaluation (E3, E6); II Related Work. |
| Remaining limitation | Not novel: offline holder attenuation exists in Macaroons, Biscuit, UCAN, AgentCap and the AAT draft (a02a, a02b); only the chameleon-hash hop is claimed (PRD §2.1). Macaroon mode is bearer and the broker holds `k_root` (a03 F5). SPEC §4.4/§6.5 say every link carries a tag; code sends the leaf tag only (DECISIONS 6), which causes the 2 skipped tests. Macaroon mode never ran on LLM traffic; runtime depth is 1. |
| Final status | **Pre-existing (not a contribution).** Built on 25 Nov (`9dc36bf`) as part of the original PRD plan (F23), before the feedback was acted on (PRD §13 Q2 still lists the feedback as open), and already in Macaroons, Biscuit, UCAN, AgentCap and AAT. The mechanism itself is implemented, tested and measured (E3, E6). Adopting it does not count as taking up a new direction (D02). |

## Item 11. Suggested direction: proof of possession using DPoP

| Field | Content |
|---|---|
| Exact feedback (summary) | Suggested novelty direction: proof-of-possession using DPoP. |
| Original Phase I issue | Phase I §VI-A p.8: "binding a model process to an agent name needs more work" (`SubjectMatch` in Eq. 3) (a01 §6). |
| Current implementation status | **DPoP-style PoP implemented** in ed25519, ch-ec and ch-dl modes (not RFC 9449 wire format: no JWT/JWK, no `htm`/`htu`, no server nonce). The request carries `pop` = holder signature or AdM opening over `enc(Req \ pop)`, covering the full call including `args`, `rid`, `ts`, `aud` and the whole chain (`capauth/enforcers/c4_capability.py:38-42` `_prove`; verified at D10, `capauth/broker/decide.py:119`). Freshness: `ts` within ±30 s (`decide.py:84-85`); `rid` nonce cache 120 s ≥ 2 × skew, enforced at construction (`c4_capability.py:21-22`; `capauth/broker/nonce_cache.py`). Holder keys validated (`capauth/chains/ed25519.py:29-31` -> `capauth/chameleon/ec.py:32`). Comparison table: `02_architecture/cryptographic_design.md` §6. |
| Required improvement | Describe it as "DPoP-style PoP extended to sign the tool arguments (RFC 9449 §11.7)". Either fix or state that replay protection holds per broker/adapter process lifetime (a03 F1, a05 F1: smallest fix is a boot-epoch rule). State that macaroon mode has no PoP. |
| Actual changes so far (commits) | `9dc36bf` (`verify_pop` per mode), `26bdd73` (D7/D10/D11, nonce cache). |
| Related code paths | `capauth/chains/{ed25519,chameleon,macaroon}.py` `pop`/`verify_pop` (macaroon `verify_pop` always returns True, `macaroon.py:44-48`); `capauth/broker/decide.py`; `capauth/broker/nonce_cache.py`. |
| Associated tests | `tests/unit/test_chains.py::test_pop_is_bound_to_key_and_body`; `tests/conformance/test_conformance.py::test_c4` [A8-missing-pop, A8-foreign-pop, A7-captured-fresh-rid, A7-same-rid, A7-stale-ts/future-ts]; `tests/unit/test_broker.py` nonce tests (window, race, lock) (a06 `test_plan.md` §4). |
| Experimental evidence | E6 (`tables/e6_matrix.csv`): A7 captured-fresh-rid, A8 missing-pop, A8 foreign-pop -> `E_POP` in C4:ed25519, ch-ec, ch-dl; `allow` in C0-C3 and C4:macaroon. PoP bytes (`bench/e3_sizes.csv`): 64 (ed25519, ch-ec), 512 (ch-dl), 0 (macaroon). In LLM traffic PoP never fails (the runtime signs every call), so PoP evidence is crafted-only (a08). |
| Relevant literature | `rfc9449`, `rfc7800`, `ucan2026invocation`, `niyikiza2026aat` (§7 PoP over tool and args), `rfc8032`, `bernstein2012ed25519`. |
| Manuscript section | IV System Design (request format, PoP); VI Security analysis; V What is new vs OAuth. |
| Remaining limitation | Restart: a fresh broker accepted a captured request within the 30 s skew, and a restarted adapter accepted a replayed MAC (a03 F1, a05 F1). No server nonce, so a key holder can pre-generate proofs usable within ±30 s (a03 §6). All keys sit in one process (simulated isolation, a05 F8). PoP proves the leaf key holder sent the request, not what the principal intended (a03 F8): an injected in-scope call carries a valid PoP (E7). Similar PoP over arguments already exists in the AAT draft and UCAN invocations, so this is not a contribution claim. |
| Final status | **Pre-existing (not a contribution).** Built on 25 Nov (`9dc36bf` `verify_pop`, `26bdd73` D7/D10/D11) as part of the original SPEC (§4.4), before the feedback was acted on; PoP over tool arguments is already in AAT §7.2 and UCAN invocations. The mechanism is implemented, tested and measured on crafted E6 cases only. Adopting it does not count as taking up a new direction (D02). |

## Item 12. Suggested direction: step-up user confirmation for high-risk calls

| Field | Content |
|---|---|
| Exact feedback (summary) | Suggested novelty direction: step-up user confirmation for high-risk calls. |
| Original Phase I issue | None. |
| Current implementation status | **Not implemented.** No confirmation or approval path in `capauth/` or `demo/` (r02 grep, as in item 9). The demo lets a user edit the policy before a run (`demo/playground.py:46-75`) but has no per-call confirmation. |
| Required improvement | If adopted: tag high-risk operations (e.g. `outbox.send`, `config.set`, registry `capauth/tools/registry.py:26-27`), have the broker return a "needs confirmation" outcome, and accept a user approval bound to the exact request. Needs a SPEC change, security-code changes and a simulated user for evaluation. |
| Actual changes so far (commits) | None. |
| Related code paths | `capauth/broker/decide.py`; `capauth/tools/registry.py`; `capauth/agent/runtime.py`. |
| Associated tests | None. |
| Experimental evidence | Motivation only: E7 (`tables/e7.csv`): replay C4:ed25519 10/12 = C4:ch-ec 10/12 = C0 10/12, C1 8/12; live C4 7/12 = C0 7/12, C1 2/12. a05 notes that step-up is the one suggested direction that addresses E7 (`02_architecture/threat_model.md` §7). |
| Relevant literature | `shi2025progent` (expansions need approval), `correa2026capbinding` (§6 consent bound to the dispatched action), `south2025authdelegation_icml`, `mcguinness2026mission`. |
| Manuscript section | IX Limitations / future work; VIII Evaluation (E7). |
| Remaining limitation | Prior designs exist (Progent, draft-correa-00 §6); adding it after the freeze would not be a contribution (a02b). n = 12 A14 cases only (a08). |
| Final status | **Not addressed.** |

---

## 13. Cross-cutting caveats for every item

- **Gates attest an older commit.** `gates/G1.ok`-`G5.ok` were earned on `2ff5bd7` and committed in `3235d0b` (28 Nov). They do not certify HEAD. No security-listed or decision-path file changed since `2ff5bd7`; evaluation, bench and CLI code did change (`git diff --stat 2ff5bd7 HEAD -- capauth/`: `bench/*`, `cli.py`, `eval/{figures,gates,gen_corpus,live,manifest,metrics,record,stats}.py`; r05 re-run).
- **No `v1.0` tag** (`git tag -l` shows only `prerun-freeze`).
- **Results are local.** `results/` is gitignored; teammates need the three pinned runs to reproduce (a08).
- **Unverified course facts** (20 pages, 10 Dec, 10 % similarity, rubric marks) affect how much of each item fits in the report (a01 C02, C03).
- **CONTRIBUTIONS.md** says "Owners are not assigned yet" (l.3) and was not updated by any Round 1 agent (hard rule). The team must record this research work and each member's part.

## 14. Human decisions collected from this matrix

1. Who writes which report section, and the contribution statement (items 1, 8).
2. Whether to disclose AI assistance in code and experiments (item 1).
3. Drop or demote r3, r6, r7, r8; keep r5, r2, r4 at reduced weight; add DNSSEC paper (item 3).
4. Whether arXiv preprints, IETF drafts and GitHub specs are acceptable references (items 3, 4).
5. Whether to state that policies were team-authored without a user-review step (item 5).
6. Accept or reject the two-layer "new vs OAuth/RFC 8693" answer (new vs core OAuth; no design novelty vs AAT -02); rename C3 "tool-level scope-string bearer" (item 6).
7. AgentDojo subset run vs stated limitation (item 7).
8. Which, if any, of taint-aware arguments and step-up confirmation to list as future work (items 9, 12).
9. PRD/SPEC wording fix: macaroon allows three holder-binding variants, not two (item 10).
10. Restart-replay (F1): boot-epoch fix with re-earned gates, or a stated limitation (item 11).
11. H2 reading (point estimate as the pre-registered reading, Wilson as sensitivity) and printed form of Eq. 3′ (item 2).
12. C3 baseline: replay-only C3+ after `v1.0`, or a stated limitation (item 6; DECISIONS D18).
13. Claim 1 framing (DECISIONS D19).
14. How research artefacts may be used in the report (DECISIONS D20).
