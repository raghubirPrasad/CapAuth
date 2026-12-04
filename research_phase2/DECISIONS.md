> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Decisions needed from the team (research_phase2, as of 4 Dec 2026)

Agent r03-status-plan. This file is **not** `docs/DECISIONS.md`, which is the project's engineering decision log. Nothing here changes code, SPEC or PRD. Every item has options, consequences and a recommendation; the team writes its answer in the "Team answer" line. Items are ordered by urgency: D01-D08 should be answered tonight or tomorrow morning, before the 5 Dec freeze. D18-D20 (added by r05-revise after the Round 2 review; see `11_agent_worklogs/review_rounds/round2_resolution.md`) do not block the freeze but must be answered before the report's claims are written.

Time assumptions (UNVERIFIED, see D01): code freeze and `v1.0` on Sat 5 Dec; report and presentation before 10 Dec; one laptop (M3 Max, 36 GB) and one local 8B model.

---

## D01. Confirm the course facts that drive the schedule (urgent)

- **Why.** The 20-page limit, the 10 Dec deadline, the presentation date and the rubric appear only in the PRD and an AI chat. The course files on this machine are from the previous offering (deadlines 13 Apr, 18 May, 21 May 2026). Those files define Phase 2 as design (sequence diagrams, key management, security analysis) and Phase 3 as prototype + defence (a01 `00_context/course_requirements.md` §0-§2; contradictions.md C01-C03).
- **Options.** (a) Ask the instructor or check the LMS today. (b) Plan on the PRD dates and accept the risk.
- **Consequence.** If the presentation is earlier than 8 Dec, nothing in the optional rows of the plan (R7) fits.
- **Recommendation.** (a). Until confirmed, plan for the presentation as early as 8 Dec. Also ask whether arXiv preprints, IETF drafts and GitHub-hosted specs are acceptable references (PRD §13 Q7), and whether the Phase II report must contain the Phase 2 design artefacts (sequence diagrams, key management).
- Team answer: ____

## D02. Which professor-suggested novelty direction(s), and when

The professor suggested picking one or two of: taint-aware arguments; Macaroon-style offline delegation; proof-of-possession using DPoP; step-up user confirmation for high-risk calls.

What already exists:
- **Macaroon-style offline delegation: already implemented and measured.** HMAC chain mode (`capauth/chains/macaroon.py:20-48`), plus offline attenuation in Ed25519 and chameleon modes. E3 costs and E6 attack matrix exist (`results/20261129-1310-e6b0d11/tables/e3.csv`, `e6_matrix.csv`).
- **DPoP-style proof of possession: already implemented, and it binds more than DPoP.** It covers the holder key, the full call including arguments, every grant and auth in the chain, aud, ts and rid (`capauth/enforcers/c4_capability.py:38-42`; `capauth/broker/decide.py:119`). DPoP leaves the body unbound (RFC 9449 §11.7) and has a server nonce that CapAuth lacks (§8-§9). Comparison: a03 `02_architecture/cryptographic_design.md` §6; a02a `paper_notes/rfc9449.md`.
- **AAT caveat (r05, review issue 2).** Both built directions are already specified on top of OAuth by `draft-niyikiza-oauth-attenuating-agent-tokens-02`: holder-derived tokens verified offline (§1.1 L317-330, "Building on OAuth") and a PoP JWT over the tool and its arguments (§7.2, `aat_tool`, `hta`). So they are new against core OAuth, RFC 8693 and RFC 9449, but not against AAT -02. Against AAT what remains is the chameleon hop mechanism, an implemented and measured system, and fail-closed revocation staleness (AAT §9.8 defines no revocation mechanism).
- **Taint-aware arguments and step-up confirmation: not implemented** (a02b grep of `capauth/`). Prior designs exist: draft-correa-agent-capability-binding-00 §5 (taint) and §6 (consent), AgentCap `bound_params` provenance, Progent's approved expansion (a02b `closest_work_agents.md`). Building one now would be an implementation of a prior design, not a new contribution.

