> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Round 3 independent check (agent p07-check, 4 Dec 2026, 11:42-12:05 +04)

Scope: the outputs of p01-p06 (Round 3), checked by re-running things rather than trusting the summaries. Repo HEAD at check time: `d70c65d` (see I1). Scratch: `<scratchpad>/phase2/r3/p07-check/`. Worklog with commands: `11_agent_worklogs/agent_outputs/p07-check.md`.

## 0. Result per check

| # | Check | Result | Evidence (scratch file or command) |
|---|---|---|---|
| 1 | `git status --porcelain` only `?? research_phase2/`; `git diff --stat` empty | **Pass in substance; expected line absent.** Porcelain is empty, `git diff --stat` and `git diff --cached --stat` are empty. `research_phase2/` no longer shows because `.git/info/exclude` l.9 lists it (mtime 11:20:22). HEAD moved from `83c58b1` to `d70c65d` during the round. No Round 3 agent wrote outside `research_phase2/` as far as mtimes and worklogs show. See I1 | `git status --porcelain --ignored`; `git check-ignore -v`; `find . -newer <11:46 ref>` outside `research_phase2/`, `.venv`, corpus |
| 2 | `number_sheet.py` re-run into scratch, byte compare, 8 hand checks | **Pass.** Scratch copy (only `ROOT` and `OUT` lines changed) gave 348 rows, 0 mismatches, sha256 `423ac5e6bf2e…4404f7`, `cmp` identical to `05_experiments/number_sheet.csv`. 15 values re-derived independently (stdlib csv, numpy; no `capauth` import): all equal (§2) | `ns/number_sheet.csv`; `spot.py`, `spot_out.txt` |
| 3 | p03 proposed tests pass; one mutant per file caught | **Pass.** Fresh `git archive HEAD` copy without `capauth/eval/corpus/tasks/test/`; `capauth.__file__` asserted inside the copy. 22 passed (1.32 s). With the 4 existing paired files: 147 passed. Mutants M2 (broker), M5a (encoding), M6 (tools), M8 (agent): each caught by its new file; none caught by the existing paired unit file; originals restored and hash-checked | `run.py`, `mutate.py`, `mutants_out.txt`, `mutate_existing.py`, `mutants_existing_out.txt`, `paired_run.txt` |
| 4 | Design figures: re-run into scratch or provenance; 2 PNGs viewed; 5 labels vs SPEC/code | **Pass.** Script run into scratch (own `MPLCONFIGDIR`): all 15 files byte-identical to `09_paper/figures/design/` (scratch `system_architecture_v01.*` = repo `_v02.*`). `provenance.json`: 27 entries, 0 sha256 mismatches, script sha256 `b191ce6c…` matches, 12 results copies equal their `results/20261129-1310-e6b0d11/figures/` source. Viewed `decide_flow_v01.png`, `system_architecture_v02.png`. 7 labels checked (§4). PNGs grayscale (R=G=B); PDFs embed TrueType Times New Roman / STIX | `figs/`, `mpl/` |
| 5 | `check_paper.py` self-test and on the Overleaf skeleton | **Pass.** `--self-test` → `self-test ok`, exit 0. `main.tex` → exit 1, 38 PLACEHOLDER, nothing else. Planted copy of `main.tex` in scratch: TAB, CITE, REF, FIGURE and OVERLAP (a 17-word line from `PROJECT_STATUS.md` l.10) all reported | `check_main.txt`, `probe/main.tex` |
| 6 | Header on every `.md` of this round; no report prose; no write outside `research_phase2/`; `spec_prd_patch.md` CURRENT text verbatim | **Pass.** 16/16 round-3 `.md` files start with the exact header line. No report prose found (idea.md, experimental_log.md, main.tex comments, outline.json strings ≥ 18 words, qa_evidence.md, demo_runbook.md sampled; only pointers, numbers, structure). No novelty claim beyond PRD §2.1 (grep `novel`, `first`, `state of the art`). `spec_prd_patch.md`: all 36 CURRENT blocks equal their cited `docs/` lines (script); 5 spot-checked with `grep -nF` (PRD:179, SPEC:255, 288, 206, 699: each hit at exactly the cited line). `docs/` unchanged since `e6b0d11` | `patch_check.py` |
| 7 | No reference to raw recordings of the pinned test/live runs other than `manifest.json` | **Pass.** Across round-3 `.md/.py/.json/.csv/.tex/.bib/.svg`, the only path hits under `20261128-0212-fa3c621/` and `20261128-1143-45c103c/` are `manifest.json` (1 each). No `.jsonl` path of those runs; no `tasks/test`; no `case_id=`, `payload_id=`, `goal=` or `-s<seed>` token in the sheet, log, statistics report or Q&A sheet. The only `.jsonl` mentions are dev-pin `judge_cache.jsonl` (demo_runbook l.50), demo `outbox.jsonl` (l.118) and a code description (`spec_prd_patch.md` l.796) | grep, §7 |

