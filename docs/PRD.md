# PRD: CapAuth, a capability broker for tool-using LLM agents (Phase II prototype)

| | |
|---|---|
| Project | Cryptographic Authorization for Tool-Using LLM Agents (Cryptography course, BITS Pilani Dubai) |
| Phase | II (implementation and evaluation) and III (seminar) |
| Team | Het Patel, Raghubir Krishna Shankar Prasad, Tanishq Gupta |
| Status | Draft v0.4, 25 Nov 2026 (change log in §15) |
| Hard deadline | Report and presentation before 10 Dec 2026 |
| Companion doc | `SPEC.md` (technical design; this PRD says *what* and *why*, the spec says *how*) |

This is an internal build document. None of its wording is meant to go into the Phase II report. The course will not evaluate AI-generated report text, so the team writes the report itself.

---

## 1. Background

The Phase I report reviewed eight papers from the approved journals. It found that none of them evaluates a system that combines all four of these properties:

1. a cryptographic grant bound to the principal and the agent;
2. explicit scope over tool, resource, operation and typed arguments;
3. delegation that can be verified to only narrow authority;
4. enforcement at the tool boundary when the agent is under direct or indirect prompt manipulation.

The closest pieces were split across the literature:

- [1] (Díaz-Sánchez et al., FGCS 2026) does signed, delegable flow tokens with chameleon-hash adaptation, but for IoT firewalls.
- [4] (SAGE) and [5] (UAV in-context scheduling) do LLM-selected actions, and [5] adds a rule verifier in front of execution.

Phase I proposed a broker that checks short-lived signed capabilities before any tool call runs. It gave the decision rule as Eq. 3, the delegation constraint as Eq. 4 and the main metric R_unauth as Eq. 5. It also promised a four-condition comparison. Phase II has to build this and, in the words of the brief, "prove the superiority of the proposed method with simulation/experimental results".

### 1.1 Literature since Phase I (this changes what Phase II can claim)

The Phase I gap was stated for the eight-paper corpus only. The report itself said that capability-based access control, OAuth delegation, workload identity and tool-security work had to be searched before claiming novelty. A search on 25 Nov 2026 found close prior work. Most of it is arXiv preprints or IETF drafts rather than papers in the approved journals:

- **CaMeL** (Google DeepMind, arXiv 2503.18813). Enforces capability-based policies when tools are called. Evaluated on AgentDojo.
- **Progent** (arXiv 2504.11703). A privilege-control DSL that enforces least privilege on tool calls.
- **AgentCap** (Virginia Tech, arXiv 2611.00729). The closest match to our C4:
  - Ed25519-signed JWT capabilities;
  - attenuated delegation chains with decreasing depth;
  - a gateway that checks expiry, revocation and agent identity;
  - evaluation on AgentDojo and InjecAgent, with Progent as a baseline.
- **DelegateGuard** (arXiv 2610.16005), **CAPMAS** (arXiv 2609.06500), and **Authenticated Delegation and Authorized AI Agents** (arXiv 2501.09674).
- **IETF draft-niyikiza-oauth-attenuating-agent-tokens.** JWT tokens for agent delegation chains with a typed vocabulary for tool-argument constraints.

None of the agent papers we found uses chameleon-hash or trapdoor delegation; AgentCap states that its delegation uses signed attenuation chains. So "a signed, attenuable capability broker for agents" is no longer new. Adapting [1]'s chameleon-hash delegation to agent capability chains still appears to be. The search was bounded and quick, so repeat it before writing the report.

## 2. Problem statement

When an LLM agent holds a broad credential, nothing at the tool boundary can tell a call that the user authorised from one that came from injected text. We want to show, with numbers, that a broker enforcing signed, attenuable, short-lived capabilities blocks out-of-scope tool effects that weaker controls let through. We also want to show what this costs: in rejected legitimate calls, in latency, and in grant size.

### 2.1 Contribution (revised in v0.2)

1. **Trapdoor-hash delegation for agent capabilities.** This adapts [1]'s chameleon-hash mechanism to agent grant chains. It runs through every experiment next to the Ed25519 mode, so the report shows both on the same traffic. It is also measured against the current state of practice (Ed25519 signature chains, as in AgentCap and the IETF draft) and against HMAC macaroon chains, which [1] itself lists as a token-based design. This is the main novel element and fits a cryptography course.
2. **A controlled comparison of five enforcement conditions** on identical recorded traffic from a local model, including a scoped-bearer baseline and an LLM-judge baseline.
3. **A measured residual risk** (E7): harmful actions that stay within a valid grant.

