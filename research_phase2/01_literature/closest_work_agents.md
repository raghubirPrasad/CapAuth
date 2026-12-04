> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Closest agent work vs CapAuth (as implemented)

Agent a02b-lit-agents, 4 Dec 2026. CapAuth side: `docs/SPEC.md` v0.4 and code at HEAD 83c58b1. Other side: the versions named below. Verdict labels: **same**, **different**, **CapAuth lacks**, **CapAuth adds**. Each row has evidence for both sides. Per-paper detail is in `paper_notes/`.

Versions compared: AgentCap arXiv 2611.00729 **v2 (3 Dec 2026)**; CaMeL arXiv 2503.18813 **v2**; Progent arXiv 2504.11703 **v3**; IETF **draft-niyikiza-oauth-attenuating-agent-tokens-02** (Internet-Draft, not an RFC). Page numbers are PDF page indices of the files in `papers/`; "L" = line in the draft .txt.

## 0. CapAuth facts used below (all from code or SPEC)

| Id | Fact | Evidence |
|---|---|---|
| K1 | Root scope comes from the per-task YAML policy, never from the model | `capauth/enforcers/c4_capability.py:27-32` calls `policy.scope()` (`capauth/policy.py` `TaskPolicy.scope`); SPEC §4.1 |
| K2 | The model can only *request* a child scope `{tool, res}`; argument bounds are copied from the policy; the library refuses widening | `capauth/agent/delegation.py:7-28`; `capauth/policy.py` `inherit_args`; `capauth/agent/runtime.py:69-84`; `capauth/delegate.py:31-45` |
| K3 | Grant = CBOR map {v, gid, kid, sub, agt{id, alg, pk}, aud, nbf, exp, scope, dmax, par, task}; deterministic CBOR | SPEC §4.3, §6.1; `capauth/issuer.py:20-24` |
| K4 | Broker Eq. 3′ as D1-D11, cheapest first, deny on first failure; any exception -> E_INTERNAL | `capauth/broker/decide.py:68-122`; SPEC §7 |
| K5 | Eq. 4′: scope ⊑, nbf ≥, exp ≤, dmax ≤ parent−1, same sub, same aud, par = parent gid | `capauth/delegate.py:13-16`; SPEC §7 |
| K6 | Six constraint types (any, eq, in, range, prefix with path normalisation, maxlen) and a conservative subset table; soundness property test P1 | SPEC §5.1-5.3; `capauth/constraints.py:8-106`; `tests/property/test_subset.py:13,23` |
| K7 | Ed25519 mode: hop signed by parent holder over the child body (which includes `par`); PoP = holder signature over `enc(Req without pop)` | `capauth/chains/ed25519.py:37-48`; SPEC §6.3 |
| K8 | Chameleon modes (`ch-ec`, `ch-dl`): hop and PoP are AdM openings of a hash-derived anchor | `capauth/chains/chameleon.py:14-31`; SPEC §6.4 |
| K9 | Macaroon mode: HMAC chain, no PoP (cost/holder-binding baseline, E3/E6 only) | `capauth/chains/macaroon.py`; SPEC §6.5 |
| K10 | Replay: fresh 16-byte `rid` + `ts` within 30 s skew; nonce cache 120 s, atomic check-and-insert | `capauth/broker/decide.py:84-85,100-102,122`; `capauth/enforcers/c4_capability.py:21-22` |
| K11 | Revocation: issuer-signed full snapshots; every gid in the chain checked; missing or stale view -> E_REVOCATION_STALE | `capauth/broker/revocation.py:15-42`; `capauth/broker/decide.py:88-93` |
| K12 | Audience on the request and on every grant | `capauth/broker/decide.py:80-82` |
| K13 | alg allowlist, one alg per chain (E_ALG); point validation of keys | `capauth/broker/decide.py:103-115`; `capauth/chains/ed25519.py:29-31` |
| K14 | Root signature verification cached per (issuer key, root body) until the grant expires | `capauth/broker/decide.py:36-52`; SPEC §6.2 |
| K15 | Adapter executes only broker-MACed calls (HMAC, ts, rid); bypass test A11 | `capauth/tools/adapter_app.py:24-61`; SPEC §8 |
| K16 | Limits: request ≤ 64 KiB, chain ≤ 5 links, dmax ≤ 4 in policies | `capauth/grant.py:7-8`; `capauth/policy.py` `Delegation.max_depth le=4` |
| K17 | Denials returned to the model as `DENIED (<reason>)` | `capauth/agent/runtime.py:64-66` |
| K18 | No taint/provenance, no user confirmation, no per-call budget, no intent field: a grep of `capauth/` (excluding the corpus) for taint, provenance, confirm, budget, intent finds only the agent step budget | `capauth/agent/runtime.py:39-51` (step limit) |
| K19 | Evaluation: own Northwind corpus, qwen3:8b via Ollama, open-loop replay of C0, C1, C2, C3, C4:ed25519, C4:ch-ec, plus live runs; residual-risk metric E7 | SPEC §9-§12; `config.yaml` L12, L18 |
| K20 | Baselines in the same harness: C1 LLM judge, C3 OAuth-like scoped bearer (tool:op only, no res/args/PoP) | `capauth/enforcers/c1_judge.py`; `capauth/enforcers/c3_scoped.py:1-33` |

