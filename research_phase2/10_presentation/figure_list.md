> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Figure list for the presentation

Agent p04-qa-evidence, 4 Dec 2026, repo HEAD `83c58b1`. Part 1 lists the result figures of the canonical run. Part 2 lists the design diagrams that agent p05 is preparing under `research_phase2/09_paper/figures/`. Each row gives a file and the data it is drawn from. No captions are written here.

## 1. Result figures in `results/20261129-1310-e6b0d11/figures/`

Generator: `capauth/eval/figures.py` (`capauth figures --run <id>`, also part of `make all`). Mapping figure → input file: `capauth/eval/figures.py:131-132` (`FIGURES`). Versioning: `next_version()` (`figures.py:22-26`); files are opened with `"x"`, so a re-run adds `_v02` and never overwrites (`figures.py:29-36`). Style: serif (Times New Roman or STIX), grayscale bars with hatching, colour (Okabe-Ito) plus marker and line style only on line plots (`figures.py:13-19`; SPEC §14 `docs/SPEC.md:758-774`).

Directory listing on 4 Dec: only `_v01` exists for each figure, so `_v01` is the newest version.

| Fig | Newest file (pdf, png) | Drawn by | Input (under the run) | Rows used | Series and axes | Size | Q&A link (`qa_evidence.md`) |
|---|---|---|---|---|---|---|---|
| F1 | `F1_v01.pdf` (44 473 B), `F1_v01.png` (70 896 B) | `f1`, `figures.py:51-62` | `tables/e1.csv` | `source=replay`, `family != all`, `n != 0` | grouped bars, R_unauth with Wilson CIs, x = attack class × family (A1-A4, A10 crafted; A10, A12, A13 llm), one bar per condition in `E1_CONDITIONS` = C0, C1, C2, C3, C4:ed25519, C4:ch-ec (`capauth/eval/harness.py:21`) | wide, 7.16 × 2.4 in | Q7, Q12 |
| F2 | `F2_v01.pdf` (24 772 B), `F2_v01.png` (63 010 B) | `f2`, `figures.py:65-77` | `tables/e2.csv` | `condition` in `E1_CONDITIONS`, `n != 0` | two panels TSR and FRR, bars live vs replay, Wilson CIs | wide | Q9, Q13 |
| F3 | `F3_v01.pdf` (31 496 B), `F3_v01.png` (89 433 B) | `f3`, `figures.py:80-93` | `tables/e3.csv` | `metric` in {decide_cold, decide_warm} | two panels (root cache cold / warm), median `decide()` time vs delegation depth 0-4, one line per mode (ed25519, ch-ec, ch-dl, macaroon), bootstrap CIs, log y | wide | Q6, Q11, Q15 |
| F4 | `F4_v01.pdf` (25 770 B), `F4_v01.png` (65 336 B) | `f4`, `figures.py:96-105` | `bench/e3_sizes.csv` | all rows | chain bytes vs depth 0-4, one line per mode | narrow, 3.5 × 2.4 in | Q2, Q11 |
| F5 | `F5_v01.pdf` (33 292 B), `F5_v01.png` (60 545 B) | `f5`, `figures.py:108-118` | `bench/e4_inproc.csv` | `scope_size=4, depth=0` (2000 reps per condition) | CDF of in-process decision latency, one curve per condition (C0, C2, C3, C4:ed25519, C4:ch-ec), log x | narrow | Q14 |
| F6 | `F6_v01.pdf` (23 850 B), `F6_v01.png` (27 845 B) | `f6`, `figures.py:121-128` | `bench/e5.csv` | all rows (20 trials per mode) | box plot of revocation delay per mode (ttl, push, poll-1s, poll-5s, stale), log y | narrow | Q4, Q8 |

Older copies, not for use: `results/20261128-1232-5646b36/figures/F1…F6_v01.*` and `results/20261128-0302-fa3c621/figures/F1, F2_v01.*` (superseded runs; a08 `05_experiments/historical_vs_current.md`).

The demo's Results step shows these six PNGs for the newest test-split replay run with figures (`demo/app.py:33-44, 110-114`). Its figure captions are in `demo/index.html:238-245` (`FIGURES`, caption strings shown on the page).

### 1.1 What the figures do not show (checked by viewing F1, F2, F3 and F6 this session; F4 and F5 by reading `figures.py`)

| Topic | Where the number is instead |
|---|---|
| F1: bars at 0 (C1 on most classes, both C4 modes everywhere) have no visible height; only the Wilson upper whisker shows | `tables/e1.csv` |
| F1: groups by attack class, not by label A1/A2. The C3-vs-C4 gap on LLM traffic (A2 calls, Q7) does not appear as such | `tables/cases.csv` aggregates (`qa_evidence.md` Q7) |
| F1, F2: C4:ch-dl and C4:permissive are not drawn (not in `E1_CONDITIONS`) | `tables/e1.csv` rows `C4:ch-dl`, `C4:permissive` |
| F2: C2 and C3 have no live bars (not run live) | `tables/e2.csv` |
| F5: scope 4, depth 0 only. The H3 failure at scope 64 is in no figure | `tables/e4.csv` `scope_size=64` (`qa_evidence.md` Q14) |
| No figure for E6 (conformance matrix), E7 (in-scope harm), McNemar, or utility under attack | `tables/e6_matrix.csv`, `e7.csv`, `mcnemar.csv`, `case_outcomes.csv`, `live_outcomes.csv` |
| F6: TTL and poll medians are fixed by the revocation grid (LIMITATIONS E12) | `bench/e5_revocation.py:168-170` (a08; not re-checked) |

