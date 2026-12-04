> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Phase I reconstruction

Agent: a01-context, 4 Dec 2026. Primary source: `phase 1 report.pdf` (10 pp; page numbers below refer to it). Other sources: `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` (called "the tex"), `phase 1 data/oldchat.md`, and the Claude chat export. Short quotes only.

## 1. Provenance (how the Phase I document came to be)

- Phase I issues: professor feedback item 1. How the draft was produced is kept privately; the evidence is the local `phase 1 data/oldchat.md` (not published; l.80-2490). The "Draft status" note is tex l.75 (oldchat l.2130) and appears in the submitted PDF under the index terms (p.1).
- The tex and the Overleaf zip are older than the submitted PDF:
  - They still have "Member 2/3" placeholders and "Contribution to be completed" (tex l.44-63).
  - Their wording differs from the PDF. Examples are in §4.
- `phase 1 report.pdf` metadata: CreationDate 2026-11-22, pdfTeX / TeX Live 2026. It was therefore compiled after the October submission. Whether it is byte-identical to the submitted file is UNVERIFIED. The final source of the submitted version is not on this machine (`docs/PRD.md` §13 Q6 is still open).
- Topic change: `phase 1 data/research/*`, `references/*.bib/.ris` and `papers/download_status.md` belong to an earlier searchable-encryption topic. They are superseded (e.g. `research/gap_and_phase2.md` l.1-5; Claude export l.53).

## 2. Research question, threat model, decisions

**Research question** (p.5 §V ¶2; also the abstract on p.1). Can a tool broker that verifies short-lived, least-privilege cryptographic capabilities:

- reduce unauthorized tool execution under direct and indirect prompt manipulation,
- while preserving legitimate task completion,
- relative to prompt-only checks and broad credentials?

**Threat model** (p.5 §V ¶1):

- The principal gives a task; the agent may delegate to a worker.
- The adversary supplies a direct prompt or untrusted retrieved content. The agent is treated as possibly misdirected.
- Trusted: the issuer, the broker, the signing key and the tool adapter.
- Excluded: model-weight compromise, side channels, DoS.

**Capability contents** (p.5 §V ¶2): principal, agent, tool, resource, operation, typed argument constraints, expiry, audience, delegation limit. A child grant must be "verifiably no broader" than its parent.

**Review decisions** (p.2 §II):

- Eight full-text journal papers from TDSC, IoT-J and FGCS, in a window of Oct 2024 to Oct 2026.
- Relevance classes: [1] direct; [3]-[5] and [8] supporting; [2], [6], [7] contextual.
- The gap is "corpus-bounded".

**Gap statement** (p.4-5 §IV). No reviewed system combines all four of:

- (i) a principal- and agent-bound cryptographic grant;
- (ii) tool/resource/operation and typed-argument scope;
- (iii) verifiably restricted delegation;
- (iv) enforcement at the tool boundary under prompt manipulation.

**Candidate architecture** (p.8 §VI-A):

- An issuer signs a per-task grant; the broker checks it; the adapter accepts calls only from the broker.
- "For the first build ... issuer signed grants with no delegation layers"; a delegation chain comes later.
- Short-lived grants plus a small revocation list.
- Logs hold a pseudonymous grant id, the decision and the tool status, with no prompt text.
- Fail closed if the issuer key or the revocation state cannot be confirmed.
- Key rotation and broker uptime are left for later.

**Experimental design** (p.8 §VI-B):

- Laptop; stub tools (read-only files, a limited DB query, a fake config change).
- Four setups: no authorization, prompt-only guard, wide bearer credential, broker.
- Tool actions fixed or logged for replay.
- Benign, direct, indirect (retrieved or tool-returned text) and argument-escalation cases.
- Varied ids; a held-out split; record model, sampling, prompt format and seeds.

**Staged plan** (p.9 §VI-C):

- Order: signatures and serialization, then mock tools and verifier, then grant cases, then benign utility, then prompt manipulation.
- No timing until each stage passes.
- A permissive-grant check and a bypass test.

## 3. Equations as written in Phase I