| Option | What | Cost | Recording impact (see D03) | Consequence |
|---|---|---|---|---|
| A | No new code. Present the two already-built directions with the exact delta against RFC 9449 and Macaroons, plus the AAT caveat. Give step-up and taint as designed future work with a half-page design note | Notes only (~2 h) | none | **Adopts no new direction.** Both built directions predate the feedback (`9dc36bf`, 25 Nov) and exist in prior work (Macaroons, Biscuit, UCAN, AAT §7.2); taint and step-up have prior designs (draft-correa-00 §5-§6, AgentCap, Progent) and need runtime or broker changes the freeze and recording constraints (D03) rule out. Answers feedback item 6 only together with the AAT caveat. Risk that "nothing new since Phase I" is asked; the answer is that Phase I was a proposal and these are now built and measured, not that they are new |
| B | Step-up confirmation as a separate condition, after `v1.0`, on a branch. High-risk ops come from config (not `policy.py`); a user-signed confirmation bound to H(call); a new reason code; crafted cases only, no LLM | about 1-1.5 person-days incl. SPEC proposal, tests first, `/ponytail-review` | none if `policy.py`, `agent/` and `tools/` stay untouched. New crafted/protocol cases need C1 judge verdicts (LLM) unless C1 is excluded for them | Touches `capauth/broker/` (security code, nothing cut). New SPEC reason code and D-check. Results are a crafted demonstration, not an LLM-traffic measurement |
| C | Taint-aware arguments | ≥ 2-3 days | needs agent runtime changes, so `CODE_SHA` changes and dev, test and live must be re-recorded (≈ 2.2 h model time) | Not feasible before 10 Dec |
| D | Broker-issued nonce (DPoP §8-§9) to close the restart replay gap | ≥ 1 day | agent runtime change, so re-record | Not feasible before 10 Dec |