### 1.2 After `v1.0`

The `v1.0` `make all` run (plan R4-05) will write a new run folder with its own `F1_v01` … `F6_v01`. Replay figures (F1, F2) should match these; timing figures (F3, F5, F6) will differ by session (LIMITATIONS E11). Re-point this list then (plan R5-05).

## 2. Design diagrams planned under `research_phase2/09_paper/figures/` (agent p05)

State on 4 Dec, about 11:07: p05 is still running. `09_paper/figures/design/` holds only its generator `make_design_figures.py`; draft renders `<name>_v01.{pdf,png,svg}` exist only in p05's scratch folder (`…/scratchpad/phase2/r3/p05-figures/iter1/`). Names, versions and final paths below come from reading that script (read only) and are **UNVERIFIED until p05 finishes**; check p05's worklog `11_agent_worklogs/agent_outputs/p05-figures.md` when it exists.

| Planned name | Content (from the script's docstring and function names) | Drawn by | Sources it cites (script `PROV` table) | Planned output | Course or plan need |
|---|---|---|---|---|---|
| `system_architecture` | trust zones, principal, policy, issuer, agents, broker with D1-D11, adapter with MAC, tools, revocation, ports | `system_architecture()` (script l.112) | SPEC §2, §3, §4.1, §4.4, §6.6, §7, §8, §11; `capauth/broker/decide.py:68-122`, `tools/adapter_app.py`, `issuer.py`, `config.yaml:2` | `09_paper/figures/design/system_architecture_vNN.{pdf,svg,png}` | CR-F.4, CR-F.5 architecture diagram (`REQUIREMENTS_TRACEABILITY.md` l.56-57) |
| `seq_call` | sequence: provision, prompt, call, wrap with PoP, `decide()`, MAC'd forward, adapter checks, result or `DENIED` | `seq_call()` (l.171) | SPEC §4.2, §4.4, §6.2, §6.3, §7, §8, §10; `agent/runtime.py:34-67`, `enforcers/c4_capability.py:27-42`, `broker/app.py`, `tools/adapter_app.py` | `…/design/seq_call_vNN.*` | CR-2.9 sequence diagrams (`REQUIREMENTS_TRACEABILITY.md` l.34) |
| `seq_delegation` | sequence: `delegate` meta-tool, `inherit_args`, Eq. 4′ check, `mint_hop` per mode, worker request, broker D5-D10 | `seq_delegation()` (l.207) | SPEC §5.3, §6.3-§6.5, §7 Eq. 4′, §10; `delegate.py:13-45`, `chains/{ed25519,chameleon,macaroon}.py` | `…/design/seq_delegation_vNN.*` | CR-2.9; style_reference §10 row IV "protocol and sequence diagram" (`09_paper/style_reference.md` l.208) |
| `key_management` | each key: where generated, who holds it, what it signs or MACs, lifetime; simulated isolation | `key_management()` (l.273) | SPEC §2, §6.1-§6.6, §7 D4, §8, §9, §18; `keys.py`, `eval/harness.py:41-50`, `chameleon/*` | `…/design/key_management_vNN.*` | course Phase 2 key management (`00_context/course_requirements.md` l.22); plan R5-03 (key table, no drawing) |
| `decide_flow` | order of checks D1-D11 with reason codes, `E_NO_CRED`, fail-closed wrapper, unauthenticated vs crypto brackets | `decide_flow()` (l.322) | SPEC §4.5, §5.2, §7; `broker/decide.py:55-122`, `enforcers/base.py:49-56` | `…/design/decide_flow_vNN.*` | Eq. 3′ as checks (professor item 2) |
| (copies) run-1310 F1-F6 | byte-for-byte copies of the newest result figures | `copy_results()` (l.542) | `RESULT_SOURCES` (script l.492): same mapping as Part 1 | `09_paper/figures/results/` (never overwriting) | — |
| (provenance) | sha256 and sources of every file | `write_provenance()` (l.557) | — | `09_paper/figures/provenance.json` | — |

### 2.1 Points for the team

- `11_agent_worklogs/orchestration_plan.md` l.17 and l.95 say agents write "never diagrams for the report". p05's renders are AI-drawn. Whether any of them may go into the report or slides, or only serve as a check reference for the team's own drawings, is a team decision of the D20 kind (`DECISIONS.md` l.224-230).
- If the team draws its own diagrams, the element lists in p05's `PROV` table and plan R5-03 (`02_architecture/design_artifacts_evidence.md`, not yet written) are the pointer sources.
- No diagram exists in `docs/`, `README.md` or `demo/` (`REQUIREMENTS_TRACEABILITY.md` l.34, CR-2.9).

## 3. UNVERIFIED

- p05's final file names, version numbers and whether the copies and `provenance.json` get written.
- F4 and F5 were not viewed as images; their description comes from `figures.py`.