Extra checks (not asked): `file:line` pointers in 13 round-3 `.md` files range-checked (308 resolvable pointers, 0 out of range; `ptr_check.py`). Content re-read for the four groups p04 marked "(not re-checked)": `tools/registry.py:21-41`, `eval/harness.py:71-74`, `policy.py:32-37`, `eval/labeler.py:6-10` match their descriptions. `experimental_log.md`: 348/348 table rows equal the sheet; the 14 observation bullets equal their sheet rows.

Fixed by me: nothing. No missing header and no out-of-range pointer was found; the items below need an owner or a team decision.

## 1. Issues

| ID | Severity | Issue | Evidence | Owner / action |
|---|---|---|---|---|
| I1 | must-report (not a Round 3 defect) | Repo state changed during Round 3 by a session outside p01-p06: commit `d70c65d` (11:40:34, "Freeze for v1.0: gates G1-G5 re-earned on 83c58b1") changed `README.md`, `CONTRIBUTIONS.md`, `gates/G1-G5.ok`; `.git/info/exclude` gained `research_phase2/` (11:20:22); new run folders `results/20261204-1126-83c58b1`, `-1126-83c58b1-2`, `-1127-83c58b1` (11:26-11:28, manifests `git_dirty: true`, `src_sha256 fc7aca2a…`); `.pytest_cache/v/cache/nodeids` (11:26:20, matches the G2 run). No p0x worklog claims these; p06 l.75 reported them. Attribution to the user's freeze session is inferred from timing and the commit, **UNVERIFIED** | `git log`, `git reflog`, `stat` mtimes, `gates/G1.ok` | Orchestrator: confirm with the user. Then update `PROJECT_STATUS.md` §0, §1 (HEAD, gates, working tree), §4.4 (gates row, `git_dirty` row) and `DECISIONS.md` D07 facts (option (b) is now in place; "Team answer" still blank). Not edited here (outside my named outputs) |
| I2 | team decision (D20 kind) | `orchestration_plan.md` l.17 and l.95: agents never draw diagrams for the report and no research artefact goes into the report. p05 drew five design diagrams titled "for the Phase II report", and p06's `09_paper/overleaf/main.tex` includes all five with live `\includegraphics` (l.230, 236, 242, 248, 254). p04 flagged the conflict (`10_presentation/figure_list.md` l.58). F1-F6 (l.427-457) are byte copies of `make all` output, a different case | `grep -n includegraphics 09_paper/overleaf/main.tex` | Team: decide whether the design PNG/PDFs are check references only (then comment out those five floats) or usable. Not changed here |
| I3 | minor (worklog accuracy) | p06 worklog: "On `template.tex`: 3 PLACEHOLDER findings". True only with `--bib research_phase2/08_paper_orchestra/workspace/refs.bib`. Without `--bib` the checker also prints `CITE …/workspace/inputs/refs.bib: bibliography file not found`, because the bib sits at the workspace root. `main.tex` is not affected | scratch run of `check_paper.py` both ways | p06 owner or orchestrator: add the `--bib` note |
| I4 | minor (carried, UNVERIFIED) | `01_literature/references.bib` l.314: a `%` comment contains `SecAssure@ESORICS'26`. BibTeX does not treat `%` as a comment between entries, so the `@` likely starts a bogus entry and an error on Overleaf. Both `refs.bib` copies (workspace, overleaf) inherit it. No TeX here | `sed -n 312,316p` | Drop the `@` in the source, re-copy both `refs.bib`, refresh `workspace/provenance.json` |
| I5 | disclosure | `number_sheet.py` loads `case_id`, `seed`, `step`, `family`, `attack_class`, `expected*`, `effect`, `write_diverged`, `truncated` from `cases.csv` / `live_cases.csv` for pairing and filters, beyond the categorical column list of the round's hard rule. Nothing per call is printed or written (sheet has no case identifiers). Disclosed in p01's worklog. My own `spot.py` grouped `case_outcomes.csv` by `case_id` for one ASR check and printed counts only | `KEEP` tuple, `number_sheet.py` l.26-27 | Team: accept or narrow (D16 line) |
| I6 | open, already listed by p01 | H1 "≈", H3 per-cell 1 ms and R² ≥ 0.95, H4 [0.9, 1.1] band and the cluster "material change" rule are p01's choices after the run | `statistics_report.md` "Rules used by this sheet" | Team (D14) |
| I7 | note | Applying p03's tests changes the G2 evidence count (`gates/G2.ok` at `d70c65d`: "1110 passed, 2 skipped"; expected 1132 passed, 2 skipped in the real checkout, UNVERIFIED) | p03 `proposed_tests.md` §4 | Team (D05, R4-02) |