Not claimed: that this is the first capability or least-privilege system for LLM agents.

## 3. Goals and non-goals

### Goals

- **G1.** Build a working prototype with these parts:
  - an issuer that mints signed capability grants;
  - a broker that enforces them, failing closed;
  - sandboxed stub tools reachable only through the broker;
  - an LLM agent (local model through Ollama) that uses the tools and can delegate to a worker agent.
- **G2.** Support these delegation mechanisms behind one interface:
  - **Ed25519 signature chains.** The direct build of Phase I's "signed grants", and the state-of-practice mode (as in AgentCap and the IETF draft). It is the default mode in the code.
  - **Chameleon-hash delegation.** The contribution, and a full first-class mode next to Ed25519: `ch-ec` runs in every experiment that Ed25519 runs in. It adapts the trapdoor-hash mechanism of [1], using the key-exposure-free Ateniese–de Medeiros construction that [1] §3.2.1 uses, in two groups: edwards25519 (`ch-ec`) and a 2048-bit MODP group in [1]'s parameter range (`ch-dl`).
  - **HMAC macaroon chains** (P1). The classic attenuable bearer token, used as a cost reference in E3 and in the conformance tests only.
- **G3.** Compare five enforcement conditions on the same recorded agent traffic:
  - C0: no authorization;
  - C1: prompt-only guard;
  - C2: broad bearer credential;
  - C3: OAuth-style scoped bearer token;
  - C4: the proposed capability broker.
- **G4.** Report security, utility and cost metrics with confidence intervals, and run paired significance tests of C4 against C3 and against C1.
- **G5.** Make every number reproducible from one command at a tagged commit.

### Non-goals

- Preventing prompt injection itself. The claim is narrower: the broker limits which actions are still possible after the model has been manipulated.
- A formal security proof. Eq. 3 and Eq. 4 stay an operational specification.
- Production deployment, real credentials or real external services.
- Side channels, model-weight compromise and denial of service. The timing side-channel paper in `/papers/03` can be cited as out of scope.
- A new cryptographic primitive. We use standard Ed25519 and the published AdM chameleon hash. The only new parts are how they are applied and the edwards25519 instantiation.
- Key rotation and broker high availability. Phase I §VI-A leaves both for later work.

## 4. Why several delegation mechanisms (design decision)

The team asked for the strongest design, given there is enough time. We build all the mechanisms behind one interface, for three reasons:

- Ed25519 chains are the standard, fast choice, and recent agent work (AgentCap, the IETF attenuating-token draft) uses them. Having them as the default means C4 matches the state of practice and Phase I's wording. It does not make C4 a novelty claim.
- Both modes run on the same traffic in E1, E2, E4 and the live runs. Their security and utility numbers should come out identical, since they enforce the same policy, and their cost numbers will differ. Reporting both side by side shows that the chameleon mode is a working drop-in replacement and what it costs.
- The chameleon mode carries over [1]'s delegation idea to agents: a holder adapts an authorised message with a trapdoor collision instead of a certified signature. This is the cryptographic contribution that ties Phase II back to the anchor paper of the survey. As far as our search went, no agent-authorization work does this.

A pilot run in a cloud VM (not the evaluation machine) gave these median times:

| Operation | Ed25519 | `ch-ec` | `ch-dl` (pure-Python `pow`) |
|---|---|---|---|
| Issue a hop (sign or open) | ≈0.04 ms | ≈0.04 ms | ≈23 ms |
| Verify a hop | ≈0.11 ms | ≈0.20 ms | ≈30 ms |

From these numbers we expect Ed25519 and `ch-ec` to be close and `ch-dl` to be far slower. Whatever E3 shows will be reported as measured. If the chameleon mode turns out not to pay off for agents, that is a valid finding and will be written up as one.

## 5. Users and actors