## 1. AgentCap (suresh2026agentcap, v2)

| Dimension | CapAuth | AgentCap | Verdict |
|---|---|---|---|
| Decision outside the model, before the tool | Broker, K4 | Policy engine + gateway, §3 p.3, Fig. 1 p.4 | same |
| Signature scheme | Ed25519 (default mode), K7 | Ed25519-signed JWT, §3.1 p.3 | same (Ed25519); different encoding (CBOR vs JWT) |
| When the credential is issued | Once per task from the policy (K1); each request carries chain + PoP | Per proposed call, after seven checks, §3.2 p.3-4 | different |
| Who sets the scope | Fixed per-task YAML policy, K1 | Deployment-authored policy; model supplies intent from a whitelist, §2 p.3, §3.2 p.4, §4.2 p.7 | same principle (not the LLM); different granularity (task vs per-call+intent) |
| Scope unit | (tool, op, res, typed args), K6 | (action, resource, intent, session, budget), §3.1 p.3 | different |
| Typed argument constraints | eq/in/range/prefix/maxlen with subset relation, K6 | Not described; arguments controlled by provenance only, §3.2 p.4 | **CapAuth adds** |
| Argument provenance (taint) | none, K18 | `bound_params` rejected if supported only by untrusted fields, §3.2 p.4 | **CapAuth lacks** |
| Intent, prerequisites, mutual exclusion | none, K18 | yes, §3.2-3.3 p.3-5 | **CapAuth lacks** |
| Call budget | none (only agent step limit), K18 | budget per token, attenuable, §3.1 p.3 | **CapAuth lacks** |
| Delegation narrowing | Scope ⊑ (tool, op, res, args), time nesting, dmax−1, same sub/aud, par, K5 | a′ = a, r′ = r; only budget, expiry, depth shrink, §3.1 p.3 | different; CapAuth can narrow resource and arguments, AgentCap cannot |
| Depth bound | dmax decremented, chain ≤ 5, K5, K16 | depth strictly decreases; max_depth per delegation rule, §3.4 p.5 | same |
| Session / agent-type binding | none beyond `sub` and per-agent keys | session-bound; from-type/to-type rules, §3.4 p.5 | **CapAuth lacks** |
| Holder proof per request | PoP signature over the whole request, K7 | "presenting-agent identity" checked; no PoP described (paper note) | **CapAuth adds** (unless AgentCap's code does it: UNVERIFIED) |
| Replay protection | rid nonce + ts skew, K10 | not described (budget limits reuse) | **CapAuth adds** (as far as the paper says) |
| Revocation | Signed snapshots; fail closed when stale, K11 | Online check per hop; trust-triggered revoke, §3.4-3.5 p.5-6; stale-state behaviour not stated | same (revocation per hop); **CapAuth adds** explicit fail-closed staleness |
| Verification caching | Root signature cached for grant lifetime, K14 | "never trusts a cached 'was valid' state", §3.4 p.5 | different (CapAuth still re-checks time, revocation, scope every request) |
| Broker-to-tool authentication | HMAC MAC to adapter; bypass test, K15 | Gateway forwards to MCP server; attacker assumed unable to bypass, §2 p.3 | **CapAuth adds** a tested mechanism |
| Alternative hop authenticators | ch-ec, ch-dl (AdM chameleon), macaroon, K8-K9 | Ed25519 only (no chameleon/HMAC in text) | **CapAuth adds** |
| Behavioural containment | none | trust score, sandboxing, §3.5 p.5-6 | **CapAuth lacks** |
| Policy analysis before deployment | none (labeler cross-check only, SPEC §12) | static surface analyzer, §3.7 p.6 | **CapAuth lacks** |
| Benchmarks | Own corpus, open-loop replay + live, K19 | AgentDojo v1.2.2 and InjecAgent, §4.1 p.6 | **CapAuth lacks** standard benchmark |
| Models | qwen3:8b local, K19 | GPT-4o, GPT-5.4, §4.1 p.6 | different |
| Baselines | C0, C1 judge, C2 broad bearer, C3 OAuth-like, K20 | native agent, Progent (GPT-4o), ambient/lifetime-budget baselines in scenarios, §4.1 p.6, §4.4 p.7-8 | different; **CapAuth adds** OAuth-like scoped-bearer and LLM-judge baselines on identical traffic |
| Statistics | Wilson CIs, McNemar, bootstrap, SPEC §12 | single run, point estimates, §4.1 p.6 | **CapAuth adds** |
| Residual risk measured | E7 (A14 in-scope harm), SPEC §12 | residual successes categorized qualitatively, §4.3 p.7 | **CapAuth adds** a metric |
| Overhead | E3/E4 (SPEC §13) | 66.9 µs issue, 79.9 µs verify, 151.4 µs 3-level chain, §4.6 p.8 | comparable measurement exists in both |

## 2. CaMeL (debenedetti2025camel, v2)

| Dimension | CapAuth | CaMeL | Verdict |
|---|---|---|---|
| Goal | Limit tool effects after manipulation (PRD §3 non-goals) | Prevent injected data from changing control/data flow; enforce policies at tool calls (abstract, §3 p.4) | same family, different scope |
| Meaning of "capability" | Signed grant over tool/op/res/args, K3 | Provenance + readers tag on each value, §5.3 p.9 | different |
| Cryptography | Ed25519 / AdM / HMAC, K7-K9 | none (paper note) | **CapAuth adds** |
| Where enforcement runs | Separate broker process, adapter accepts only broker calls, K4, K15 | Inside the CaMeL interpreter before each tool call, §5.4 p.11 | different |
| Agent architecture | Unmodified tool-calling loop, `capauth/agent/runtime.py:39-67` | P-LLM writes Python, Q-LLM parses data, custom interpreter, §5.1 p.7 | different; CapAuth needs no agent redesign |
| Trust in the user prompt | Attacker may control part of the task text (A13); scope comes from a separate policy file, SPEC §2, K1 | User prompt trusted (§3 p.5) | **CapAuth adds** robustness to direct injection in the task text (by construction) |
| Who writes the policy | Per-task YAML (team-authored for the corpus), K1 | Engine-defined Python policies; future user/tool-provider policies, §5.2 p.9 | different |
| Data-flow / provenance tracking | none, K18 | full dependency graph, STRICT/NORMAL modes, §5.4 p.10 | **CapAuth lacks** |
| Exfiltration to an allowed recipient / in-scope harm | Not prevented; measured as E7 (SPEC §2, §12) | Readers-based policies can block flows of private data to non-readers, §5.2 p.8 | **CapAuth lacks** |
| Argument constraints | Typed, declarative, K6 | Arbitrary Python predicates, Fig. 6 p.8 | different (CaMeL more expressive, CapAuth checkable for subset) |
| Delegation across agents | Attenuated chains, K5 | none | **CapAuth adds** |
| PoP, replay, revocation, audience | K7, K10-K12 | none | **CapAuth adds** |
| Benchmark | own corpus, K19 | AgentDojo, 8 models, Tables 2-4 p.33-34 | **CapAuth lacks** standard benchmark |
| Formal model | Eq. 3′/4′ operational spec; no proof (PRD non-goals) | PI-SEC game, Fig. 3 p.5; no full proof either | different |
| Known weaknesses | E7 residual; simulated isolation on one machine (SPEC §6.6) | side channels §7 p.19+, policy burden §9.3 p.24, ~2.8x tokens §6.5 p.18-19 | different |

## 3. Progent (shi2025progent, v3)

| Dimension | CapAuth | Progent | Verdict |
|---|---|---|---|
| Per-call deterministic check, default deny | K4, K6 | Alg. 2 p.6, default fallback | same |
| Policy vocabulary | 6 typed constraints on args and res, K6 | allow/forbid rules, comparisons, in, regex, member access, length, Fig. 2 p.5 | different (Progent richer; CapAuth has no forbid rules or regex) |
| **Who sets the scope** | Fixed per-task policy file; LLM never writes the root scope, K1 | LLM generates the initial policy from the user query and proposes updates, §5 p.6-7 | **different: CapAuth matches the professor's requirement (point 5); Progent does not** |
| Changing authority mid-task | Only by delegation to a worker; child must be ⊑ parent (Eq. 4′), K2, K5; no expansion path | Narrowing auto-applied; expansion needs approver (human or auto), Alg. 3 p.6, §7 p.8 | different; CapAuth lacks any approved-expansion path |
| Subset decision | Conservative structural table (may reject legit narrowing, never accepts widening), K6 | Z3 semantic check A(P′) ⊆ A(P), §4.3 p.6 | different |
| Monotonicity guarantee | Eq. 4′ per hop, enforced by library and broker D5 | "Monotonic confinement" between approved expansions, §6 p.7 | same idea, different object (credential chain vs policy sequence) |
| Credentials / crypto | Signed grants, PoP, K7-K8 | none | **CapAuth adds** |
| Multi-agent | Per-worker keys, attenuated child grants verified by the broker, K2, K5 | One central policy layer or one Progent per sub-agent, §8.3 p.11 | **CapAuth adds** verifiable delegation |
| Revocation, replay, audience | K10-K12 | none | **CapAuth adds** |
| Denial feedback to agent | `DENIED (<reason>)`, K17 | fallback message with reason, §4.1 p.5 | same |
| Human in the loop | none, K18 | manual approval mode reaches 0% ASR, §8.2 p.10 | **CapAuth lacks** |
| Benchmarks | own corpus | AgentDojo 39.9%->1.0% ASR, ASB 70.3%->3.9%, gpt-4o, §8.1 p.8-9 | **CapAuth lacks** standard benchmark |
| Framework integration | own runtime | LangChain, OpenAI Agents SDK, OpenHands, AutoGen, MCP, §8.3 p.10-11 | **CapAuth lacks** |

## 4. IETF draft-niyikiza-oauth-attenuating-agent-tokens-02 (AAT)

| Dimension | CapAuth | AAT -02 | Verdict |
|---|---|---|---|
| Status | Course prototype | Individual Internet-Draft, intended Standards Track, header L1-12 | n/a (do not call it a standard) |
| Signature algorithm | Ed25519, K7 | Ed25519 MUST be supported, L740-745 | same |
| Encoding | Deterministic CBOR (RFC 8949 §4.2.1 via cbor2 canonical), K3 | JWS compact JWT, JCS for values; CBOR left to Appendix D (L3852) | different |
| Who signs a hop | Parent holder key (`agt.pk` of g_{i−1}), K7 | Parent holder key (I1: child iss = thumbprint of parent cnf.jwk), L1419-1430 | same |
| Parent linkage | `par` = parent gid (random 16 B) inside the signed child, K5, K7 | `par_hash` = SHA-256 of parent signing input (I5), L1699-1726 | different mechanism; both stop re-parenting a child under another parent of the same key (CapAuth relies on gid uniqueness) |
| Depth | `dmax` decremented, chain ≤ 5, K5, K16 | del_depth/del_max_depth (I2); implementations MUST accept ≥ 8, L1469-1480 | same concept; different limit (CapAuth chains would interoperate, but CapAuth would reject valid AAT chains of 6-8) |
| Lifetime | nbf ≥, exp ≤ parent, K5 | I3 TTL monotonicity on iat/exp; no nbf claim (grep) | same for exp; CapAuth also nests nbf |
| Capability monotonicity | scope ⊑ via conservative table, K6 | I4 structural subsumption, conservative, L1379-1384, L1530+ | same principle |
| Constraint vocabulary | any, eq, in, range, prefix (normalised path), maxlen, K6 | exact, range (incl. open/closed), one_of, not_one_of, contains, subset, wildcard, all, any; path normalization only as registered extension, L966-972, Table 2 L1059 | different: CapAuth lacks not_one_of/contains/subset/all/any; **CapAuth adds** prefix + maxlen (domain-specific) |
| Resource notion | separate `res` field per call (path/table/key/recipient), SPEC §4.2 | tool identifier + argument map only | different |
| Unknown constraint type | rejected as malformed (`check_constraint` raises for any key other than eq/in/range/prefix/maxlen, `capauth/constraints.py:22-41`), giving E_PARSE (docs/DECISIONS.md item 10) | deny (fail closed), L1126-1131 | same (fail closed) |
| Holder PoP per call | signature over the whole request (call, ts, rid, aud, chain), K7 | PoP JWT over tool + exact args + leaf hash, jti, iat, optional aud/nonce, §7.2 L2077+ | same idea; CapAuth's covers the full request incl. chain |
| Replay | rid nonce cache 120 s, ts skew 30 s, K10 | jti tracking REQUIRED for side-effecting tools; window ≈ 2× clock tolerance, §9.5 L2866+ | same |
| Audience | aud on request and every grant, K12 | aud on every token (optional), checked for every token in the chain, L752-759; aat_aud on PoP, §9.5 | same |
| Algorithm confusion | allowlist, single alg per chain, E_ALG, K13 | explicit allowlist, alg/kty/crv consistency, §9.11 L3046+ | same |
| Subject / principal | `sub` required, equal along the chain, K5 | no `sub` claim by design, L776-790 | different |
| Revocation | signed snapshots, ancestor covers descendants, fail closed on stale view, K11 | **none defined**; short lifetimes; status list for roots suggested, §9.8 L2973-2993 | **CapAuth adds** |
| Root scope origin | per-task policy file, K1 | root issuer (OAuth AS); user-to-root mapping out of scope, L313-316 | different; CapAuth answers the question for its setting, AAT leaves it to profiles (e.g. Mission) |
| Alternative authenticators | ch-ec, ch-dl, macaroon, K8-K9 | none (asymmetric JWS only; Macaroons discussed as prior work, L378-390) | **CapAuth adds** |
| Tool-side enforcement guarantee | adapter rejects non-broker calls, K15 | enforcement point assumed honest; mediation is a deployment concern, §9.1.2 L2722+ | **CapAuth adds** a tested bypass control |
| Interoperability (OAuth RAR, token endpoint, IANA registries) | none | full profile, §3.3, §6, §11 | **CapAuth lacks** |
| Evaluation | E1-E7 (SPEC §12-13) | none; implementations and vectors listed, Appendix E | **CapAuth adds** empirical evaluation |
| Data exfiltration within authorized args | not prevented (E7) | explicitly not mitigated, L2763+ | same limitation |

## 5. What this means for the claims (proposals for the team, not decisions)

1. **PRD §2.1 claim 1 (chameleon-hash delegation) still stands within this search.** None of the 14 papers (15 PDFs, AgentCap v1 and v2) or the two IETF drafts downloaded mention chameleon hashes or trapdoor delegation (case-insensitive grep for "chameleon" and "trapdoor" over the full extracted text of every file, including those only partly read: the only hits are a reasoning paper named "Chameleon" cited by AgentDojo and CaMeL). The search was bounded to the papers named in the brief plus those found from them; it is not exhaustive (see worklog).
2. **"Signed, attenuable, depth-bounded agent tokens with argument constraints and PoP" is fully covered by prior work** (AAT draft -02 has every element; AgentCap has signed chains; draft-li and draft-asor add DPoP-bound chains). The report should not present the Ed25519 mode or Eq. 4′ as new. This agrees with PRD §1.1 and §2.1 "Not claimed".
3. **Professor point 5 (who sets the scope)**: CapAuth's answer (fixed per-task policy file; LLM limited to requesting narrower child scopes) is stricter than Progent and Conseca (LLM-written policies) and in line with AgentCap, DelegateGuard (trusted adapter) and the South et al. position paper (structured, user-approved scopes). Suggest the report states this contrast explicitly with these citations. CapAuth does not implement the "user reviews the policy" step; corpus policies are authored by the team.
4. **Professor point 6 (what is new vs OAuth/RFC 8693)**: the AAT draft §1.1 (L317-330) gives the standards-side answer: RFC 8693 needs the AS per hop and its `act` claim is informational; offline holder-derived attenuation is the difference. CapAuth's C3 baseline (`c3_scoped.py`) is the empirical version of "OAuth scoped bearer without resource/argument/PoP checks". Coordinate with the standards agent so RFC 8693 is described from the RFC itself.
5. **Professor's novelty directions**: "taint-aware arguments" and "step-up confirmation" are now concretely specified in draft-correa-agent-capability-binding-00 (§5, §6) and AgentCap (`bound_params`, §3.2). If the team adds either, it would be an implementation of prior designs, not new. "Macaroon-style offline delegation" and "DPoP-style PoP" already exist in CapAuth (K7, K9).
6. **Benchmark gap (professor point 7)**: AgentCap, CaMeL, Progent all report AgentDojo; AgentCap and f-secure/ACE use InjecAgent. CapAuth has neither (K19). InjecAgent's single-step design fits CapAuth's open-loop replay better than AgentDojo (see `paper_notes/zhan2024injecagent.md`), but would separate C3 from C4 poorly. Decision for the team; see human decisions in the worklog.
7. **Citation hygiene**: AgentCap changed numbers between v1 and v2 one day before this note (v2 3 Dec 2026). Cite "v2" explicitly. Progent v3 differs from earlier versions (SMT-based expansion control). CaMeL states that capabilities for agents had not been considered before (p.23); the report should not echo any such priority claim.
