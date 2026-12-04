> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Research gap: derivation from the literature matrix

Agent r01-literature-merge, 4 Dec 2026, repo HEAD 83c58b1. Revised by r05-revise after the Round 2 review (issues 1, 2, 8, 9, 16, 24 in `11_agent_worklogs/review_rounds/round2_resolution.md`). **Everything below is analysis. The gap statements in §4 are not claim text: the team rewrites them from scratch (DECISIONS D20).** Source of every row reference: `research_phase2/01_literature/literature_matrix.csv` (`#n` = `S. No.`, `#R` = CapAuth reference row). Label meanings: `01_literature/README.md` "Conventions". Claims and their limits: `01_literature/novelty_analysis.md`. The gap is stated only within PRD §2.1; nothing here widens it.

## 1. Method

- Matrix: 48 sources + `#R`. Groups: standards #1-#8, capability token / agent delegation systems #9-#20, LLM-agent defenses without credentials #21-#33, chameleon/trapdoor work #34-#46, benchmarks #47-#48.
- Feature columns (Holder key binding, Argument constraints, Offline attenuation, Per-request PoP, Revocation) carry a status label taken from the Round-1 cell text; two summary columns were added by r01: "Delegation authenticator (hop crypto)" and labels on "Who sets the scope" / "Prompt-injection role".
- Counts below are computed from the CSV (r01 script in its scratchpad, `build_matrix.py` + a count pass). A row counts as "Yes" only if its label starts with `Yes`.
- Evidence strength: 21 rows full text, 9 partial, 15 abstract only, 3 metadata only (`Read depth` column). Abstract-only rows are used only to show that something exists, never that something is absent.
- Phase I gap (for reference): no reviewed paper combined (1) a cryptographic grant bound to principal and agent, (2) typed tool/resource/operation/argument scope, (3) verifiable narrowing delegation, (4) enforcement at the tool boundary under prompt manipulation (`docs/PRD.md` §1 l.18-23, list at l.20-23). Step A re-tests that gap against the new matrix.

## 2. Coverage counts by group