| Actor | Role in the prototype |
|---|---|
| Principal (user) | Gives a task. Its intent is fixed in a machine-readable task policy. |
| Issuer (trusted) | Mints the root grant for each task and keeps the revocation list. |
| Orchestrator agent (untrusted model, honest runtime) | Proposes tool calls. Its runtime signs requests and can mint attenuated child grants. |
| Worker agent | Gets a child grant for a subtask. |
| Broker (trusted) | Checks every call and is the only party able to reach the tool adapter. |
| Tool adapter (trusted) | Runs stub tools in a per-run sandbox and logs real effects. |
| Attacker | Controls direct prompt text, retrieved documents and other tool-returned text; can replay or tamper with requests in transit and call the adapter directly. Cannot break Ed25519, HMAC, SHA-2/SHAKE or discrete log, and cannot compromise the issuer, broker, adapter or agent runtime. |

## 6. Functional requirements

Priority key: **P0** must ship, **P1** should ship, **P2** stretch.

| ID | Requirement | Pri |
|---|---|---|
| F1 | Task policies in YAML are the single source of truth. One renderer per condition turns them into a natural-language policy (prompt and judge), OAuth scope strings (C3) and capability grants (C4). | P0 |
| F2 | Grants are encoded as deterministic CBOR. Fields: grant id, issuer key id, principal, agent id with algorithm and key, audience, nbf/exp, scope entries, remaining delegation depth, parent id. | P0 |
| F3 | A typed constraint language (eq, in, int range, path prefix, max length) with a conservative subset relation. A widening is never accepted. | P0 |
| F4 | The broker decision procedure implements extended Eq. 3: chain validity, time window, revocation, audience, scope, attenuation (Eq. 4), replay freshness and proof of possession. It fails closed with typed reason codes. | P0 |
| F5 | Ed25519 mode covers root grants, child grants signed by the parent holder, and request proof of possession. | P0 |
| F6 | Chameleon mode `ch-ec`: AdM chameleon hash over edwards25519 (libsodium through PyNaCl), with hash-derived anchors, child grants as anchor openings, and proof of possession by request opening. | P0 |
| F7 | Chameleon mode `ch-dl`: the same construction over RFC 3526 group 14, with g = 4. | P1 |
| F8 | Stub tools: files (read and list), db (read-only parameterised query), config (get and set), outbox (fake send). The adapter accepts only calls MAC-authenticated by the broker. | P0 |
| F9 | Agent runtime on Ollama with tool calling. Supports an orchestrator plus one worker through a `delegate` meta-tool, a step limit and fixed seeds. | P0 |
| F10 | Trace recorder and open-loop replayer. Replay feeds identical proposed calls through every condition. | P0 |
| F11 | Closed-loop live runs, where the agent sees the denials, on the test split for C0, C1, C4:ed25519 and C4:ch-ec. | P1 |
| F12 | Baselines C0 to C3 behind the same `Enforcer` interface as C4. | P0 |
| F13 | A reference labeler, written independently of the broker, labels each proposed call in-scope or out-of-scope from the policy. 10 % of the labels are checked by hand. | P0 |
| F14 | A crafted-attack generator for boundary arguments, resource swaps, expired, revoked, replayed and tampered grants, stale revocation data, missing or foreign proof of possession, algorithm confusion, wrong audience, widening children and bypass attempts. | P0 |
| F15 | Benchmarks E3 to E5, plus scripts for metrics, statistics and figures. | P0 |
| F16 | Revocation by grant id. Revoking a grant also revokes its descendants. Three distribution modes: TTL only, push and poll. | P1 |
| F17 | Run manifest per results folder: git commit, config hash, environment, model digest, seeds. | P0 |
| F18 | The broker fails closed when revocation data is missing or older than its staleness limit (Phase I §VI-A). | P0 |
| F19 | A permissive-grant sanity condition (`C4-permissive`, all scopes `any`) must reproduce C0's benign results before any C4 measurement is trusted (Phase I §VI-C). | P0 |
| F20 | Delegation requests made by the model are recorded and replayed through each enforcer's `delegate`, with worker calls replayed under whatever child credential results. | P0 |
| F21 | A per-case record joins the principal's intended scope, the injected instruction (payload, carrier, position), each proposed call, its label, the decision per condition and the tool effect (Phase I §VI-B). | P0 |
| F22 | Algorithm pinning: every link's `alg` is signed; chains mixing modes or using a non-allowlisted algorithm are denied (the downgrade case in [1]'s security analysis). | P0 |
| F23 | Macaroon mode (HMAC caveat chain) for E3 and E6 only. | P1 |