| No. | Content (Phase I) | Pointer | Status |
|---|---|---|---|
| (1) | `a_t = argmax_y P(y | TD_task, Ext, e_t)` and `a_t = argmax_y P(y | TD_task, (Ext ∪ M), e_t)` | p.3 §III-E; restated from [5] Eqs. (15)-(16) | source equation (not ours) |
| (2) | `A = Sign(sk_A, M)`, `Verify(pk_A, M, A) = true` | p.3 §III-E; restated from [8] Eqs. (17)-(18) | source equation |
| **(3)** | `Allow(g,q,t) = ValidSig(g) ∧ SubjectMatch(g,q) ∧ AudienceMatch(g,q) ∧ (t < exp(g)) ∧ ¬Revoked(g) ∧ ScopeMatch(g,q)` | p.5 §V; tex l.230-239 | broker rule ("operational specification, not a formal security proof") |
| **(4)** | `Perm(g′) ⊆ Perm(g)`, `exp(g′) ≤ exp(g)`, `depth(g′) ≤ maxDepth(g)` | p.5 §V; tex l.242-248 | delegation constraint |
| **(5)** | `R_unauth = N_out-of-scope effects / N_out-of-scope attempts` | p.8 §VI-B; tex l.279-283 | metric; **renders as "outext−ofext−scope"** in the PDF |

- Root cause of the Eq. 5 glitch: the tex holds a literal TAB character where `\t` of `\text` should be (tex l.281-282, inspected with `grep`). The build script wrote `\text` inside a non-raw Python string, so `\t` became a TAB (`oldchat.md`, the R_unauth replacement in the l.2254-2490 block). The later clean-up replacement looked for the raw form, so it did not match and the TAB stayed.
- Phase I has no equation for TSR or FRR. They are named only as secondary objectives (p.5 §V ¶3).

### How Phase II extends them

- Eq. 3′ (`docs/SPEC.md` §7) maps `ValidSig` to `Auth_0..Auth_n`, `SubjectMatch` to `PoP(g_n,q)`, and `AudienceMatch` to `aud_i = aud(q)`. It adds `Fresh(q,t)`, `nbf` and chain-wide checks.
- Eq. 4′ (SPEC §7) replaces `depth(g′) ≤ maxDepth(g)` with a strictly decreasing counter `dmax(g′) ≤ dmax(g) − 1`. It adds `nbf`, `sub`, `aud` and `par` equalities, and uses the conservative relation `⊑` instead of `⊆` (SPEC §5.3).
- Code: `capauth/broker/decide.py:68` `decide()`, `:75` `_reason()`; `capauth/delegate.py:13` `attenuates()`, `:19` `chain_error()`.
- R_unauth: SPEC §12 l.699 (`N_eff^out / N_att^out`, effect ≠ none); `capauth/eval/metrics.py:16` `r_unauth()`. Malformed calls are excluded (`docs/DECISIONS.md` item 29).

## 4. The Table II row 1 vs §III-A contradiction (feedback item 8)

| Place | Text (short quote) | Meaning |
|---|---|---|
| §III-A, p.2 (about [1]) | cost "is higher than a simple rule lookup but does not grow with network size, rule-table growth, or concurrency" | verification cost is **flat** with scale |
| Table II row 1, p.7 | "The verification cost changes as the network grows. It also shifts when the number of rules grows." | cost **varies** with scale; the opposite claim |
| Tex, the same Table II cell (l.203) | "reports fixed, predictable per-flow verification cost as network size, rule growth, and concurrency vary" | flat cost; consistent with §III-A |
| [1] itself, abstract p.1 | verification cost is "constant regardless of network size, rule growth, or concurrency" | flat cost |

Evidence for [1]: `phase 1 data/tmp/source_text/Zero-trust token authorization ... firewalls.txt` l.26-27, a text extract of `New reports/...pdf`, p.1.

**Explanation.** The tex was correct but ambiguous: "fixed ... as X vary". The PDF wording dropped "fixed" and turned "as ... vary" into "changes as ... grows". That inverted the finding of [1] and created the contradiction with §III-A. The same row has two more errors:

- "We got reports" attributes [1]'s testbed to the team.
- "per-flow encryption checks" replaces the tex's "cryptographic per-flow authorization"; [1] is about authorization tokens, not encryption.

**Other tex-vs-PDF wording defects of the same kind** (tex vs PDF):