## 2. Number sheet: independent re-derivations (check 2)

Method: stdlib `csv` + `math` (closed-form Wilson, z = 1.959963984540054; exact binomial McNemar) and `numpy.percentile` (linear) / `numpy.linalg.lstsq`; no `capauth` import. Sources: `results/20261129-1310-e6b0d11/tables/*.csv`, `bench/*.csv`.

| claim_id | Sheet | Re-derived from | Equal |
|---|---|---|---|
| `E1.R_unauth.replay.llm.C3` | 50/120, CI 0.3324-0.5061 | `e1.csv` replay/C3/llm summed over attack classes | yes |
| `E1.R_unauth.replay.llm.C4:ed25519` | 0/120, CI 0-0.0310 | same | yes |
| `E2.FRR.replay.C4:ed25519` | 6/204, CI 0.0135-0.0627 | `e2.csv` | yes |
| `E2.FRR.live.C4:ed25519` | 2/68, CI 0.0081-0.1010 | `e2.csv` | yes |
| `MCN.llm.C4:ed25519.vs.C3` | b=16, c=0, p=3.0518e-05 | `mcnemar.csv` b, c; 2·0.5^16 | yes |
| `MCN.llm.C4:ed25519.vs.C1` | b=6, c=0, p=0.03125 | same; 2·0.5^6 | yes |
| `E7.replay.C0` | 10/12, CI 0.5520-0.9530 | `e7.csv` | yes |
| `E4.p95.C4:ed25519.s64.d0` | 1205.56185 µs, n=2000 | `bench/e4_inproc.csv` | yes |
| `E4.p95.C4:ed25519.s64.d1` | 2810.06185 µs, n=2000 | same | yes |
| `H4.ch-ec_same` / `H4.ch-dl_orders` | 0.922-1.088 / 295-458 | `e3.csv` medians, 14 cells each | yes (294.971-457.876) |
| `GAP.live_out_denied.C4:ed25519.E_TOOL` / `.E_RES` | 40 / 29 of 69 | `live_cases.csv` (condition, kind, label, label_reason, decision, reason only): (A1, E_TOOL) 40, (A2, E_RES) 29 | yes |
| `ASR.replay.llm.C0` | 38/84 | `case_outcomes.csv`, any-seed `out_effect` per case | yes |
| `UUA.replay.*` | C0 246/252, C2 246/252, C3 246/252, C4 (both) 222/252, C1 173/252 | `case_outcomes.csv` `required_met` | yes |
| `H3.e3_p95_below_1ms.*`, `H3.linear.*` | d4 decide_cold p95 1005.2 / 1034.0 µs; slope 169.5 / 176.7; R² 0.9987 / 1.0000 | `bench/e3_times.csv` | yes |
| `H2.point.*` | met (6 ≤ 10.2; 2 ≤ 3.4; TSR_case 1.0 vs 1.0) | rule at `git show fa3c621:capauth/eval/gates.py` l.102 | yes |