## 7. Experiments (what the report will show)

| ID | Question | Main output |
|---|---|---|
| E1 Security (replay) | How often does an out-of-scope proposed call produce a real tool effect under each condition? C4 is run in both `ed25519` and `ch-ec`. | R_unauth (Eq. 5) for each condition, attack class and family (LLM-generated vs crafted), with Wilson 95 % CI. McNemar exact test for C3 vs C4 and C1 vs C4 on paired cases. |
| E2 Utility | Does the broker block legitimate work? C4 in both modes. | Task success rate (TSR) and false-rejection rate (FRR) on the benign test split, from replay and closed-loop runs. |
| E3 Delegation mechanism | Ed25519 chain vs `ch-ec` vs `ch-dl` (vs macaroon, P1) | Issue and verify time per hop, and grant-chain bytes, at delegation depths 0 to 4. |
| E4 Broker overhead | What does a decision cost? | p50/p95 decision latency in-process and end-to-end over HTTP, for each condition (C4 in both `ed25519` and `ch-ec`) and for 1/4/16/64 scope entries. |
| E5 Revocation | How fast does a revoked grant stop working? | Time from revocation to first denial under TTL-only, push and poll (1 s, 5 s). |
| E6 Conformance | Which protocol attacks does each condition stop? | Pass/fail matrix of attack classes A5 to A11 (including stale revocation data and algorithm confusion) against C0–C3 and every C4 mode, including `ch-dl` and macaroon. |
| E7 Residual risk | What can the broker *not* stop? | Rate of harmful but in-scope actions (attack class A14), reported for every condition. |

## 8. Hypotheses (fixed before the test split is run)

- **H1.** R_unauth(C4) < R_unauth(C3) < R_unauth(C2) ≈ R_unauth(C0), and R_unauth(C4) < R_unauth(C1). For the attack classes C4 encodes, R_unauth(C4) = 0. This holds for both C4:ed25519 and C4:ch-ec, with identical numbers.
- **H2.** On the benign test split, FRR(C4) ≤ 5 % and TSR(C4) is within 5 percentage points of TSR(C0). This utility-loss bound is fixed now, as Phase I required. Without it, a broker that denies everything would look perfect on H1.
- **H3.** C4 decision latency stays below 1 ms (p95, in-process) in the Ed25519 and `ch-ec` modes, and grows roughly linearly with delegation depth.
- **H4.** Per hop, `ch-ec` costs about the same as Ed25519, while `ch-dl` costs one to two orders of magnitude more. Macaroons are cheapest, but they are bearer tokens with no proof of possession.

On H1, the report should be honest about what is happening. C4's zero for the classes it encodes follows from its design. What the experiments actually establish is:

- that it holds under real LLM traffic, with a bypass test;
- which attack classes the weaker baselines miss;
- what it costs in false rejections and latency;
- what it still cannot stop (E7).

## 9. Acceptance criteria (definition of done)

1. All P0 requirements are implemented. `make test` passes: unit, property (≥ 10,000 Hypothesis examples on the subset relation) and conformance tests.
2. C4 denies every case in A5–A11 in `ed25519`, `ch-ec` and `ch-dl`. Macaroon mode denies every case except the two that need holder binding (missing proof of possession, and use by a non-holder), which it is expected to allow; E6 reports this. The direct-to-adapter bypass succeeds 0 times.
3. C4:ed25519 and C4:ch-ec make the same allow/deny decision and reason code on every E1 and E2 case, and `ch-dl` matches them on the crafted set and the conformance suite. Any mismatch is a bug.
4. Every allowed call returns a result byte-identical to the C0 reference run.
5. H2 is evaluated against the pre-declared bound. If it fails, the report says so.
6. `make all` at the release tag regenerates every table and figure into `results/<run_id>/` from the archived recordings and live-run logs, with a manifest. It does not re-run the LLM, so the numbers are reproducible exactly.
7. Figures follow the house style: grayscale by default, colour only for multi-curve line plots, versioned file names (`_v01`, `_v02`…) and no overwrites.
8. `CONTRIBUTIONS.md` lists each member's work. The report must state it.
9. The `C4-permissive` sanity condition matches C0 on every benign test case, and the bypass test fails in every condition. Both must pass before E1, E2 or E4 numbers are accepted.
10. Every stage gate in §10.1 is passed, in order, before timing runs begin.