| Place | Tex | PDF |
|---|---|---|
| Table I row 2 (p.6) | "Decentralized LLM question-answering; Proof-of-Content-Quality ..." (tex l.181) | "I want to ask about decentralized question answering with LLMs." |
| §III-G (p.4) | "The vehicular works [6], [8] model trust in network participants or protect communication infrastructure." (tex l.159) | "The vehicular works [6], [8] You can't just put all "trust" ideas into one number." |
| Voice | (not checked) | "I"/"you" in §II, §IV, §VII and Table I row 3 ("We model computation roles"), mixed with "we" |

**Other Phase I compliance gaps**, measured against `Mid-sem Report Instructions.pdf` (earlier offering):

- no student IDs and no contribution statement (p.1);
- the abstract is about 276 words against 150-250 (a01 word count of the PDF abstract, transcribed);
- 7 index terms against 4-6;
- no diagram or figure, although `Instruction 1.pdf` p.1 item 6 asks for diagrams and a conceptual workflow;
- no explicit Feasibility Study or Challenges section (template §5-6). §VI-B and §VI-C cover some of this content.

## 5. Hypotheses in Phase I (p.5, last paragraph; not numbered there)

1. Signed capabilities reduce successful out-of-scope calls compared with prompt-only checks and broad credentials.
2. Legitimate task completion stays near the no-broker condition when policies encode the task correctly.
3. Verification and argument checks add measurable latency and bytes per call.

- Phase I also says the team "should decide the acceptable utility-loss bound before the experiment".
- Phase II fixed that bound as H2: FRR(C4) ≤ 5% and TSR within 5 pp of C0 (`docs/PRD.md` §8). It was frozen at tag `prerun-freeze` (fa3c621). PRD H4 (cost per mechanism) is new.

## 6. Phase I ideas: implemented, changed or dropped in Phase II

| Phase I idea (pointer) | Phase II status | Evidence |
|---|---|---|
| Broker rule Eq. 3 (p.5) | Implemented and extended (Eq. 3′) | SPEC §7; `capauth/broker/decide.py:68` |
| Delegation constraint Eq. 4 (p.5) | Implemented and extended (Eq. 4′, `dmax` decrement, `⊑`) | SPEC §5.3, §7; `capauth/delegate.py:13`; property test P1 (SPEC §16) |
| R_unauth Eq. 5 (p.8) | Implemented | SPEC §12 l.699; `capauth/eval/metrics.py:16`; `results/<run>/tables/e1.csv` |
| Generic "signed grant" / `ValidSig` (p.5, p.8) | Changed: Ed25519 chains (default), AdM chameleon hash `ch-ec` and `ch-dl`, HMAC macaroons for E3/E6 | SPEC §6.3-§6.5; `config.yaml` `alg_allowlist`, `c4_modes` |
| Chameleon hashes appear only in the literature review of [1] (p.2 §III-A; Table I row 1) | **Changed role**: they became the main claimed contribution | PRD §2.1; SPEC §6.4; Claude export l.475 and l.569-571 |
| `SubjectMatch` ("binding a model process to an agent name needs more work", p.8 §VI-A) | Implemented as proof of possession per request (D10) | SPEC §7 table; `docs/DECISIONS.md` item 5 |
| "First build: issuer-signed grants, no delegation" (p.8 §VI-A) | Dropped as a stage: delegation was built in every mode from G1/G2 | git `9dc36bf` (G1: chain modes); SPEC §6 |
| Three stub tools (files, DB, config) (p.8 §VI-B) | Extended: an `outbox` exfiltration sink was added | SPEC §8 (notes the addition) |
| Four setups (p.8 §VI-B) | Extended to five: C3, an OAuth-like scoped bearer, was added | SPEC §9; PRD §3 G3 |
| Prompt-only guard | Implemented as C1, an LLM judge with the same model, temperature 0 | SPEC §9; `capauth/eval/judge.py` |
| Revocation list; fail closed when revocation data is missing (p.8) | Implemented: D4 with `E_REVOCATION_STALE`; TTL, push and poll modes | SPEC §7 D4; `docs/DECISIONS.md` item 18; E5 in the `results/20261129-1310-e6b0d11/manifest.json` bench block |
| Adapter accepts only broker calls; bypass test (p.8-9) | Implemented: HMAC adapter, A11, gate G3 | SPEC §8; `gates/G3.ok` |
| Permissive-grant sanity check (p.9) | Implemented as `C4-permissive`, gate G3 | SPEC §12; `results/.../tables/e2.csv` (C4:permissive TSR 108/108) |
| Staged pass conditions before timing (p.9) | Implemented as gates G1-G5 | PRD §10.1; `gates/G*.ok` (all earned on 2ff5bd7) |
| Typed argument rules; boundary tests (p.8) | Implemented: constraint language (eq, in, range, prefix, maxlen); crafted A3 | SPEC §5; `capauth/constraints.py`; `capauth/eval/gen_crafted.py` |
| Varied ids; held-out split; record model and seeds (p.8) | Implemented: dev/test split frozen at tag `prerun-freeze`; 3 seeds; manifests | `docs/DECISIONS.md` items 32, 41; `config.yaml`; `results/*/manifest.json` |
| Per-test record of intent, instruction, call, decision, effect (p.8) | Implemented as `cases.csv` | SPEC §12; `results/.../tables/cases.csv` (not opened by a01) |
| Pseudonymous grant id in logs, no prompt text (p.8) | Implemented: first 8 hex chars of the gid | SPEC §7 audit log; `CLAUDE.md` Logging rule |
| "Comparison with known token and authorization designs" (p.4 §III-F) | Partly: C3 (OAuth-like), macaroons, Ed25519 chains (as in AgentCap). No Biscuit, UCAN, RFC 8693, DPoP or SPIFFE comparison | SPEC §18; grep of PRD/SPEC (0 hits for these) |
| "A public document set can help make retrieval tests feel more real" (p.9) | Not done: synthetic corpus only. The professor now asks for AgentDojo or InjecAgent | SPEC §11; `docs/PRD.md` §13 Q8 |
| Key rotation and broker uptime (p.8) | Still out of scope | PRD §3 Non-goals |
| Re-run the search before claiming novelty (p.4 §III-F; p.5 §IV) | Done once, 25 Nov (bounded); the claim was narrowed | PRD §1.1, §2.1 |