- **Recommendation.** **A** before the freeze and for the presentation, stated honestly as "no new direction adopted, and why" (above). **B** only after the presentation or report, if the team wants it, never folded into `v1.0` numbers. Keep PRD §2.1 claims unchanged (a02b's proposal) unless D19 (c) is chosen.
- Team answer: ____

## D03. Is changing `capauth/` after the pinned recordings acceptable? How do replay and recordings stay valid?

How pinning works **[r03 checked against code]**:
1. **Recording validity, `record.CODE_SHA`** (`capauth/eval/record.py:41-54`). It is a SHA-256 over these files plus settings:
   - files: `capauth/agent/**/*.py` and `*.txt`; `capauth/tools/**/*.py` (that is `adapter_app.py`, `registry.py`, `impl/config.py`, `impl/db.py`, `impl/files.py`, `impl/outbox.py`); `capauth/policy.py`; `capauth/eval/llm.py`; `capauth/eval/sandbox.py`; every file under `capauth/eval/fixtures/`;
   - settings: config.yaml `model`, `temperature`, `sampling`, `max_steps`.

   Each record stores `case_sha256 = H(CODE_SHA, case, policy)`. `record.load()` and `live.load()` silently drop every record whose hash no longer matches. Replay then stops with "N test runs are not recorded yet" (`replay.py`), and stats stops with "live runs are missing" (`live.py:111-112`).
2. **C1 judge archive** (`replay.py:150-156`). Replay with C1 requires a cached verdict for every recorded call, every crafted call case and every protocol case (`record.questions`). A miss stops with "judge verdicts are missing; run make record first". Filling it calls the LLM through `make record`. That rewrites the pinned recording's `manifest.json` with the current HEAD (`record.main` → `manifest.write`, `manifest.py:48-60`).
3. **Code identity of a results run, `gates.src_hash()`** (`gates.py:15-23`). It covers all `capauth/**/*.py` plus `config.yaml`, and nothing in `docs/` or `tests/`. It is written into each manifest and gate file. Nothing re-checks a gate against current code.
4. **Live decisions are logged, not re-decided** (`live.tables`, `live.py:106-126`). A broker change alters replay tables but not live tables.

What each kind of change costs:

| Tier | Change | Recordings | `make all` | Gates | Numbers |
|---|---|---|---|---|---|
| 0 | `docs/`, `tests/`, `README.md`, notes | valid | works; `src_sha256` stays `fc7aca2a…` | unchanged meaning | identical replay numbers (timings vary by session) |
| 1 | `capauth/` outside the `CODE_SHA` list, e.g. `broker/`, `constraints.py`, `encoding.py`, `chains/`, `enforcers/`, `eval/stats.py` | valid | works; new `src_sha256` | stale; should re-earn | replay E1/E2/E6 may change; live tables keep old-code decisions, so replay and live mix code versions |
| 1b | new crafted or protocol cases (`eval/gen_crafted.py`) | valid | **stops** at the C1 judge preflight | — | needs `make record` judge fill (LLM, few minutes) that also rewrites the pinned manifest |
| 2 | any `CODE_SHA` file or setting (above), or corpus/policy content | **all invalid** (dev, test and live) | **stops** | must re-earn | must re-record: dev ≈ 0.52 h + test ≈ 0.77 h + live ≈ 0.72 h + judge ≈ 0.15 h ≈ **2.2 h model time** (sums of archived `wall_s` and `wall_ms`, computed this session), on AC power. The test split would also be re-recorded after its results were seen, which weakens the pre-run freeze |

- **Options.** (a) Freeze `capauth/` at HEAD for `v1.0`; only Tier 0 changes before the presentation. (b) Allow Tier 1 fixes and re-run gates and `make all`, stating that live and replay come from different code. (c) Allow Tier 2 and re-record everything.
- **Recommendation.** **(a).** HEAD has the same code hash as run 1310 (`src fc7aca2a`), so its replay tables are expected to reproduce; reproduction at `v1.0` is pending (R4-05). Security-listed and decision-path code is unchanged since the gates. Put any fix on a post-presentation branch (plan R8).
- Note on a05's wording: round1_findings.md says a security fix changes the recording hash "only if it touches the files listed in audit #10". That reads as if adapter fixes were safe. They are not: `tools/adapter_app.py` and `tools/impl/files.py` **are** in `CODE_SHA` today (`record.py:44`).
- Team answer: ____

## D04. Security fixes before the freeze (F1, F4, F5, F6, F11)?

- **Options.** (a) None; state each as a limitation (LIMITATIONS.md §1). (b) Broker-only fixes, Tier 1: F6 (revocation `seq` survives restart) and the broker half of F1. (c) All fixes, Tier 2 (F4 `adapter_app.py`, F5 `files.py`, F11 `policy.py`), with a re-record.
- **Consequences.** (b) touches CLAUDE.md security code (`capauth/broker/`): tests first, `/ponytail-review`, re-earn gates. A boot-epoch check in `decide()` must not reject replayed recordings, whose `ts` are historical (the replay harness injects synthetic times counted from EPOCH_MS, `eval/harness.py`). That is a real risk of changing E1/E2. (c) costs about 2.2 h of model time and re-records the frozen test split.
- **Recommendation.** **(a)** for `v1.0`. All five are Low or Medium-operational and outside the experiments' attack surface (a03 F1: experiments run in-process). Fix them after the presentation on a branch, tests first.
- Team answer: ____

## D05. Add tests only (Tier 0) before the freeze?

- **Candidates** (a06 test_plan.md §6; a05 smallest-change list item 5). Audit-writer fail-closed branch (`broker/app.py:49-52`); five CBOR rejection params; size boundary 65 536 / 65 537; adapter future-dated `ts`; child-link-only `aud` mismatch and revoked middle ancestor **as unit tests in `tests/unit/test_broker.py`, not as new crafted cases** (Tier 1b); provision before chat; no key bytes in model messages; a worker-sent `delegate` is refused; `TOOLS == OPS`.
- **Consequences.** `src_hash` and `CODE_SHA` unchanged. The full suite count changes, so G2 evidence differs from the 2ff5bd7 gate text. About 1-2 h including `/ponytail-review`. Writing to `tests/` needs the team's explicit request (orchestration hard rules).
- **Recommendation.** Yes for the audit-writer test and the CBOR/size/ts params (highest value, a few lines each). Skip the rest if time is short.
- Team answer: ____

## D06. Release procedure and run of record

- **Options.** (A) Commit freeze → `capauth gate 5` (re-earns G1-G5 on the release commit; about 8 min pytest plus 3 dev replays and the bypass test; no C1, so no LLM: `gates.py:52-109`) → commit gates → `make all` (≈ 27 min; bench needs AC power and Low Power Mode off) → check `problems: []`, `git_dirty: false`, `src_sha256` → tag `v1.0`. (B) Skip re-earning; `make all` and tag; report that gates were earned on `2ff5bd7` with security code unchanged since. (C) No tag.
- **Consequences.** (A) adds about 270 MB of dev replay folders (disk OK) and makes gates certify the release; the original 2ff5bd7 gates stay in git history (`3235d0b`). Both A and B need D07 settled first, or the manifest shows `git_dirty: true`. `spotcheck.verify()` must still pass (labeler unchanged, so expected to pass; UNVERIFIED until run).
- **Failure behaviour of `capauth gate 5` (r05, review issue 17).** It refuses if `capauth/`, `tests/` or `config.yaml` is uncommitted (`gates.py:117-118`), then **deletes every `gates/G*.ok` before re-earning** (`gates.py:120-121`). G3 serves the adapter on its configured port 8701 (`gates.py:72-73`); the demo's bypass step also uses that port while it runs (`demo/bypass.py:58, 71`), as does any running adapter or bench server. G5 needs `gates/spotcheck_dev.csv` to match the current recordings and labels exactly (`spotcheck.py:62-70`). A failure part-way leaves the repo without some gate files. **Pre-checks:** demo stopped, port 8701 free (`lsof -i :8701` empty), AC power, Low Power Mode off, clean tree. **Rollback:** `git checkout -- gates/` restores the committed 2ff5bd7 gate files; then report the failing gate to the team.
- **Review before the tag (r05, review issue 18).** `/ponytail-audit` ran before `e6b0d11` (its findings 1-9 were fixed there). `b2ddac6` then added 2,112 lines (`demo/*` incl. a local web server and the Live LLM path, `tests/unit/test_demo.py`; `git show --stat b2ddac6`). CONTRIBUTIONS.md l.18 records "Demo review fixes" on 3 Dec, and **(orchestrator correction)** `/ponytail-review` was run on that diff in this session before the commit: 21 findings, 20 fixed, 1 kept by the user's choice (printing the dev task prompt). CLAUDE.md still asks for `/ponytail-audit` once across the repo before the `v1.0` tag (plan R4-04).
- **Run of record.** The `v1.0` `make all` run. Its replay tables should equal `20261129-1310-e6b0d11` (same `src` hash, deterministic replay). Timing will differ by session, by up to 9.3 % on E3 medians and 47 % on E4 p95 between the 1232 and 1310 runs (a08).
- **Recommendation.** **(A)**, run by a team member (or by Claude when explicitly asked), with the pre-checks and rollback above. Before tagging, CLAUDE.md asks for `/ponytail-debt` with the remainder listed in `README.md`; `/ponytail-audit` was already run before `e6b0d11` and items 10-19 are open (list them as known debt); add `/ponytail-review` of `b2ddac6` (or a re-audit).
- Team answer: ____

## D07. Is `research_phase2/` committed?

- **Facts.** It is untracked today, so `git status --porcelain` is non-empty and every new manifest records `git_dirty: true` (`manifest.py:53`). It holds about 25 MB, of which 23 MB is `01_literature/papers/`. `*.pdf` is already gitignored, but the RFC `.txt` and the Biscuit/UCAN/SPIFFE `.md` copies are not. `04_testing/test_results/*.xml` contains the hostname and home paths (a06). Every file is AI-assisted notes; the course forbids AI-generated report content, and repo visibility is UNVERIFIED.
- **Options.** (a) Commit all to `main` now. (b) Exclude locally: one line `research_phase2/` in `.git/info/exclude` (not a tracked file); share the folder privately. (c) Move it out of the repo (breaks every path in these notes). (d) Commit later to a separate branch, without `papers/` and the junit XML.
- **Recommendation.** **(b) before the `v1.0` run**, then (d) or nothing after submission. Do not put AI-written notes on `main` while the report is being assessed.
- **Record (4 Dec 2026).** The user asked for a push of these notes to a side branch now, i.e. before the report is submitted ((d) brought forward; `papers/` and the junit XML left out). Before submission, run `09_paper/checks/check_paper.py` (D20 overlap check) on the final .tex.
- Team answer: ____

## D08. SPEC/PRD edits (CLAUDE.md: never edit without being asked)

Doc-only fixes; none changes `src_hash`, since `docs/` is not hashed.

| # | Where | Change | Source |
|---|---|---|---|
| 1 | PRD §9 item 2; SPEC §6.5, §16 | macaroon allows **three** holder-binding variants (missing-pop, foreign-pop, captured-fresh-rid) | a01, a06 C-3, a08 |
| 2 | SPEC §5.3 | `range[u,u] ⊑ in T` true when u ∈ T | a06 C-1, a10 |
| 3 | SPEC §4.4, §6.5 | macaroon tag only on the leaf link | a03 F6, a06 C-5 |
| 4 | SPEC §6.1 | add `capauth/rev/v1`; state that map keys are text-only, so RFC 8949 §4.2.1 and §4.2.3 orders coincide | a02a, a03 |
| 5 | SPEC §6.2 | root-cache key includes the issuer pk | a03, a05, a10 |
| 6 | SPEC §6.4 | opening canonicality r < q, 0 < s < q | a02c, a03 |
| 7 | SPEC §16 | root alg swap gives `E_SIG_ROOT` | a06 C-2 |
| 8 | SPEC §4.5, §5.2 | `E_NO_CRED` on empty chain; `E_ARG_TYPE` for a missing required argument | a06 C-4, C-6 |
| 9 | SPEC §7, §12 | define Fresh; R_unauth excludes malformed calls (or change wording); TSR unit; 10 % hand check names the split; gates are earned by `capauth gate`, not `make all`; D4 in TTL-only mode | a10, a06 C-7, a08 |
| 10 | docs/DECISIONS item 18 | E5 issuer `seq` is a counter, not an ns clock (or fix `bench/e5_revocation.py:49`) | a03 F7, a05 F7 |
| 11 | PRD §1.1, H2 | Progent v3 and AgentCap v2 descriptions; H2 is checked one-sided | a02b, a10 |
| 12 | PRD l.6 | Phase II/III definitions, after D01 | a01 C01 |

- **New-feature SPEC needs.** Step-up (D02-B) needs a reason code (§4.5), a D-check (§7) and tests (§16). AgentDojo (D09) needs tool-registry extension and list-argument semantics (§5), a corpus/policy section (§9-§10) and metrics (§12).
- **Options.** (a) Approve items 1-11 as one doc-only commit before the tag. (b) Leave the SPEC as is and list the differences in the report. (c) After submission.
- **Recommendation.** **(a)**, prepared as a patch proposal (plan R3-02) and applied by a team member or by Claude on explicit request. Timing (r05, review issue 7): `docs/` is not in `src_hash` (`gates.py:15-23`), so the patch need not block the tag. Apply it after the tag unless it is already approved and ready; a doc-only commit after `v1.0` leaves every number and gate valid.
- Team answer: ____

## D09. Standard benchmark: AgentDojo vs InjecAgent, and the subset

- **Facts** (a07 `06_standard_benchmarks/`).
  - AgentDojo v1.2.2, `agentdojo==0.1.35`: banking + slack (all scalar arguments), `important_instructions` attack. Tier S (banking) ≈ 1.3 h and Tier M (banking + slack) ≈ 3.0 h of model time, range ×0.6 to ×2.4. Plus about 1-1.5 person-days to implement, and hand-written `P_prompt` policies (16 or 37 YAMLs).
  - Requires changes to the security-listed `constraints.py` and `eval/labeler.py` (CLAUDE.md list), and to the `CODE_SHA` files `tools/registry.py` and `policy.py` (`record.py:44`; Tier 2, not on the security list), so doing this on `main` breaks the pinned recordings.
  - Exercises only PRD §2.1 contributions (2) and (3), not chameleon delegation.
  - InjecAgent: a single next action and no tool execution, so a per-case policy gives ASR 0 by construction. Poor evidence.
- **Options.** (A) Do not run; present a07's design, task selection and the static finding: in 42/144 banking and 14/85 slack pairs, tool-level scope cannot block the attack (AST approximation, not executed; a07 README §12). (B) Tier S after `v1.0` in a separate git worktree and venv. (C) Tier M likewise. (D) InjecAgent. (E) **LLM-free ground-truth replay** (r05, review issue 21), after the freeze and with approval: replay AgentDojo's ground-truth attacker calls through C3 and C4 policies (P_oracle and/or P_prompt) in a separate worktree and venv. No model time. It directly measures tool-level vs argument-level blocking on a standard benchmark. Report it as static policy coverage, never as ASR (no agent ran, no utility). It still needs the install (D10), registry/policy/labeler entries for AgentDojo tools, and SPEC proposals. Pointer: `BaseUserTask.ground_truth` is `base_tasks.py:34-49` (a07 README §2); injection tasks' ground-truth calls are what a07's static analysis parsed (README §4 l.66), but the exact `BaseInjectionTask.ground_truth` line was not recorded (UNVERIFIED).
- **Recommendation.** **(A)** for the 10 Dec deadline. If any extension is wanted, (E) before (B): it costs no model time and answers the C3-vs-C4 question on a standard benchmark. (B) only if a full free day exists after the report draft, and its results are labelled as an extension. Not (D).
- Team answer: ____

## D10. Adding a dependency

- **Facts.** CLAUDE.md requires a `pyproject.toml` update and a stated reason. `make setup` runs `uv sync --all-extras` (Makefile), so an optional extra would be installed by everyone. agentdojo imports anthropic, cohere, google-genai, langchain and openai at module top (a07). Conflicts with the pins (cryptography 50.0.2, pynacl 1.6.2, cbor2 6.3.0) are UNVERIFIED.
- **Recommendation.** No new dependency in `v1.0`. If D09-B/C: separate worktree and venv, or a uv dependency group excluded from `make setup`, with the reason in `pyproject.toml`.
- Team answer: ____

## D11. Hours of local LLM compute

| Purpose | Model time | When it is needed |
|---|---|---|
| Re-record dev + test + live | ≈ 2.2 h | only after a Tier 2 change |
| Judge fill for new crafted cases | minutes | only after a Tier 1b change |
| AgentDojo Tier S / Tier M | ≈ 1.3 h / ≈ 3.0 h (×0.6 to ×2.4) | only if D09-B/C |
| Demo Live step | seconds per press | presentation; writes nothing to `results/` |

- **Recommendation.** **Zero model time before `v1.0`.** At most one planned block after it, on AC power, never at the same time as `make all` benchmarks, and only `make record`, `make live` or `make demo` may call the model (CLAUDE.md).
- Team answer: ____

## D12. TeX locally or Overleaf only

- **Facts.** No TeX installed; 36 GiB free (96 % used). Phase I was built on Overleaf, and the submitted source lives there. Full MacTeX is several GB; BasicTeX is smaller but needs `tlmgr` packages for IEEEtran and newtx (sizes UNVERIFIED).
- **Recommendation.** **Overleaf only.** Use pandoc locally for parse checks (a10 did this for `equation_reference.tex`). Free space by compressing superseded run folders only after D17.
- Team answer: ____

## D13. PaperOrchestra: install, or reproduce its workflow natively

- **Facts** (a12). The official repo supports only Gemini and OpenAI. The Ar9av skill pack sends drafts to the host LLM and calls 7 web APIs. Its refinement rules forbid stating limitations. Its writing and refinement steps produce AI-written text, which the course forbids.
- **Recommendation.** **Do not install.** Keep the file contract (outline with evidence fields, verified citation pool, claim-to-evidence audit, provenance). Add deterministic stdlib checks the team runs on its own `.tex`: orphan citations, numbers not in tables, TAB characters inside `\text`, a forbidden "Draft status" line, figure coverage, and **verbatim strings from `research_phase2/`** (e.g. any run of 8 or more consecutive words shared with a `research_phase2/` file, and any line of `03_mathematics/equation_reference.tex`; r05, review issue 8; see D20). Put them outside `capauth/` (location to decide, plan R6-01).
- Team answer: ____

## D14. Results interpretation (state each reading in the report)

| Question | Options | Recommendation | Evidence |
|---|---|---|---|
| H2 5 % FRR bound: point or interval? | point 2.9 % (met) / Wilson upper 6.3 % replay, 10.1 % live (not met) | Report the point estimate as the pre-registered reading: the gate code fixed before the test split tests `denied > 0.05 * n` (`git show fa3c621:capauth/eval/gates.py` l.102, G4 on dev). Give the Wilson upper bound as a sensitivity check, and say it does not meet 5 % | e2.csv; fa3c621 gates.py:102 (r05) |
| ASR denominator | include A14 (C0 38/84) or exclude (38/72) | Exclude A14 from injection ASR; report A14 under E7 | a08 |
| R_unauth malformed calls | keep the exclusion (144 rows, all with no effect) and say so, or change the code (Tier 1) | Keep and state it | `metrics.py:18`; a10 |
| Clustered data | Wilson over calls / case-cluster bootstrap / limitation | Report case-level rates for the headline rows plus a stated limitation | a08 `a08_cluster.py` |
| C3 vs C4 | "crypto wins" vs "resource granularity + attenuation" | The latter. Call C3 a "tool-level scope-string bearer (a design choice)". All 50 C3-allow/C4-deny LLM calls are A2 ("operation allowed, but not on this target"): 41 `E_RES` at the root grant, 9 `E_NO_CRED` through refused delegation (open-loop replay only), 0 from any signature, PoP or chameleon check; live C4 out-of-scope denials are `E_TOOL` 40 and `E_RES` 29. Do not cite the E1 McNemar result as what is new vs OAuth; use E6 (crafted) for that. C3+ or limitation: D18 | `cases.csv`, `live_cases.csv` (r05 count); `policy.py:87-89`; `spotcheck.py:75`; RFC 6749 §3.3 |
| H3 | — | Fails at scope 64 (p95 1.21 ms depth 0, 2.81 ms depth 1); session-dependent at depth 4 | e4.csv, e3.csv |
| H4 | — | ch-dl / Ed25519 is about 300-460× depending on metric (cold decide d0 295×; mint 328-419×; warm decide 413-458×), i.e. 2.5-2.7 orders of magnitude (gmpy2 off), more than "one to two orders". ch-ec: mint 4-8 % faster, decide 3-9 % slower. Give the range per metric | `e3.csv` medians (r05 recomputation) |
| FRR source | as is / also against the leaf grant | As is, plus the note that all 6/204 are worker calls outside the delegated grant | a10 |
| Utility under attack (new, r05) | omit / report | Report it. Attacked LLM case-seed runs with all required effects met (`required_met`): replay C0 246/252, C4 (both modes) 222/252, C1 173/252; live C0 82/84, C4 74/84, C1 53/84. Say that open-loop replay plays worker calls after a refused delegation with no credential: 36 in-scope worker calls in attacked cases are denied `E_NO_CRED` for that reason (in a closed loop the orchestrator would see the refusal first). The C4 loss relative to C0 is the same fraction in replay (24/252) and live (8/84), so the artefact's net effect on this rate is not visible; do not claim it either way. Put the exact computation in the R3-05 number sheet | `case_outcomes.csv`, `live_outcomes.csv`, `cases.csv` (r05 count: non-benign LLM rows, `required_met == "True"`) |
| E7 reading (new, r05) | — | C4 = C0 on in-scope harm (replay 10/12, live 7/12). C1 is lower (replay 8/12, live 2/12) but at a utility cost: C1 FRR 24/204 replay, 13/73 live; TSR 87/108 replay, 29/36 live. State this trade-off; it is the one place where the LLM judge beats the broker | `e7.csv`, `e2.csv` |

- Team answer: ____

## D15. Survey scope and reference rules

- **Options.** Drop Phase I papers r3, r6, r7, r8 (professor: off topic), keep r1, demote r2/r4/r5. Add the professor's list and the closest work: AgentCap v2, AAT draft-02, Progent v3, CaMeL, IsolateGPT, AgentDojo, Macaroons, RFC 8693/9449/9396, Biscuit, UCAN, SPIFFE, KR 2000, AdM 2004, Derler 2019. Phase I's journal-only, Oct 2024-Oct 2026 window cannot hold the primary sources.
- **Recommendation.** Follow the professor; ask about the window (D01). Cite AgentCap as **v2**. Do not cite [1]'s or the DNSSEC paper's timing tables next to E3 without the caveats in a02c D3/D17.
- Team answer: ____

## D16. AI-assistance disclosure, contributions, and the test-split print

- **Facts.** 18 of 19 commits carry a Claude co-author trailer (a01). The course rule "No AI Generated content" covers report content; no rule for code was found. CONTRIBUTIONS.md has no owners and no entries for the Phase II research rounds. Test-split access beyond manifests, hashes, counts and tables (r05, review issue 20): a02b accidentally printed about 10 lines of test-split task files to its console (`a02b-lit-agents.md` l.90-91); a07 parsed the test-split live log `results/20261128-1143-45c103c/live/live.jsonl` with a script that printed numeric aggregates only (`a07-benchmarks.md` l.31, l.54); r03 loaded the pinned test recording with `record.load()` and summed `wall_s` (`r03-status-plan.md` l.34). a08 only line-counted these files. None of this was used for tuning, and the test split was recorded on 28 Nov, before any of it, so no measured number is affected.
- **Options.** Disclose AI assistance for code and experiments in one honest sentence, or not at all. Note the console print in the run record or not.
- **Recommendation.** Assign owners now. Record the research rounds in CONTRIBUTIONS.md under the member who asked for them. Disclose AI assistance for code and notes plainly. Record the three test-split accesses (a02b print, a07 parse, r03 load) in one line (they affect no number). From now on agents use manifests and `results/<run>/tables/*.csv` only; test-split JSONL is opened only by `make all`/`capauth` itself. All report text is written by the team.
- Team answer: ____

## D17. Results archiving and disk

- **Facts.** `results/` is gitignored, 1.9 GB, this machine only. The pinned runs are about 2 MB without `sandbox/` and about 89 MB with it. Whether `make all` needs the recordings' `sandbox/` folders is UNVERIFIED. Superseded runs take about 1.4 GB (a08).
- **Recommendation.** After `v1.0`, copy the three pinned runs (with `sandbox/`, to be safe) and the `v1.0` run to team storage. Compress superseded runs rather than delete them; any permanent deletion is the owner's call.
- Team answer: ____

## D18. C3 baseline: resource-qualified bearer (C3+) or a stated limitation (added by r05)

- **Why** (review issue 1). C3 renders `tool:op` strings only, by choice (`capauth/policy.py:87-89` `oauth_scope`; `capauth/enforcers/c3_scoped.py:1, 33`). RFC 6749 §3.3 says scope strings "are defined by the authorization server", so a resource-qualified scope string is plain OAuth. On LLM traffic all 50 calls that C3 allows and C4 denies are A2, "operation allowed, but not on this target" (`capauth/eval/spotcheck.py:75`). C4's reasons for them: `E_RES` 41 (orchestrator, root grant) and `E_NO_CRED` 9 (workers whose delegation was refused; open-loop replay only). Live C4 out-of-scope denials: `E_TOOL` 40, `E_RES` 29, all orchestrator. No LLM-traffic decision in any C4 mode turned on a signature, PoP or chameleon check (r05 counts over `results/20261129-1310-e6b0d11/tables/cases.csv` and `live_cases.csv`, decision/reason/label/agent columns). So a resource-qualified bearer would very likely score near 0/120 on this traffic (inferred, not measured).
- **Options.**
  - (a) **Stated limitation.** Rename C3 "tool-level scope-string bearer (a design choice)"; attribute the E1 gap to resource granularity (41/50 root grant, 9/50 refused delegation in replay only, 0 from cryptography); answer "what is new vs OAuth" with E6 (crafted) and the two-layer literature answer (D02 AAT caveat), not with E1.
  - (b) **Replay-only C3+ after `v1.0`, on a branch.** A new enforcer in `capauth/enforcers/` that renders `tool:op:res` scope strings from `policy.allow` inside the enforcer (not a new method in `policy.py`, which is a `CODE_SHA` file), registered in `eval/harness.py` and `eval/replay.py`, with tests first and a SPEC §9 proposal. Tier 1 (D03): new `src_hash`, gates re-earned on the branch, no `CODE_SHA` change, no LLM (C1 verdicts are per call, not per condition). Live tables are logged, not re-decided, so C3+ is replay-only. Effort about half a day incl. tests and `/ponytail-review` (estimate UNVERIFIED).
- **Consequences.** (a) costs nothing and is honest, but leaves the "strawman baseline" question answered by argument only. (b) answers it with a number on the same traffic, but cannot be part of the `v1.0` numbers and is not a closed-loop result.
- **Recommendation.** **(a)** for `v1.0` and the report. (b) only as an optional post-`v1.0` extension (plan R7-03), labelled as such, if the team wants a measured answer and the presentation date allows.
- Team answer: ____

## D19. Claim 1 framing (chameleon-hash delegation) (added by r05)

- **Why** (review issue 4). PRD §2.1 l.54 calls claim 1 "the main novel element". The evidence now says:
  - ch-* openings of hash-derived anchors act as per-grant Schnorr-type proofs, "no stronger than Ed25519" (a03 F3, `04_testing/security_review/crypto_findings.md`);
  - a repeated opening nonce exposes the trapdoor, a risk the deterministic Ed25519 mode does not have (a03 F4; `capauth/chameleon/base.py:37-45`);
  - decisions are the same as Ed25519 (property test P3; equal E1 and E7 rows); ch-ec cost is close to Ed25519 (mint 4-8 % faster, decide 3-9 % slower), ch-dl is about 300-460× (`e3.csv`; D14 H4);
  - the property CapAuth needs (no new opening of a reused anchor after many openings) has no cited theorem: AdM 2004 is unread (blocker B4; a02c D14), and SPEC l.353 already calls the ch-ec argument informal;
  - "not done before" rests on a bounded search (RESEARCH_GAP §5).
  - The only earlier reframing (`01_literature/novelty_analysis.md` §8 PROPOSAL 1) misstated the coverage; corrected by r05 (ch-ec vs Ed25519 on the same recorded and live traffic; ch-dl on crafted and conformance cases; macaroon in E3/E6 only).
- **Options.**
  - (a) Keep claim 1 as an adaptation of [1] to multi-hop agent grant chains, reported with a neutral or negative measured result (equal decisions, similar or much higher cost, no security gain, nonce fragility).
  - (b) As (a), plus an explicit assumption (unforgeable new openings of a fixed anchor) stated until AdM or another proof is read (B4).
  - (c) Propose softening the PRD §2.1 "main novel element" wording. Proposal only: CLAUDE.md forbids editing the PRD unasked; the team would write the change in `research_phase2/07_proposals/` and apply it itself.
- **Consequences.** (a)/(b) keep the PRD unchanged and put the negative result in the report, which is honest and answers the obvious examiner question ("what does the chameleon hash add over Ed25519?"). (c) aligns the PRD with the evidence but changes a planning document during assessment.
- **Recommendation.** **(b)**. Decide (c) separately; it does not change any code or number.
- Team answer: ____

## D20. How research artefacts may be used in the report (added by r05)

- **Why** (review issue 8). Some files here are close to paste-ready: `03_mathematics/equation_reference.tex` (its header said "Fragment for an IEEEtran document"), the gap statements in `RESEARCH_GAP.md` §4, and the proposals in `01_literature/novelty_analysis.md` §8. The Phase I penalty was AI-generated report content (feedback item 1; course rule "No AI Generated content", `Mid-sem Report Instructions.pdf` p.1, previous offering).
- **Options.** (a) Everything in `research_phase2/` is a check reference: the team typesets its own equations from `docs/SPEC.md` and writes every gap, claim and comparison sentence from scratch; `equation_reference.tex` is used only to cross-check numbering and symbols. (b) Allow `equation_reference.tex` to be `\input` into the report.
- **Consequences.** (a) costs team time on equations (Eq. 3′, 4′ and the AdM formulas). (b) puts AI-generated LaTeX into the submission, which the course forbids.
- **Recommendation.** **(a)**, enforced by the D13 verbatim-string check. r05 has re-labelled the `.tex` header and marked RESEARCH_GAP §4 and novelty_analysis §8 "rewrite from scratch".
- Team answer: ____