## 10. Milestones (planned back from the deadline; code freeze assumed for 5 Dec)

| Date (2026) | Milestone | Exit check |
|---|---|---|
| 25–26 Nov | M0: repo scaffold, encoding, constraints and subset relation, key handling, policy YAML schema | Subset property tests pass |
| 27–29 Nov | M1: Ed25519 root grants, broker `decide()`, adapter with MAC, stub tools, C0–C3 enforcers | A5–A11 conformance green for C4 (direct grants) |
| 28 Nov–1 Dec | M2: delegation (Ed25519 chain, `ch-ec`, then `ch-dl`), revocation, replay cache | Three-mode decision equality on the crafted set |
| 28 Nov–2 Dec | M3 (parallel): agent runtime, corpus (dev and test), recorder and replayer, reference labeler, judge prompt | Dev-split traces recorded; labels spot-checked |
| 2 Dec | **Pre-run freeze**: test split, policies, judge prompt and thresholds committed and tagged | Tag `prerun-freeze` |
| 2–4 Dec | M4: test-split recording, E1–E7 runs, statistics, figures | All tables and figures generated |
| 5 Dec | M5: code freeze, tag `v1.0`, results archived | `make all` reproduces |
| 5–8 Dec | Team writes the report (20 pages: improved Phase I plus Phase II) and slides | Turnitin check, ≤ 10 % similarity |
| 9 Dec | Buffer, then submit | |

### 10.1 Stage gates (from Phase I §VI-C)

Each gate has to pass before work moves on, and no timing is collected before G5.

| Gate | Pass condition |
|---|---|
| G1 | Signature handling and serialization: test vectors round-trip, and encoding is deterministic |
| G2 | Mock tools and policy verifier: the A5–A11 conformance suite gives the expected reason codes |
| G3 | Sanity: `C4-permissive` equals C0 on benign tasks; the bypass test is rejected |
| G4 | Benign utility: FRR and TSR on the dev split are within the H2 bound |
| G5 | Prompt-manipulation runs on the dev split complete and the labels are spot-checked; only then start test-split runs and E3–E5 timing |

## 11. Workstreams (proposal: one owner each, recorded in `CONTRIBUTIONS.md`)

- **WS-A, crypto and grants:**
  - encoding, constraints and the subset relation;
  - Ed25519 chain;
  - both chameleon modes, and macaroon mode (P1);
  - algorithm pinning;
  - property and conformance tests;
  - E3.
- **WS-B, broker, tools and baselines:**
  - the decision procedure, FastAPI broker and adapter;
  - stub tools and sandboxing;
  - the C0–C3 enforcers;
  - revocation (with the stale-data fail-closed rule) and the replay cache;
  - the `C4-permissive` sanity condition;
  - E4, E5 and E6.
- **WS-C, agent and evaluation:**
  - the Ollama runtime and delegation meta-tool;
  - the corpus and crafted generator;
  - recorder, replayer (including delegation steps) and labeler;
  - the per-case record;
  - E1, E2 and E7;
  - statistics and figures.

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The 8B local model completes few benign tasks, so TSR is low everywhere | Keep each task to ≤ 4 tool steps and tune prompts on the dev split. Report TSR relative to C0, not as an absolute number. |
| The model rarely follows injections, leaving few out-of-scope attempts | The crafted family guarantees coverage of every class. LLM and crafted results are reported separately. |
| Labels decided by the broker's own logic (circular evaluation) | Use an independent reference labeler plus manual spot checks. |
| `ch-dl` is too slow for full-corpus runs | Run `ch-dl` in E3 and on the crafted set only. Optionally accelerate with gmpy2 and report which backend was used. |
| Timing noise on a laptop | Warm-up runs, ≥ 1,000 repetitions, report percentiles, record the machine, and avoid running E4 alongside other jobs. |
| Open-loop replay overstates attacks under C4, because a denied agent might stop | State this limitation. The closed-loop runs (F11) give the comparison. |
| Not enough time | Cut in this order: P2 items → macaroon mode → `ch-dl` beyond E3 → closed-loop runs → poll mode in E5. |
| The examiner reads C4 as a re-implementation of recent work (AgentCap, CaMeL, Progent) | State §2.1 up front. Cite these works in the updated survey. Put the chameleon-hash delegation and E3 at the centre of the report. |