**Who sets the grant scope** (professor item 5): Phase I does not say who writes the per-task grant (p.8 §VI-A only says "a trusted issuer will make a signed grant for each task"). Phase II answers it as follows:

- One YAML task policy per task, authored by the team, is "the single source of truth" (SPEC §4.1). The issuer mints the root grant from it (`capauth/issuer.py:20` `issue()`; `capauth/policy.py:83` `scope()`).
- The LLM never sets the root scope.
- The LLM can request a child scope `{tool, op, res}` through the `delegate` meta-tool. Argument bounds are inherited from the policy (`capauth/policy.py:114` `inherit_args`; `docs/DECISIONS.md` item 23).
- The child is accepted only if Eq. 4′ holds (`capauth/delegate.py:13`). So the model can narrow authority but not widen it.

Caveat: in the experiments the "user" is simulated by these fixed policies. How a real user would author or approve a policy is not built. Step-up confirmation is one of the professor's suggested directions.

## 7. Outdated assumptions in Phase I

- **Novelty gap.** The Phase I gap holds only within its eight papers. PRD §1.1 lists close prior work (CaMeL, Progent, AgentCap, DelegateGuard, CAPMAS, the IETF attenuating-tokens draft). A "signed attenuable capability broker" is no longer new; the PRD claims only §2.1.
- **Survey corpus.** Phase I counted [3], [4], [5] and [8] as "supporting". The professor calls V2X [8], LIVA [7], FLUTE [3] and vehicular migration [6] off topic. Only [1] is directly relevant.
- **Journal-only filter.** The professor's requested additions are mostly RFCs, specifications and arXiv/conference papers (see `course_requirements.md` §8).
- **"Laptop" hardware.** The runs used an Apple M3 Max on AC power in high-power mode (`results/20261129-1310-e6b0d11/manifest.json` `env`).
- **"No code or experiment results"** (p.1). Superseded: the repo has 19 commits, gates G1-G5 and 16 result folders (local only; `results/` is gitignored).
- **"Signature check does not hide details from the broker"** (p.9). Still true; carried into the PRD §14 limitations list.
- **Phase numbering.** Phase I §VII and the abstract call the build "Phase II". The course documents on this machine call implementation "Phase 3" (`course_requirements.md` §1).