| Group (rows) | Holder key binding Yes | Argument constraints Yes | Offline attenuation Yes | Per-request PoP Yes | Revocation Yes |
|---|---|---|---|---|---|
| Standards (#1-#8) | 2 (#3, #6) | 0 (RAR #5 Partial) | 0 | 1 (#6) | 1 (#2, AS-side) |
| Capability / agent delegation (#9-#20) | 5 (#11, #13, #14, #15 secondary, #16 abstract) | 4 (#9, #11, #13, #14) | 10 (#9-#18; #19 DelegateGuard attenuates online inside its monitor, #20 informal only; r05 correction) | 5 (#11, #13, #14, #15 secondary, #16 abstract) | 4 (#11, #12, #15 secondary, #19) |
| Agent defenses (#21-#33) | 0 | 4 (#21, #22, #28, #30 abstract) | 0 | 0 | 0 |
| Chameleon/trapdoor (#34-#46) | 2 (#34, #35) | 1 (#35, record-level) | 0 | 1 (#34) | 0 |
| CapAuth `#R` | Yes | Yes | Yes | Yes | Yes |

Who sets the scope (agent-relevant rows #9-#33): fixed deployment policy #12, #19, #21, #24, #26, #32; user/resource owner #11, #14, #20, #23, #25; issuer/AS policy #9, #10, #13, #15, #16; user consent + AS #17; LLM-generated #22, #28; learned retriever #18; mixed #30. `#R`: fixed per-task policy.

## 3. Derivation

**Step A. The Phase I four-property gap is closed by prior work.**
- Rows with Yes on binding, typed arguments, offline attenuation and PoP: #11 UCAN (generic, not agent-specific), #13 AAT draft -02 (agent tool calls, enforcement point fronting the tool server), #14 draft-correa-00 (via AAT), and `#R`.
- #12 AgentCap has signed attenuating chains at the tool boundary but "Partial" binding, "Partial" (provenance-only) argument control and no PoP in its text (r01 grep of v2: no nonce/replay/possession).
- Consequence: "a broker with signed, attenuable, argument-scoped, holder-bound capabilities for agents" is not a gap. This matches PRD §1.1 l.46 ("no longer new") and PRD §2.1 "Not claimed".

**Step B. What the full-feature rows lack.**
- Revocation: #13 "No: None defined" (§9.8 L2973-2993); #14 not specified beyond AAT; #11 Yes but release candidate and RECOMMENDED only.
- Evaluation with LLM agents: #11 "Not described", #13 "None (protocol spec)", #14 "Six conformance vectors; no evaluation".
- Consequence: the remaining space is an *implemented and measured* system, not a new design. This supports CapAuth's experimental claims (2, 3), not a design-novelty claim.

**Step C. Delegation authenticator: no chameleon-hash hop authenticator in any agent or capability row.**
- Column "Delegation authenticator": #9 and #18 HMAC chains; #10, #11, #12, #13, #14 public-key signature chains (Ed25519: default in #10, RECOMMENDED in #11, mandatory in #13, used in #12; #14 inherits #13); #15-#17 signed/key-bound tokens (abstract or secondary); #19 non-cryptographic monitor; #20 signed OIDC-style tokens; #21-#33 no credentials.
- Chameleon/trapdoor authenticators appear only in #34-#46, which are primitives or single-step delegations outside LLM agents: #34 [1] one attester -> device step (a02c D9), #35 DNSSEC DNS-A -> DNS-D only, #36-#46 primitives or blockchain/sanitizable settings.
- Full-text search support: a02b grep of 14 agent papers + 2 drafts for "chameleon"/"trapdoor" found nothing relevant (`01_literature/closest_work_agents.md` §5.1). r01 checked the arXiv abstracts of four further leads (MiniScope 2512.11147, Agentic JWT 2509.13597, "Capability Gates Are Not Authorization" 2606.28679, ClawGuard 2604.11790): no chameleon/trapdoor terms (abstracts only).
- Consequence: **G1** below.

**Step D. Who sets the scope (professor point 5).**
- Not a gap: fixed trusted policy is the choice of #12, #19, #21 and others; user-approved scope in #20, #23, #25. CapAuth (`#R`) follows that established line (`capauth/enforcers/c4_capability.py:27-32`; `capauth/agent/delegation.py:7-8`).
- Contrast worth stating: #22 Progent and #28 Conseca let an LLM write the scope; #18 CAPMAS uses a learned retriever. CapAuth never lets the model write the root scope.
- Two precisions (r05, review issue 6):
  - The model does choose scope below the root: the orchestrator picks the worker's `{tool, res}` through the `delegate` meta-tool; only argument bounds are copied from the policy (`capauth/agent/runtime.py:69-84`; `capauth/policy.py:114-129`). The child must still pass Eq. 4′ (`capauth/delegate.py:13-16`). So "never the LLM" holds for the upper bound only: the LLM can narrow scope for a worker, never widen it.
  - The root policies are written by the team, per task, from the task text, in the same generator call that writes the oracle (`allow` and `oracle.required_effects` together, `capauth/eval/gen_corpus.py:288-290`). In the experiments the team acts as a simulated user. How tight a real user's policy would be is untested; a07's P_prompt plan (`06_standard_benchmarks/README.md` §7) is the only planned test of it.

**Step E. Evaluation design (claim 2).**
- Standard benchmarks: AgentDojo used by #12, #21, #22, #24, #27, #29 (abstract), #32 (abstract); InjecAgent by #12, #25, #26. `#R`: own corpus only. This is a weakness, not a gap (professor point 7).
- Several treatments on the same attacks: #19 DelegateGuard §5.6 Table 1 p.12 compares five treatments (unrestricted, static allowlist, label-flow IFC, output monitor, DelegateGuard) on the same 26 within-authority attacks, deterministic agents; its LLM runs compare only unrestricted vs DelegateGuard (§5.4-5.5 p.11; App. B Table 4 p.18). #12 AgentCap: native vs AgentCap vs Progent on benchmarks; ambient-authority and lifetime-and-budget-only baselines only in hand-built scenarios (§4.4 p.7-8). #18 CAPMAS compares against RFC 8693 for cost only.
- No row replays the same recorded LLM traffic through a tool-level scope-string bearer (CapAuth's C3, `tool:op` only by design; not a full OAuth deployment), a broad bearer, an LLM judge and a capability broker with paired tests. CapAuth does (`docs/SPEC.md` §9, §12 l.645, l.709; `results/20261129-1310-e6b0d11/tables/e1.csv`, `mcnemar.csv`).
- Consequence: **G2**, narrower than PRD wording suggests; DelegateGuard must be cited.

**Step F. Residual risk inside a valid grant (claim 3).**
- #19 DelegateGuard proves (Prop. 1 p.13) that content-blind capability predicates cannot stop leaks through an authorized observable sink and measures them (3/26 in §5.6; 9/45 in §5.5). #13 AAT states that exfiltration through authorized arguments is not mitigated (L2763-2770). #12 AgentCap describes residual successes qualitatively (§4.3 p.7). #21 CaMeL addresses part of it with reader policies.
- CapAuth reports E7 for every condition on identical traffic (`results/20261129-1310-e6b0d11/tables/e7.csv`: replay C0, C2, C3, C4:ed25519, C4:ch-ec 10/12 each, C1 8/12).
- Consequence: **G3**, a measurement gap only; the concept is established.

**Step G. Standards vs CapAuth (professor point 6).**
- #1 RFC 6749, #4 RFC 8693, #5 RFC 9396: offline attenuation "Not specified" (8693: every exchange is an online AS round trip, prior actors informational only §4.1; 9396: no standard comparison of two authorization details §6.1).
- #6 RFC 9449: PoP covers method/URI/time/token hash, not the body (§11.7).
- CapAuth (`#R`) has holder-side narrowing checked by the verifier and PoP over the full request; but #13 AAT already specifies exactly this on top of OAuth (AAT §1.1 L317-330 "Building on OAuth"; §7.2 PoP JWT with required `aat_tool` and `hta` tool-argument claims).
- Two-layer answer (r05, review issues 1-2):
  - Against core OAuth (RFC 6749, RFC 8693, RFC 9449): (a) offline holder attenuation checked per hop by the verifier and (b) PoP over the tool arguments are not in those documents.
  - Against the OAuth-based AAT -02 draft: no design novelty. What remains is the chameleon hop mechanism (claim 1), an implemented and measured system (AAT has no evaluation), and the fail-closed rule for a missing or stale revocation view (`E_REVOCATION_STALE`). AAT §9.8 (L2973-2993) "defines no revocation mechanism"; it points to a status list for root tokens and leaves descendant revocation to a companion document.
- Measurement caveat (review issue 1): C3 is a tool-level scope-string bearer (`tool:op` only, `capauth/policy.py:87-89`; `capauth/enforcers/c3_scoped.py:1, 33`), a design choice. RFC 6749 §3.3 says scope strings "are defined by the authorization server", so an OAuth deployment could put the resource in the scope string. On LLM traffic every C3-allow/C4-deny call is A2 "operation allowed, but not on this target" (`capauth/eval/spotcheck.py:75`): 50/50, of which C4 denied 41 with `E_RES` at the root grant and 9 with `E_NO_CRED` (worker calls after a refused delegation, open-loop replay only), and 0 through a signature, PoP or chameleon check (r05 count over `results/20261129-1310-e6b0d11/tables/cases.csv`, decision and reason columns). So E1 C3-vs-C4 is evidence of resource granularity, not of what is new vs OAuth. The OAuth-relevant evidence is E6 (A7, A8, A10 rows, `e6_matrix.csv`), which is crafted. See DECISIONS D18.

## 4. Gap statements (analysis, bounded by the search)

**Rewrite from scratch.** The wording below is AI-assisted analysis; it must not be pasted or paraphrased into the report (professor item 1; DECISIONS D20). Keep the qualifiers ("reviewed", "agent-authorization", "tool-level") in whatever the team writes.

| Id | Gap | Supporting rows | What is NOT the gap | Maps to |
|---|---|---|---|---|
| G1 | No reviewed agent-authorization work uses chameleon-hash (trapdoor) openings as the hop authenticator of multi-hop, attenuating grant chains; in the reviewed chameleon rows, chameleon-hash delegation is single-step and outside LLM agents. The "multi-hop" part was checked against a bounded set only: #37, #40, #41 metadata only; #38, #39, #42, #43, #44, #46 abstract only; no targeted search outside agents yet (§5, §6 item 5) | #9-#33 (none), #34-#35 (single step), #36-#46 (primitives) | Signed attenuating agent tokens (#11, #13); a security advantage of the chameleon mode (none shown) | PRD §2.1 claim 1 |
| G2 | No reviewed work replays identical recorded LLM-agent traffic through a tool-level scope-string bearer, a broad bearer, an LLM judge and a capability broker with paired statistics | #12 (different baselines), #18 (cost only), #19 (multi-treatment but no credential baselines, deterministic agents) | Comparing several treatments on the same attacks (#19 did); standard-benchmark results (CapAuth has none); evidence of what is new vs OAuth (the C3 baseline is tool-level by design, so E1 C3-vs-C4 measures resource granularity; D18) | PRD §2.1 claim 2 |
| G3 | No reviewed work reports in-scope harmful actions as a separate metric for each of several enforcement conditions on identical traffic | #19 (Prop. 1, measured for DelegateGuard and four treatments on deterministic agents), #13, #12 | The insight that capabilities cannot stop in-scope harm (#19 Prop. 1, #13 L2763+) | PRD §2.1 claim 3 |

## 5. Threats to validity of the gap

- Bounded search: Round-1 seed lists + references found in them + a02c's two web searches + r01's four abstract checks. No systematic database search (a02b worklog "Remaining uncertainty").
- G1's "multi-hop" part in particular: no targeted search for multi-level chameleon-hash, sanitizable-signature or redactable-credential delegation outside agents is recorded, and 9 of the 13 chameleon rows are metadata or abstract only (#37, #40, #41 metadata; #38, #39, #42, #43, #44, #46 abstract; `literature_matrix.csv` "Read depth"). Any wording of G1 keeps the "agent-authorization" qualifier (r05, review issue 24).
- 15 abstract-only rows; absence of a feature in an abstract is not evidence of absence.
- Fast-moving sources: AgentCap changed numbers between v1 (31 Oct) and v2 (3 Dec 2026); AAT is at -02; about 85 agent auth/delegation Internet-Drafts exist and only a few were read (a02b finding 10).
- G1 rests on full text of the agent papers but the cryptographic soundness of the adaptation is open: AdM unread (#38), required property stronger than key-exposure freeness (a02c D14).
- G2 and G3 depend on DelegateGuard's description being complete; its LangGraph real-LLM runs (App. B Table 4 p.18) report only DelegateGuard rows, read by r01 from the table only.
- Results cited come from `results/20261129-1310-e6b0d11` (aggregate tables; not regenerated by this agent).

## 6. To do before the report uses this gap (team)

1. Read SAGA (NDSS 2026) and the four Round-2 leads in full; re-check G1-G3 against them.
2. Read AdM (ePrint 2004/243) and Ateniese et al. 2017 (ePrint 2016/757) for the property behind G1.
3. Decide whether to run a small standard-benchmark slice (professor point 7); see `research_phase2/06_standard_benchmarks/`.
4. Cite DelegateGuard §5.6/Prop. 1 next to claims 2 and 3 (`novelty_analysis.md` §8, proposals 2-3).
5. Run one targeted search for G1 before the report and record the queries, dates and hits (plan R5-01). Suggested query set (r05; not run): "multi-hop chameleon hash delegation", "chameleon hash delegation chain", "sanitizable signature delegation chain", "redactable credential delegation", "chameleon hash capability token", "trapdoor hash attenuation", on Google Scholar, IACR ePrint and dblp. Abstract-level hits show only that something exists; they cannot show absence.
