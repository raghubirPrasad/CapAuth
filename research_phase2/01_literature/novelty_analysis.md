> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Novelty analysis notes: what CapAuth reuses, integrates, measures, may adapt, and must not claim

Agent r01-literature-merge, 4 Dec 2026, repo HEAD 83c58b1. Row numbers `#n` refer to `literature_matrix.csv` (`S. No.`; `#R` = CapAuth reference row). Detailed per-system comparisons stay in `closest_work_agents.md` (a02b, facts K1-K20) and `paper_notes/rfc8693.md` (a02a). Everything here is analysis for the team. Items marked **PROPOSAL** are suggestions; none changes PRD §2.1. Revised by r05-revise after the Round 2 review (issues 1-4, 8, 10, 14, 17 in `11_agent_worklogs/review_rounds/round2_resolution.md`). **No sentence here is claim or report text: the team rewrites from scratch (DECISIONS D20).**

## 0. The claim boundary (fixed by the PRD)

| Item | Text (paraphrased) | Pointer |
|---|---|---|
| Claim 1 | Trapdoor/chameleon-hash delegation for agent capabilities, adapted from [1]; shown next to the Ed25519 mode on the same traffic, and "measured against" Ed25519 chains and HMAC macaroon chains; called "the main novel element". As run: ch-ec vs Ed25519 on the same recorded and live traffic (`config.yaml` l.9 `c4_modes: [ed25519, ch-ec]`); ch-dl on crafted and conformance cases only (`e1.csv` `C4:ch-dl` n = 132, crafted); macaroon in E3 and E6 only (PRD F23; no macaroon row in `e1.csv`) | `docs/PRD.md` l.54 (§2.1 item 1), l.148 (F23) |
| Claim 2 | Controlled comparison of five enforcement conditions (C0-C4) on identical recorded traffic from a local model, incl. scoped-bearer and LLM-judge baselines | `docs/PRD.md` l.55 |
| Claim 3 | Measured residual risk E7: harmful actions inside a valid grant | `docs/PRD.md` l.56 |
| Not claimed | First capability or least-privilege system for LLM agents | `docs/PRD.md` l.58 |
| Non-goal | New cryptographic primitive; "only new parts are how they are applied and the edwards25519 instantiation" | `docs/PRD.md` l.88 |
| SPEC caveat | ch-ec with hashed F is "our own adaptation, and its security argument is informal. The report must say so." | `docs/SPEC.md` l.353 |

## 1. Established mechanisms CapAuth reuses (not novel; cite the source)