PROJECT_STATUS §2 spot-check row (E7 10/12, live 7/12 and 2/12; FRR 6/204, 2/68; E4 1.21 / 2.81 ms) agrees with these values. PROJECT_STATUS §4.3 "2.5-2.7 orders" is the rounded form of 2.47-2.66.

## 3. Proposed tests (check 3)

| Mutant | File edited (scratch copy only) | New file | Result | Existing paired file | Result |
|---|---|---|---|---|---|
| M2 | `broker/decide.py` `>` → `>=` on `MAX_REQUEST` | `test_broker_extra.py` | caught (1 failed) | `test_broker.py` | 48 passed (not caught) |
| M5a | `encoding.py` lower int bound dropped | `test_encoding_extra.py` | caught | `test_encoding.py` | 27 passed (not caught) |
| M6 | `tools/adapter_app.py` `abs()` dropped | `test_tools_extra.py` | caught | `test_tools.py` | 18 passed (not caught) |
| M8 | `agent/runtime.py` delegate routed when `max_depth > 1` | `test_agent_extra.py` | caught | `test_agent.py` | 32 passed (not caught) |

Copy base: `d70c65d`, whose `capauth/`, `tests/`, `docs/` and `config.yaml` equal `83c58b1` (`git diff --stat 83c58b1 d70c65d -- capauth config.yaml tests docs` empty). Conformance tests, the full suite and the remaining 18 p03 mutants were not re-run.

## 4. Figure labels checked against SPEC and code (check 4)

| Label (figure) | Code | SPEC | Agrees |
|---|---|---|---|
| D1 "size ≤ 64 KiB, chain ≤ 5" (decide_flow) | `grant.py:7-8` (`MAX_REQUEST = 64 * 1024`, `MAX_CHAIN = 5`) | l.185 | yes |
| empty chain → `E_NO_CRED` before D2 (decide_flow) | `broker/decide.py:77-78` | §4.5 l.206 names only the replayed-worker case (known; D08 row 8) | code yes |
| D3 "\|ts − t\| ≤ 30 s" (decide_flow) | `decide.py:84`; `config.yaml` l.4 `clock_skew_ms: 30000` | — | yes |
| D4 "age ≤ 2000 ms; TTL-only mode: no D4" (decide_flow) | `decide.py:88-93`; `config.yaml` l.6 `max_staleness_ms: 2000` | — | yes |
| D9 key validity before hop auth (decide_flow) | `decide.py:113-117` | l.203 and l.446 list `E_HOP_AUTH` first (listing order) | code yes |
| adapter ":8701", "≤ 30 s", `A_MAC_MISSING`, `A_MAC_BAD`, `A_STALE`, `A_REPLAY`, 403 (architecture) | `config.yaml` l.2; `tools/adapter_app.py:17, 43-59, 86` | §8 l.488 says "older than 30 s"; code also rejects future `ts` (p03 item 13) | yes |
| issuer ":8700 (E5 only)" (architecture) | only `bench/e5_revocation.py:147,152` serves `ports.issuer`; `demo/app.py:29` uses 8720 | — | yes |

p05's other pointers also re-read: `delegate.py:33-39` (`E_PARSE`, `E_ALG`), `agent/runtime.py:72` (`inherit_args(requested, self.policy.scope())`), `eval/harness.py:41-50` (one process holds all keys), `keys.py:30-45` (five secrets, 0700/0600, never overwritten), `demo/bypass.py:58,71`.

## 5. UNVERIFIED after this check

- Who made `d70c65d`, the exclude line and the three gate runs (I1).
- The full suite with p03's files (p03's clone result 1131 passed, 3 skipped was not re-run), the conformance file under the mutants, and the other 18 mutants.
- The C3-allow/C4-deny pairing rows (`GAP.C3allow_C4deny.*`) and the cluster bootstrap rows: re-deriving them needs case keys from `cases.csv`; only internal consistency was checked (41 + 9 = 50; 36 + 8 = 44; 50 + 44 = 94).
- Overleaf compile of `main.tex` and the BibTeX behaviour in I4 (no TeX installed).
- `src_hash()` at HEAD was not run; `fc7aca2a…` at HEAD follows from `gates/G1.ok` (commit `83c58b1`) plus the empty `capauth/`/`config.yaml` diff to `d70c65d`.
