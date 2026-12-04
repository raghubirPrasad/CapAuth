> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# CapAuth project status, as of Fri 4 Dec 2026 (evening, Gulf time)

Agent r03-status-plan (Round 2); corrected by r05-revise after the Round 2 review (outcomes in `11_agent_worklogs/review_rounds/round2_resolution.md`). Built from the Round 1 outputs in this folder, checked again against the repo where marked **[r03 checked]**. Other numbers carry the Round 1 agent's key and evidence pointer. Decisions are in `DECISIONS.md`, limitations in `LIMITATIONS.md`, the plan in `11_agent_worklogs/orchestration_plan.md`.

## 0. Summary

- Code is finished. HEAD has the same code hash as run 1310 (`src fc7aca2a`), so its replay tables are expected to reproduce; reproduction at `v1.0` is pending (R4-05), since no `make all` run exists at `b2ddac6` or `83c58b1`. What is still open is **release hygiene** (no `v1.0` tag, gates certify an older commit, `research_phase2/` makes the tree dirty), **report material** (the professor's feedback items 3-8), and a **team decision on how much to change before the presentation**.
- No security defect blocks the freeze. Highest open finding: replay protection does not survive a process restart (Medium, operational, a05 F1 / a03 F1).
- Framing found by the Round 2 review **[r05 checked]**: on LLM traffic every C3-vs-C4 difference is resource granularity (50/50 A2 calls; 0 turned on cryptography), C3 is tool-level by design, the AAT -02 draft already specifies holder attenuation and PoP over arguments on top of OAuth, and the chameleon mode adds no security over Ed25519. New team decisions D18 (C3+ or limitation), D19 (claim 1 framing) and D20 (no research artefact pasted into the report).
- Key constraint found this round **[r03 checked]**: any edit to `capauth/agent/`, `capauth/tools/` (including `adapter_app.py`, `registry.py`, `impl/files.py`), `capauth/policy.py`, `capauth/eval/llm.py`, `capauth/eval/sandbox.py` or `capauth/eval/fixtures/` changes the recording hash `CODE_SHA`. All pinned recordings and the live log then stop loading, and `make all` stops working until the model is run again (about 2.2 h; see DECISIONS D03). Several proposed security fixes (F4, F5, F11) touch these files.

## 1. Repository state [r03 checked]

| Item | Value | Evidence |
|---|---|---|
| Branch / HEAD | `main` / `83c58b1` ("initial commit" = `b2ddac6` plus `.claude/launch.json`) | `git rev-parse HEAD`, `git log --oneline -8` |
| Tags | only `prerun-freeze` (commit dated 2026-11-28 02:12 +04). **No `v1.0` tag** | `git tag -l -n1` |
| Working tree | clean except untracked `research_phase2/` | `git status --short` |
| Code hash `src_hash()` at HEAD | `fc7aca2a64b9…` (covers `capauth/**/*.py` + `config.yaml` only; docs/ and tests/ are NOT in it) | `capauth/eval/gates.py:15-23` |
| Recording hash `record.CODE_SHA` at HEAD | `dd4828b58c8d…`, equal to `recording_code_sha256` in all three pinned runs | `capauth/eval/record.py:41-50`; `results/<pin>/manifest.json` |
| Pinned runs (config.yaml `recordings`) | dev `20261125-1646-a6b4dea` (240 valid records), test `20261128-0212-fa3c621` (360 valid), live `20261128-1143-45c103c` | `record.load()` counts computed this session (numbers only; this loaded the test recording, a test-split access recorded in §4.4 and D16) |
| Latest `make all` run | `results/20261129-1310-e6b0d11`: replay of the test recording, `src_sha256 fc7aca2a` = HEAD, `problems: []` | manifest; a08 |
| `make all` wall time | about 8 min pytest + about 19 min replay, bench, stats, figures (run folder 13:10, last figure 13:29:19) | file mtimes in `results/20261129-1310-e6b0d11/` |
| Gates | `gates/G1.ok`-`G5.ok` exist, all earned on **`2ff5bd7`** (`src a554314d…`) on 28 Nov. They do **not** certify HEAD | `gates/G*.ok`; a06 `04_testing/release_gates/gate_provenance.md` |
| Security code changed since gates? | No security-listed or decision-path file changed since `2ff5bd7`. Evaluation, bench and CLI code did change: `bench/{__init__,e3_delegation,e4_latency,e5_revocation}.py`, `cli.py`, `eval/{figures,gates,gen_corpus,live,manifest,metrics,record,stats}.py` (corpus files excluded) | `git diff --stat 2ff5bd7 HEAD -- capauth/` re-run by r05; empty diff over the CLAUDE.md security list plus `enforcers/`, `delegate.py`, `policy.py`, `grant.py`, `issuer.py` |
| `results/` | 16 run folders, 1.9 GB, gitignored, **this machine only**. Pinned runs without `sandbox/` are about 2 MB in total | `.gitignore`; `du` this session |
| Disk | 36 GiB free, 96 % used | `df -h` |
| Environment | Python 3.12.13 venv; qwen3:8b (`500a1f067a9f`) in Ollama; no TeX, no graphviz; pandoc present; agentdojo and PaperOrchestra not installed | brief; a06 versions list |

## 2. What exists and is verified (Round 1, 4 Dec 2026)

| Area | Verified fact | Who / evidence |
|---|---|---|
| Tests | Full suite at `83c58b1`: **1110 passed, 2 skipped, 0 failed**, 462.87 s. The 2 skips are expected macaroon empty-auth cases | a06 `04_testing/test_results/2026-12-04_full_suite_83c58b1.txt` |
| Property tests | P1 and P3 (ed25519 = ch-ec) at 10 000 examples each; P3 with ch-dl at 200 | a06 test_plan.md |
| Conformance | 113 conformance rows: 105 covered, 8 partial, 0 missing | a06 `04_testing/conformance/conformance_matrix.csv` |
| Crypto | The AdM chameleon hash matches SPEC §6.4 equation by equation; vectors reproduced by an independent implementation; key validation strict; no must-fix defect | a03 `04_testing/security_review/crypto_findings.md`; `02_architecture/cryptographic_design.md` |
| Security | No High finding. No exception or missing-state path allows a call (`enforcers/base.py:51-54`; D4 `E_REVOCATION_STALE`); replay protection holds per broker/adapter process lifetime only (a05 F1 / a03 F1). The model cannot widen the root grant; worker attenuation holds | a05 `04_testing/security_review/round1_findings.md` |
| Math | 83 equations mapped to code; no mismatch changes an allow/deny decision | a10 `03_mathematics/equation_code_mapping.csv` |
| Results | All 11 historical claims (G5 dev numbers, credential sizes) agree with run 1310's own tables (a consistency check, not a re-run at HEAD); Wilson and McNemar values recompute from those tables. HEAD has the same code hash as run 1310; reproduction at `v1.0` is pending (R4-05) | a08 `05_experiments/historical_vs_current.md`; a10 |
| Results spot-check [r03 checked] | E7 replay in-scope harm 10/12 for C0, C3, C4 (both modes); live C4 7/12, C1 2/12. E2 FRR C4 6/204 replay, 2/68 live. E4 C4:ed25519 p95 at scope 64 is 1.21 ms (depth 0) and 2.81 ms (depth 1) | `results/20261129-1310-e6b0d11/tables/e7.csv`, `e2.csv`, `e4.csv` |
| Who sets scope (professor item 5) | Root scope comes only from the team-written task policy YAML via the issuer (the team writes each policy from the task text, together with its oracle: a simulated user). The model chooses the worker's `{tool, res}`, but can only narrow, checked by Eq. 4′. Policy realism is untested | a01, a05, a10: `capauth/enforcers/c4_capability.py:27-32`, `capauth/policy.py:114`, `capauth/delegate.py:13-45`; r05: `agent/runtime.py:69-84`, `eval/gen_corpus.py:288-290` |
| Literature | 14 agent-security papers, 2 IETF drafts, 8 RFCs, Macaroons, Biscuit, UCAN, SPIFFE, KR 2000, Derler 2019 read and noted; bib files verified against Crossref/datatracker | a02a, a02b, a02c `01_literature/` |
| Standard benchmark design | AgentDojo v1.2.2 subset design (banking + slack), runtime estimates, integration points | a07 `06_standard_benchmarks/` |
| Paper workflow | PaperOrchestra analysed; recommended as file contract + deterministic checks only | a12 `08_paper_orchestra/` |

## 3. Historical or unverified (do not quote as current)

| Item | Status | Pointer |
|---|---|---|
| Gate evidence (G2 1053 passed; G4 FRR 3/143; G5 R_unauth/ASR) | Historical: earned on `2ff5bd7`, dev split | `gates/G*.ok`; a06 gate_provenance.md |
| Manifest `git_commit` of dev pin (`f4e1297`) and live pin (`41976ce`) | Rewritten by a later session (behaviour before `e6b0d11`); use `recording_code_sha256` as the provenance pin | a08 run_index.csv; `capauth/eval/manifest.py:48-60` |
| mcnemar.csv in runs 0302 and 1232 | Outdated crafted-family n (204/192 vs 162/150 now) | a08 |
| Phase II length 20 pages, deadline 10 Dec, presentation date, rubric, 10 % similarity | **UNVERIFIED**: only in PRD and an AI chat; course documents on this machine are from the previous offering (May 2026 dates) | a01 `00_context/course_requirements.md` §0-§3 |
| `phase 1 report.pdf` = submitted version? | UNVERIFIED (PDF created 22 Nov, after the October submission); source of the submitted PDF not on this machine | a01, a12 |
| AdM 2004 security theorem; whether it covers many openings of one anchor (D14) | UNVERIFIED (ePrint 403) | a02c, a03 |
| Dennis & Van Horn 1966, Hardy 1988 full texts | UNVERIFIED (not readable) | a02a |
| 112/128-bit security levels of ch-dl/ch-ec | UNVERIFIED this round | a03 F15 |
| AgentDojo runtime on qwen3:8b | Estimate only (range ×0.6 to ×2.4) | a07 task_selection_plan.md §3 |
| GitHub repo visibility (public/private) | UNVERIFIED (not checked; relevant to D07) | — |

## 4. Open findings by severity

Severity labels follow the Round 1 agents (a05: High/Medium/Low/Info; a03: must/should/nice/info). None is High or must.

### 4.1 Security and crypto

| ID | Severity | Finding | Fix size | Does the fix invalidate recordings? [r03 checked] | Evidence |
|---|---|---|---|---|---|
| a05-F1 / a03-F1 | Medium / should | Captured request or adapter MAC replays after a broker or adapter restart (within skew) | small; boot-epoch rule | Broker half: no (src_hash only). Adapter half (`tools/adapter_app.py`): **yes** | `broker/nonce_cache.py`; `tools/adapter_app.py:39` |
| a05-F6 | Low | Revocation snapshot rollback after broker restart | small | no (broker/) | `broker/revocation.py:23-24` |
| a05-F3 | Low (pre-auth DoS) | D5 `in`-vs-`in` subset is quadratic and runs before signatures; a 62 KB forged request took 13.46 s | small (cap list length) or SPEC change | no | `constraints.py:69-70`; `broker/app.py:47-53` |
| a05-F4 | Low | Adapter decodes the whole body before the MAC check, no size cap | one line | **yes** (`tools/adapter_app.py`) | `adapter_app.py:45` vs `:51` |
| a05-F5 | Low (not reachable as built) | Adapter follows symlinks; broker authorises the path string | one line + test | **yes** (`tools/impl/files.py`) | `tools/impl/files.py:7-13` |
| a05-F11 | Low | Policy `eq` file paths not canonicalised (`..` accepted in trusted YAML) | one condition | **yes** (`policy.py`) | `policy.py:32-37` |
| a03-F3 | should (framing) | As built, ch-* openings of hash-derived anchors act as per-grant Schnorr-type proofs; no security beyond Ed25519 chains. Affects claim 1, the PRD's "main novel element": team decision D19 | wording only, but a team decision | n/a | crypto_findings.md F3; DECISIONS D19 |
| a03-F4 | should | ch-* key exposure if an opening nonce repeats; relies on `secrets` | wording now; hedged nonces need a SPEC §6.4 change | no | `chameleon/base.py:37-45` |
| a03-F5 | should (docs) | Macaroon mode: no holder binding, no request integrity; E6 allows three variants | wording | n/a | `chains/macaroon.py:44-48`; e6_matrix.csv |
| a03-F8 / a05-F14 | should / Info | PoP proves possession, not intent; E7 in-scope harm equal for C4 and C0 | wording | n/a | e7.csv |
| a03-F10 / a05-F8 | should / Info | Simulated isolation: all keys in one process | wording | n/a | `eval/harness.py:44-46` |
| a05-F7 / a03-F7 | Info / nice | E5 issuer `seq` uses `itertools.count(1)`, contradicting docs/DECISIONS item 18 | code or doc | no (bench/) | `bench/e5_revocation.py:49,62` |
| a05-F9, F10, F12, F13; a03-F2, F9, F11-F20 | Info / nice | Report-accuracy notes (always-fresh revocation view in replay, check order, depth 1 at runtime, not constant time, etc.) | wording | n/a | round1_findings.md; crypto_findings.md |
| Prior ponytail-audit items 10-19 | not security | All 10 still open; #10 (add files to `CODE_SHA`) and #14 (`policy.py`) would invalidate recordings | various | #10, #14: **yes** | a05 round1_findings.md "Status of prior ponytail-audit findings" |

### 4.2 SPEC/PRD vs code (documentation only; code is the safer side in every case)

Macaroon "two" vs three allowed variants (PRD §9.2, SPEC §6.5/§16); `range[u,u] ⊑ in T` (SPEC §5.3); macaroon tag only on leaf (SPEC §4.4/§6.5); `capauth/rev/v1` missing from SPEC §6.1; root-cache key (§6.2); opening canonicality (§6.4); root alg swap gives `E_SIG_ROOT` (§16); `E_NO_CRED` on empty chain (§4.5); missing-arg code (§5.2); R_unauth excludes malformed calls (§12); TSR unit (§12); "gates enforced by make all" (§12); H2 one-sided vs two-sided wording. Pointers: a06 test_plan.md §7; a10 mathematical_formulation.md; a03 F6; a08 contradictions. Full list with proposed handling: DECISIONS D08.

### 4.3 Evaluation and interpretation (need a stated reading, not code)

H2 point (pre-registered reading, `fa3c621` gates.py:102) vs interval (sensitivity); ASR denominator includes A14; R_unauth excludes 144 malformed rows; clustered intervals; C3 is tool-level by design and the C3-vs-C4 LLM gap is resource granularity (41/50 root grant, 9/50 refused delegation, 0 crypto), not crypto (D18); H3 fails at scope 64; H4 ch-dl about 300-460× (2.5-2.7 orders) depending on metric; FRR denials are all worker calls; TSR at ceiling; utility under attack (replay C0 246/252, C4 222/252, C1 173/252) and the E7 trade-off (C1 lower in-scope harm at a utility cost) were missing and are now D14 rows. Evidence: a08 key findings; a10; `LIMITATIONS.md` §2. Decision: DECISIONS D14.

### 4.4 Release and process

| Finding | Impact | Evidence |
|---|---|---|
| No `v1.0` tag; PRD M5 exit check ("make all reproduces at v1.0") not yet met | Milestone not met | `git tag -l`; PRD §10 |
| Gates certify `2ff5bd7`, not the release | Report must say so, or re-earn | gate_provenance.md |
| Untracked `research_phase2/` makes `git status --porcelain` non-empty, so **every new run manifest records `git_dirty: true`** [r03 checked] | A `v1.0` `make all` run now would look dirty | `capauth/eval/manifest.py:53` |
| `results/` only on this machine | Teammates cannot run `make all` | `.gitignore` l.15; a08 |
| CONTRIBUTIONS.md: "Owners are not assigned yet"; all commits from one account; Round 1/2 research work not recorded | Course requires stated contributions | `CONTRIBUTIONS.md:3`; a01 |
| `CAPAUTH_PROPERTY_EXAMPLES` can silently lower property test sizes | Low; not set today | a06 |
| Test-split access beyond manifests, hashes, counts and tables: a02b printed about 10 lines of test-split task files to its console; a07 parsed the test-split `live/live.jsonl` for numeric aggregates; r03 loaded the test recording with `record.load()` and summed `wall_s`. Nothing was used for tuning; no number is affected. From now on: manifests and `tables/*.csv` only | Disclosure decision (D16) | `a02b-lit-agents.md` l.90-91; `a07-benchmarks.md` l.31, l.54; `r03-status-plan.md` l.34 |
| Demo commit `b2ddac6` (2,112 lines incl. a web server and the Live LLM path) came after the last `/ponytail-audit`. **Orchestrator correction:** `/ponytail-review` was run on this diff in this session before the commit (21 findings, 20 fixed, 1 kept by the user's choice: printing the dev task prompt; 9/9 mutants caught; full suite 1110 passed) | Review done; `/ponytail-audit` before the tag still applies (CLAUDE.md) | `git show --stat b2ddac6`; CONTRIBUTIONS.md l.18 |

### 4.5 Report compliance (professor feedback)

| Item | State | Where the notes are |
|---|---|---|
| 1 AI note in Phase I | Origin traced (tex l.75; details kept privately). Report text must be team-written | a01 phase1_reconstruction.md |
| 3-4 Survey | Notes now exist for Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT and more; still 0 mentions in PRD/SPEC | `01_literature/` |
| 5 Who sets scope | Implemented and tested (team YAML policy, no LLM-set root; LLM narrows for workers only); policy realism untested | §2 above |
| 6 New vs OAuth/RFC 8693 | Two-layer answer drafted as notes: new vs core OAuth/RFC 8693/RFC 9449; no design novelty vs AAT -02; E6 (not E1) is the OAuth-relevant evidence; D18 open | `PROFESSOR_FEEDBACK_MATRIX.md` item 6; `01_literature/paper_notes/rfc8693.md` |
| 7 Standard benchmark | Not run; design ready | `06_standard_benchmarks/` |
| 8 Garbled text, Table II contradiction, Eq. 5 TABs | Causes found | a01; a12 `09_paper/style_reference.md` §7 |

## 5. Blockers

| # | Blocker | Missing prerequisite | Impact | Human action needed |
|---|---|---|---|---|
| B1 | Current-offering Phase II/III brief | Brief, rubric, page limit, deadline, presentation date and format for this offering | Every schedule in this folder assumes "report and presentation before 10 Dec" (PRD l.9, UNVERIFIED) | Get the brief from the LMS or the instructor today; confirm the presentation date |
| B2 | Release `v1.0` | Team go-ahead (D06), research_phase2 handling (D07) | PRD M5 not met; numbers have no tagged release | Run the release steps in orchestration_plan R4 (about 1-1.5 h machine time, no LLM) |
| B3 | Standard benchmark (professor item 7) | Decision D09, a new dependency (D10), security-code and SPEC changes, team-written policies, 1-3 h model time | Professor's request unanswered except by design notes | Decide D09 now; recommended: report the design and the reason it was not run |
| B4 | Chameleon-mode security claim strength | Full text of Ateniese-de Medeiros 2004 (ePrint 2004/243) and Ateniese et al. 2017 (ePrint 2016/757) | Report cannot cite a theorem for "many openings of one anchor" (a02c D14) | Someone with library or browser access reads them and records section, page and theorem |
| B5 | Teammates reproducing results | Copies of the three pinned runs (about 2 MB without sandbox, about 89 MB with) | `make all` fails in any clone | Share the pinned folders privately (D17) |
| B6 | Phase I source reuse | Overleaf source of the submitted Phase I PDF | Author block, footer and wording of the "improved Phase I" part | Download from Overleaf (PRD §13 Q6) |
| B7 | Contribution statement | Owner per workstream and per research task | Course requirement | Team fills CONTRIBUTIONS.md (D16) |
| B8 | Local PDF build | TeX (not installed; disk 96 %) | Only pandoc parse checks are possible locally | Use Overleaf (D12) |