| Mechanism in CapAuth | Where in CapAuth | Prior source(s) with pointer (matrix row) |
|---|---|---|
| Capability = unforgeable token naming authority; least privilege; fail-safe default; complete mediation | broker default-deny (`capauth/broker/decide.py:68-122` `decide()`/`_reason()`); any exception -> E_INTERNAL in the fail-closed wrapper `capauth/enforcers/base.py:49-56` (CLAUDE.md rules) | Dennis & Van Horn 1966 (origin; full text UNREAD); Saltzer & Schroeder 1975 §I.A.3 (a02a read §I only); Miller et al. 2003 pp.8-12 |
| Holder-side offline attenuation of a token | Eq. 4′ `attenuates()` `capauth/delegate.py:13-16` | Macaroons §II-III pp.2-5 (#9); Biscuit Overview/attenuation (#10); UCAN Attenuation, main spec L458-460 (#11); AAT I2-I5 L1352-1744 (#13); AgentCap §3.1 p.3 (#12); CAPMAS (#18) |
| Public-key signature chain, child signed by the parent holder's key | ed25519 mode `capauth/chains/ed25519.py:37-42` | AAT I1 L1419-1430 (#13); UCAN delegation chain (#11); Biscuit block chain (#10); AgentCap Ed25519 JWT (#12) |
| HMAC caveat chain | macaroon mode `capauth/chains/macaroon.py:20-24` | Macaroons §III, Fig. 7 p.6 (#9); CAPMAS (#18). Only-target-verifies limit: Macaroons §IV-D p.9 (r01 spot check 8) |
| Typed argument constraints with a conservative subset check | `capauth/constraints.py:22-41` (eq, in, range, prefix, maxlen); SPEC §5.3 | AAT constraint vocabulary and I4 structural subsumption L966-1059, L1379-1384 (#13); UCAN policy predicates (#11); RFC 9396 type-specific fields §2 (#5, semantics left to each type §6.1); Progent Z3 subset check §4.3 p.6 (#22) |
| Per-request proof of possession over the request | PoP = holder signature over `enc(Req \ pop)` (`chains/ed25519.py:44-48`; SPEC §4.4) | RFC 9449 §4.2-4.3 (#6; method/URI/time/jti, body NOT covered §11.7, r01 spot check 16); AAT §7 PoP over tool + exact args (#13); UCAN invocation signature over cmd, args, nonce (#11); RFC 7800 cnf key semantics (#3) |
| Replay defence by nonce + time window | rid nonce cache + ts skew (skew check `decide.py:84-85`; nonce seen-check D7 `:101`; check-and-insert D11 `:122`; K10) | RFC 9449 jti/iat §4.3, §11.1 (#6); AAT §9.5 L2866+ (#13) |
| Audience restriction on every link | `decide.py` (K12) | AAT aud per token L752-759 (#13); RFC 8693 audience parameter §2.1 (#4) |
| Algorithm allowlist, one alg per chain | E_ALG (K13) | AAT §9.11 L3046+ (#13) |
| Depth bound | `dmax` decrement (`delegate.py:15`) | AgentCap d′ < d §3.1 p.3 (#12, r01 spot check 1); AAT I2 (#13) |
| Revocation where an ancestor's revocation covers descendants | issuer-signed snapshot `capauth/broker/revocation.py:15-17`; chain-wide check (K11) | UCAN revocation RC (#11); DelegateGuard subtree invalidation (#19); RFC 7009 AS-side revocation (#2) |
| Decision outside the model, before the tool | broker + adapter (SPEC §3, §8) | AgentCap gateway (#12); Progent proxy (#22); AAT enforcement point (#13); CaMeL interpreter check before each tool call (#21) |
| Root scope from a fixed, trusted policy (not the LLM) | `capauth/enforcers/c4_capability.py:27-32` -> `policy.scope()`; model can only request a narrower child, argument bounds "never the model's" (`capauth/agent/delegation.py:7-8`) | AgentCap deployment policy §2 p.3 (#12); DelegateGuard trusted adapter §4.3 p.8-9 (#19); CaMeL engine policies §5.2 p.9 (#21); South et al. user-reviewed scopes §4.4 (#20). Contrast: Progent LLM-generated §5 p.7 (#22, r01 spot check 5), Conseca LLM-generated §3 (#28) |
| Policy check before expensive crypto | SPEC §7: D5/D6 before D8-D10 | DNSSEC paper §VI p.12, pattern record checked first (#35; a02c D10) |
| Ed25519 signatures; deterministic CBOR; domain-separation tags | `capauth/encoding.py`; SPEC §6.1 | RFC 8032, Bernstein et al. 2012; RFC 8949 §4.2 (cbor2 canonical = §4.2.3 length-first order, equal to §4.2.1 for text-only keys: a02a finding 7) |
| Chameleon hash primitive and its key-exposure-free DL form | `capauth/chameleon/base.py:16-58` | KR 2000 Fig. 1 p.6 (#36); [1] §3.2.1 p.5 attributes the two-random form to AdM and CHET (#34, #38, #43); AdM full text UNREAD (#38) |
| Holder computes a fresh collision per use (per-flow / per-request) | chameleon PoP = opening of leaf anchor over the request (`capauth/chains/chameleon.py:27-31`) | [1] §3.3.5 p.8, redemption collision + nonce (#34; a02c D11) |

## 2. Engineering integration (CapAuth's combination; each part is prior art)

| Integration point | CapAuth evidence | Closest prior combination | What is actually different |
|---|---|---|---|
| Key-bound grant + typed tool/op/res/args scope + verifiable narrowing + tool-boundary enforcement (PRD §1's four properties) | `#R` row; SPEC §4-§7 | AAT -02 has all four in standards form (#13: Yes on binding, args, attenuation, PoP); UCAN has all four generically (#11); AgentCap lacks typed args and PoP as far as v2 says (#12) | Mostly not different. AAT defines no revocation (§9.8, r01 spot check 14) and has no evaluation; CapAuth has both |
| Revocation that fails closed on a missing/stale view | E_REVOCATION_STALE (`decide.py`, K11); E6 rows A6 stale-view/no-view (`results/20261129-1310-e6b0d11/tables/e6_matrix.csv`) | RFC 7009 §3 leaves RS propagation non-standard (#2); AgentCap stale-state behaviour not stated (#12) | Explicit fail-closed staleness rule; small, design-level |
| Broker-to-tool MAC so tools accept only brokered calls, with a bypass test | `capauth/tools/adapter_app.py:24-30`; A11 (SPEC §8) | AAT treats mediation as a deployment concern §9.1.2 (#13); AgentCap assumes no bypass §2 p.3 (#12) | A tested enforcement-boundary control; engineering, not a new idea |
| Four interchangeable hop authenticators behind one interface (ed25519, ch-ec, ch-dl, macaroon) | `capauth/chains/*.py`; SPEC §6 | none found in the matrix: every capability row uses one authenticator (#9-#19, column "Delegation authenticator") | Enables same-traffic comparison of authenticators (E3, E6); see claim 1 |
| One task-policy file as single source of truth for C2/C3/C4 scopes | SPEC §4.1 l.111-141 | n/a | Needed for a fair comparison; not a research claim |

## 3. Experimental contributions (PRD §2.1 items 2-3) and their closest precedents

| CapAuth element | Evidence in repo | Closest precedent found | Assessment |
|---|---|---|---|
| Five conditions incl. a tool-level scope-string bearer (C3, `tool:op` only by design) and an LLM judge (C1) on identical recorded traffic, paired McNemar tests | SPEC §9 l.493-528, §12 l.645, l.709; `results/20261129-1310-e6b0d11/tables/e1.csv` replay R_unauth by family (never pooled: the `all,all` row mixes 144 crafted calls built to pass C3): LLM C3 50/120, C1 18/120, C4 0/120; crafted C3 104/144, C1 0/144, C4 0/144 (C1 ties C4 on crafted); `mcnemar.csv` | **DelegateGuard §5.6 Table 1 p.12 + App. B Table 4 p.18 (#19)**: five treatments (unrestricted, static allowlist, label-flow IFC, output monitor, DelegateGuard) on the same attacks, deterministic agents; LLM runs compare only unrestricted vs DelegateGuard (§5.4-5.5 p.11). AgentCap §4.3-4.4 p.7-8 (#12): native vs AgentCap vs Progent on AgentDojo/InjecAgent; ambient-authority and lifetime-and-budget-only baselines in scenarios only. CAPMAS (#18): cost-only comparison with RFC 8693 and signed-nested tokens | The multi-condition idea has precedent (DelegateGuard). What remains specific (within this matrix): a tool-level scope-string bearer baseline and an LLM-judge baseline replayed on the same recorded LLM traffic as credential-based conditions, with paired tests. Claim 2 should cite DelegateGuard |
| E6 conformance matrix: which protocol attacks each condition stops | `results/20261129-1310-e6b0d11/tables/e6_matrix.csv`: C3 allows A10 wider-res/wider-range/dropped-arg and A8 missing-pop/foreign-pop; C4:macaroon allows A7 captured-fresh-rid and A8 rows | none in the matrix as a cross-condition table | Useful evidence for the "what is new vs OAuth scope strings" answer (§6 below) |
| E7 residual risk: harmful in-scope actions, per condition | SPEC §12; `results/20261129-1310-e6b0d11/tables/e7.csv` (replay: C0 10/12, C4:ed25519 10/12, C4:ch-ec 10/12, C3 10/12, C1 8/12) | **DelegateGuard Prop. 1 p.13 + §5.6 (#19)**: proves capability predicates cannot stop exfiltration through an authorized observable sink and measures it (3/26 leaks; 9/45 in §5.5). AAT says exfiltration within authorized arguments is not mitigated (#13, L2763+). AgentCap categorises residual successes qualitatively §4.3 p.7 (#12) | E7 as a concept is not new. Specific to CapAuth: reported for every condition on identical traffic, as a separate metric next to R_unauth. Claim 3 should cite DelegateGuard Prop. 1 |
| Authenticator cost comparison at depth 0-4 | `results/20261129-1310-e6b0d11/tables/e3.csv` (median mint at depth 1: ed25519 54.2 µs, ch-ec 51.9 µs, ch-dl 22,719 µs, macaroon 30.8 µs; warm decide at depth 4: 841 / 907 / 385,284 / 289 µs) | CAPMAS (#18) compares macaroon vs RFC 8693 vs signed-nested; AgentCap §4.6 reports issue/verify µs for Ed25519 only (#12); [1] Tables 4-7 (#34) for DL chameleon on RPi4/server | Chameleon vs signature vs HMAC hop cost in one harness: none in the matrix. Do not compare ch-dl with [1]'s tables without stating group size and full-length e (a02c D2, D3, D17) |
| Own corpus, one local model (qwen3:8b), open-loop replay + live | SPEC §11-§12; `config.yaml` | AgentCap, CaMeL, Progent, FIDES, MELON, AgentArmor, RTBAS use AgentDojo; AgentCap, ACE, f-secure use InjecAgent (#47, #48 and their rows) | A limitation, not a contribution (professor point 7) |

## 4. Potentially original adaptation (PRD §2.1 claim 1) and its limits

What appears not to exist in the reviewed set:
- No capability/agent row uses a chameleon-hash or trapdoor opening as the hop authenticator (column "Delegation authenticator", rows #9-#20). a02b grep for "chameleon"/"trapdoor" over the full text of 14 agent papers and 2 drafts: only an unrelated reasoning paper named "Chameleon" (`closest_work_agents.md` §5.1). The four Round-2 leads (MiniScope, Agentic JWT, ScopeGate, ClawGuard) do not mention chameleon or trapdoor in their arXiv abstracts (r01, arXiv API, 4 Dec 2026; abstracts only).
- The chameleon/trapdoor rows (#34-#46) are single-hop or primitives: [1] has one delegation step (#34; a02c D9), the DNSSEC paper DNS-A -> DNS-D only (#35), and none involves LLM agents.

What CapAuth's chameleon mode actually adds (from SPEC §6.4 and code):
- Multi-hop chains g_0..g_n where hop i is an AdM-type opening of the parent's hash-derived anchor over SHA-512(tag ‖ enc(g_i)), with Eq. 4′ checked per hop (`capauth/chains/chameleon.py:20-25`; SPEC §6.4 l.297-351).
- Hash-derived anchors (no initial opening exists), which only works because AdM-type openings need just the hash value, not the old (m, r) (a02c D6; [1] p.5; KR p.5).
- An edwards25519 instantiation with hashed F (ch-ec), SPEC's own adaptation with an informal argument (`docs/SPEC.md` l.353).
- Same aggregate outcomes as Ed25519 on the replayed and live traffic (E1 replay 0/264 for both, live 0/69 for both, `e1.csv`; E7 rows identical, `e7.csv`); per-case identity is what property test P3 checks (CLAUDE.md), not re-run here. Cost (`e3.csv` medians, all depths 0-4, r05 recomputation): ch-ec mint is 4-8 % faster than Ed25519 (depths 1-4); ch-ec decide is 3.6-8.8 % slower warm and 2.8-8.3 % slower cold. ch-dl / Ed25519 is about 300-460× depending on metric (cold decide d0 295×, mint 328-419×, warm decide 413-458×), i.e. 2.5-2.7 orders of magnitude.

Limits the report has to state (all evidence-backed):
- A CapAuth opening (r, s) with e = H(m, r) and F(y^e g^s) = r − C "has the shape of a Schnorr-type signature" (a02c D14). So the chameleon mode is, structurally, a different signature-like authenticator under the parent's key; it gives the same trust structure as the Ed25519 mode. No security advantage over Ed25519 is shown or claimed anywhere in the repo.
- The property CapAuth needs (no new opening of a reused anchor after many openings) is stronger than key-exposure freeness (Derler et al. 2019 p.6 fn.6, App. A p.13; a02c D14). Whether AdM proves it, and in which model, is UNVERIFIED (AdM full text unread, #38).
- "Controlled adaptation" already exists for chameleon hashes in other settings: who may adapt by attribute policy (Derler 2019, #45), admissible-block edits (sanitizable signatures, #40), ephemeral trapdoors (CHET, #43). CapAuth's per-hop scope check (Eq. 4′) is what restricts *what* may be adapted; that check is the same for all authenticators.
- The search is bounded: Round-1 lists plus references found in them, plus two web searches by a02c and four abstract checks by r01. Evidence for "not done before" is weak by nature.

## 5. Claims the team should not make (unsupported by the evidence)

| Do not claim | Why | Evidence |
|---|---|---|
| First capability / least-privilege system for agents | PRD itself excludes it; CaMeL, AgentCap, CAPMAS, DelegateGuard exist; CaMeL makes its own priority claim | PRD l.58; CaMeL p.23 (r01 confirmed); rows #12, #18, #19, #21 |
| Signed attenuable agent tokens with argument constraints and PoP are new | AAT -02 specifies all of them; UCAN generically | #13 (Yes on binding, args, attenuation, PoP); #11 |
| PoP over tool arguments is new | AAT §7 PoP over tool + exact args; UCAN invocation signs args; RFC 9449 §11.7 leaves body integrity to other mechanisms | #13, #11, #6 |
| Holder-side offline delegation is new vs OAuth | Macaroons (2014), Biscuit, UCAN, AAT; AAT §1.1 L317-330 already contrasts with RFC 8693. Two-layer reading: new vs core OAuth/RFC 8693/RFC 9449 documents, not new vs the OAuth-based AAT -02 draft | #9-#11, #13 |
| E1 C3-vs-C4 shows what is new vs OAuth | C3 is tool-level by design; the 50-call LLM gap is resource granularity (A2), 0 from cryptography | `policy.py:87-89`; `cases.csv` (r05 count); D18 |
| Measuring residual in-scope harm is new | DelegateGuard Prop. 1 + measured leaks within granted sinks | #19 (§5.6, Prop. 1 p.13) |
| Comparing several enforcement treatments on the same attacks is new | DelegateGuard §5.6 Table 1 five treatments | #19 |
| Chameleon mode is more secure / more private than Ed25519 | Same aggregate outcomes on replay and live traffic; structurally signature-like; no proof | `e1.csv`, `e7.csv`; a02c D14 |
| A formal security proof exists | Non-goal; Eq. 3′/4′ are operational | PRD l.85 (non-goals); SPEC l.353 |
| CapAuth prevents prompt injection | Non-goal; E7 shows C4 = C0 on A14 in replay (10/12 each) | PRD non-goals; `e7.csv` |
| C4's R_unauth = 0 is an empirical discovery | Follows from design for encoded classes; PRD says so | `docs/PRD.md` §8 (H1 note) |
| Results comparable to AgentDojo/InjecAgent numbers | Own corpus, one local model | SPEC §11-§12; #47, #48 |
| [1] does multi-hop delegation / CapAuth reproduces [1]'s transferable signature | [1] is single-step; CapAuth signs only g_0 and opens derived anchors | a02c D7, D9 |
| "AdM §x, Eq. y" or AdM's theorem | AdM unread | #38; `chameleon_equations_from_sources.md` §1 |
| ch-dl timings vs [1] Table 4/5 as like-for-like | 2048-bit group and full-length e vs [1]'s 3072-bit comparison point; [1] and DNSSEC tables share numbers | a02c D2, D3, D17 |
| CapAuth is an OAuth profile or interoperable with OAuth | No token endpoint, RAR, IANA registries | `closest_work_agents.md` §4 "Interoperability" row |
| Taint-aware arguments or step-up consent would be new additions | Specified in draft-correa-00 §5-§6 and AgentCap `bound_params` | #14, #12 |

## 6. Explicit comparisons requested by the professor and the task

| Compared with | What it provides (pointer) | CapAuth has in addition (pointer) | CapAuth lacks (pointer) |
|---|---|---|---|
| OAuth scoped tokens (RFC 6749 §3.3) vs CapAuth C3 | AS-issued bearer tokens with scope strings "defined by the authorization server" (§3.3), so a deployment may put resources in them; resource owner consent + AS policy (#1; RFC 6749 §1.1, §3.3, §10.3) | Typed-argument scope, holder PoP, holder-side narrowing (#R). OAuth-relevant evidence is E6 (crafted): C3 allows A10 wider-res/wider-range/dropped-arg, A8 missing/foreign PoP and A7 captured-fresh-rid, C4 denies them (`e6_matrix.csv`). E1 is **not** OAuth evidence: C3 is a tool-level scope-string bearer by design (`policy.py:87-89`), and on LLM traffic all 50 C3-allow/C4-deny calls are A2 "operation allowed, but not on this target" (`spotcheck.py:75`): 41 `E_RES` at the root grant, 9 `E_NO_CRED` after a refused delegation (open-loop replay only), 0 from any signature, PoP or chameleon check (r05 count, `cases.csv`). A resource-qualified scope string would likely close most of that gap (UNVERIFIED; D18) | Standard interoperability; C3 is a minimal stand-in (`capauth/enforcers/c3_scoped.py:1`: "tool:op only: no resource, argument or holder check"), not a full OAuth deployment |
| RFC 8693 Token Exchange | Online STS re-issuance with resource/audience/scope; nested `act` history "informational only" (#4; §2.1, §4.1 L725, r01 spot check 15) | Offline narrowing by the holder, checked by the verifier per hop (Eq. 4′, `delegate.py:13-16`); prior hops used for access control (every link checked, D5) | An AS that can apply fresh policy at each exchange; standard token formats |
| RFC 9396 RAR | Structured `authorization_details` per type; no standard comparison of two details (#5; §2, §6.1) | A defined, conservative subset relation over typed constraints (SPEC §5.3; `constraints.py`) | RAR's open type system and AS integration |
| RFC 9449 DPoP | Per-request PoP JWT over method, URI, time, jti, token hash; body and headers not covered (#6; §4.2-4.3, §11.7) | PoP over the full request incl. tool arguments, rid, ts and chain (SPEC §4.4; `chains/ed25519.py:44-48`). AAT §7 does the same for tool + args (#13), so this is "DPoP-style, extended", not new | Server nonces (RFC 9449 §8), HTTP binding |
| Macaroons | HMAC caveat chains, offline attenuation, third-party caveats; bearer; only the minting service verifies (#9; §II-IV, p.9) | Holder binding/PoP in non-macaroon modes; CapAuth's own macaroon mode reproduces the bearer weakness (E6: A7 captured-fresh-rid, A8 rows allowed) | Third-party caveats/discharges |
| Biscuit | Public-key block chain, Datalog checks, offline attenuation; bearer via `nextSecret` (#10; spec L1, L730, L811) | Holder PoP; typed tool-argument constraints with a subset table | Datalog expressiveness; third-party blocks |
| UCAN | DID-signed delegation, policy predicates on args, signed invocations with nonce, revocation RC (#11) | Structural subset check per hop (UCAN enforces by conjunction at invocation, Invocation L302, r01 spot check 19); fail-closed stale revocation view | Decentralised identifiers; no authorization server needed |
| AgentCap v2 | Per-call Ed25519 JWT capabilities from a policy engine; intent, provenance, budgets, trust containment; AgentDojo + InjecAgent (#12) | Typed argument constraints; per-request PoP and replay defence (absent from AgentCap's text, r01 grep); resource narrowing on delegation (AgentCap keeps a′ = a, r′ = r); alternative hop authenticators; same-traffic multi-condition comparison | Argument provenance, intent, budgets, behavioural containment, standard benchmarks, frontier models (`closest_work_agents.md` §1) |
| CaMeL | Control/data-flow separation (P-LLM/Q-LLM), provenance capabilities on values, Python policies; AgentDojo (#21) | Cryptographic credentials, delegation across agents, PoP, revocation, no agent redesign | Data-flow tracking; blocking exfiltration to allowed recipients (E7 territory) (`closest_work_agents.md` §2) |
| Progent | Deterministic per-call allow/forbid policies over arguments, Z3 narrowing check, LLM-generated policies; AgentDojo, ASB (#22) | Scope never written by the LLM (professor point 5); credentials, delegation, PoP, revocation | Richer policy language (regex, forbid rules), approved expansion path, framework integrations (`closest_work_agents.md` §3) |
| [1] Díaz-Sánchez et al. | Attester-signed chameleon hash of attestation evidence; device proves the trapdoor by collisions; per-flow redemption collision + nonce; single delegation step; IoT firewall (#34) | Multi-hop chains with attenuation per hop; hash-derived anchors; LLM-agent tool boundary; ch-ec instantiation (SPEC §6.4) | Blind-RSA unlinkable tokens; attestation; aggregated (MuSig-style) keys ([1] §4) |

## 7. Professor's suggested novelty directions vs prior work

| Direction (Phase I feedback) | Already in prior work | Already in CapAuth |
|---|---|---|
| Taint-aware arguments | draft-correa-00 §5 taint propagation (#14); AgentCap `bound_params` provenance §3.2 p.4 (#12); CaMeL, FIDES, f-secure, RTBAS labels (#21, #24, #26, #29) | No (`closest_work_agents.md` K18) |
| Macaroon-style offline delegation | Macaroons (#9); CAPMAS (#18) | Yes: macaroon mode (`capauth/chains/macaroon.py`), cost reference only (SPEC §6.5) |
| Proof of possession using DPoP | RFC 9449 (#6); AAT §7 (#13); draft-li, draft-asor (abstracts, #15-#16) | Yes: PoP in ed25519 and chameleon modes (SPEC §4.4) |
| Step-up user confirmation for high-risk calls | draft-correa-00 §6 consent binding (#14); Progent manual approval §8.2 p.10 (#22); IsolateGPT per-interaction user permission (#23); RTBAS user confirmation (abstract, #29) | No (K18) |

## 8. Proposals for the team (not decisions)

All proposals give content, not wording. Any claim sentence in the report is written from scratch by the team (D20).

1. **PROPOSAL (content only; rewrite from scratch, D20).** Claim 1 content, corrected by r05 (review issue 3): an adaptation of [1]'s chameleon-hash delegation to multi-hop agent grant chains; ch-ec was compared with Ed25519 on the same recorded and live traffic, ch-dl on crafted and conformance cases, and macaroons in E3 (cost) and E6 (conformance) only. It gives the same decisions (P3; equal E1/E7 rows), similar cost for ch-ec, about 300-460× for ch-dl, no security advantage (a03 F3), one extra fragility (nonce reuse exposes the key, a03 F4), and rests on an unverified property (new-opening unforgeability for a fixed anchor) until a proof is cited (a02c D14; blocker B4). How to frame it is the team's decision D19.
2. **PROPOSAL.** For claim 2, cite DelegateGuard §5.6 as prior multi-treatment comparison and narrow the wording to what is specific: tool-level scope-string bearer and LLM-judge baselines replayed on the same recorded LLM traffic as credential conditions, with paired tests.
3. **PROPOSAL.** For claim 3, cite DelegateGuard Prop. 1 and the AAT draft's L2763+ statement; present E7 as a per-condition measurement on identical traffic, not as a new notion.
4. **PROPOSAL.** Use AAT -02 (#13) as the standards-form reference design and RFC 8693 §4.1 / RFC 9396 §6.1 for the "what is new vs OAuth" answer (`paper_notes/rfc8693.md` table, a02a).
5. **PROPOSAL.** Update PRD §1.1 wording when the team next edits it (this agent did not edit it): Progent v3 is LLM-generated policies with SMT-checked expansion, not only "a privilege-control DSL"; AgentCap should be cited as v2 (3 Dec 2026); add AAT revision -02 and DelegateGuard's §5.6 comparison.
6. **PROPOSAL.** Read AdM (ePrint 2004/243) and Ateniese et al. 2017 (ePrint 2016/757) through the library before the report's security section is written.

## 9. Remaining uncertainty

- AdM, CHET, Redactable Blockchain, Chen 2004/2009: unread; the security property claim 1 relies on is unverified.
- AgentCap holder binding and replay: not described in v1/v2 text; code not inspected (UNVERIFIED). Hop signer: "Each hop is signed by the delegator" (v2 §3.4 p.5; r05 check).
- 15 matrix rows are abstract-only; Round-2 leads unread; SAGA (NDSS 2026) not checked.
- Result numbers above come from run `results/20261129-1310-e6b0d11` (replay of the pinned test recording; code identical to HEAD per `research_phase2/05_experiments/README.md`); not regenerated by this agent.