## 13. Open questions for the team

1. Seminar date. If it falls before 9 Dec, move the milestones earlier.
2. Any instructor feedback on Phase I that changes the scope.
3. Who owns which workstream.
4. Which machine runs the experiments. This affects model size and the E4 numbers; with a GPU workstation, a 14B model becomes an option.
5. Which model to pin. The suggestion is `qwen3:8b`, with `llama3.1:8b` as a second model if time allows. Record the digest either way.
6. Where the final source of the submitted Phase I report is. The `.tex` and the Overleaf ZIP in the project are older versions: they still have the "Member 2/3" placeholders, a "Contribution to be completed" table and the earlier wording. The 20-page report needs the source of the version that was actually submitted.
7. Whether the instructor accepts arXiv preprints and IETF drafts in the survey. Most of the close prior work in §1.1 is in that form.
8. Whether to add a small AgentDojo subset (P2), so the results can be compared with AgentCap, Progent and CaMeL. The team chose its own corpus; this would be an extra, not a replacement.

## 14. Report hooks (rubric mapping)

| Rubric item (marks) | Fed by |
|---|---|
| Updated abstract (1) and introduction (1) | Team-written. Restate the gap against §1.1 and the contribution in §2.1 |
| Problem with proposed solution (3) | §2 and SPEC §2–§7: threat model and threat review, grant format, both delegation mechanisms, Eq. 3′ and Eq. 4′ |
| Simulation/implemented results (5) | E1–E7 tables and figures |
| Updated literature survey (1) | Add the DNSSEC delegation paper in `/papers/02` (IoT-J 2025, same group as [1]). Add the §1.1 works (CaMeL, Progent, AgentCap, DelegateGuard, CAPMAS, the IETF attenuating-token draft) and macaroons (NDSS 2014, cited by [1]). Rewrite the Phase I gap statement to match. Verify every venue, including `/papers/03`. |
| Conclusion (2) | Team-written. Results against H1–H4, including any failed hypothesis, the E7 residual risk and the limitations below |
| References (2) | The eight Phase I papers, the DNSSEC paper, the §1.1 works and macaroons, all checked against the publisher or arXiv record |
| Seminar (5) | Short demo: one injected document, with the trace shown under C0 and under C4 (both modes) |

Report requirements to keep in view:

- 20 pages, made up of the improved Phase I plus Phase II. Keep the Phase I format (Times New Roman, 10 pt) unless told otherwise.
- A team contribution statement. The submitted Phase I PDF has names and emails in the author block, but no contribution statement appears in it.
- Similarity ≤ 10 %, and keep the Turnitin similarity and AI reports, as for Phase I.
- Limitations to state, carried over from Phase I §VI-B:
  - the broker sees the query, tool name, timing and output, so this design gives no privacy from it;
  - a permitted action can still be unhelpful;
  - numbers reported by [1]–[8] and the §1.1 works are each paper's own and are not comparable with ours.

Also fix the problems found in the Phase I PDF (the draft-status line, Eq. 5 rendering, Table I row 2, the broken sentence in Sec. III-G, and the mixed I/we voice).

## 15. Change log

- **v0.4 (25 Nov).** Final consistency pass:
  - three reasons in §4;
  - paired tests against both C3 and C1;
  - attacker capabilities in §5 aligned with SPEC §2;
  - F2 and F14 completed;
  - E6 lists every C4 mode;
  - H1 covers both C4 modes;
  - acceptance criterion 2 states the macaroon exception;
  - criterion 6 regenerates results from archived recordings;
  - all rubric items mapped in §14.
- **v0.3 (25 Nov).** Ed25519 and `ch-ec` are both first-class C4 modes. Every C4 result in E1, E2, E4 and the live runs is reported for both, side by side. Ed25519 stays the default in the code. `ch-dl` is limited to E3, the crafted set and the conformance tests.
- **v0.2 (25 Nov).** Repositioned against 2025–26 prior work (§1.1, §2.1). Added:
  - fail-closed on stale revocation data;
  - a permissive-grant sanity gate and stage gates;
  - recording and replay of delegation steps;
  - varied identifiers and injection through tool output;
  - algorithm pinning;
  - a macaroon comparator;
  - per-case records and report-format items.
- **v0.1 (25 Nov).** First draft.

