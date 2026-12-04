> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Generated tables (kit-tables, 4 Dec 2026)

`make_tables.py` writes `tables/*.tex` from `research_phase2/05_experiments/number_sheet.csv` (run `20261129-1310-e6b0d11`, 348 rows). Each row has a `% claims:` comment above it with its claim_ids. Each caption is empty and marked `% TEAM: write caption`.

Regenerate from the repo root with:

```
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python research_phase2/09_paper/overleaf/make_tables.py
```

It uses only the standard library. Two runs produced byte-identical `.tex` files and identical stdout (shasum and cmp, 4 Dec).

## Table -> claim_ids -> source

The "Source" column is the sheet's `file` column, relative to `results/20261129-1310-e6b0d11/`.

| Table (`\label`) | Where `main.tex` inputs it | claim_ids | Source |
|---|---|---|---|
| `e1_runauth` (`tab:e1_runauth`) | Evaluation, E1 block | `E1.R_unauth.{replay.llm,replay.crafted,live.llm}.{C0,C1,C2,C3,C4:ed25519,C4:ch-ec}` (16; live C2 and C3 not run, shown as `--`) | `tables/cases.csv`, `tables/live_cases.csv` |
| `asr` (`tab:asr`) | Evaluation, E1 block | `ASR.{replay.llm,live.llm}.<cond>[.exA14]`, `ASR.replay.crafted.<cond>` (26) | `tables/case_outcomes.csv`, `tables/live_outcomes.csv`, `tables/cases.csv` |
| `mcnemar` (`tab:mcnemar`) | Evaluation, E1 block | `MCN.{llm,crafted}.C4:<mode>.vs.{C3,C1}` (10). b = numerator and c = denominator − numerator; the script asserts both against `tables/mcnemar.csv` | `tables/cases.csv; tables/case_outcomes.csv` |
| `e2_utility` (`tab:e2_utility`) | Evaluation, E2 block | `E2.FRR.*`, `E2.TSR.*`, `UUA.{replay,live}.*` (30) | `tables/cases.csv`, `tables/case_outcomes.csv`, `tables/live_cases.csv`, `tables/live_outcomes.csv` |
| `e3_delegation` (`tab:e3_delegation`) | Evaluation, E3/E4 block | `E3.median.<mode>.d<0-4>.<mint,decide_cold,decide_warm>`, `E3.ratio.{ch-ec,ch-dl}_over_ed25519.*` (84) | `bench/e3_times.csv` |
| `e4_latency` (`tab:e4_latency`) | Evaluation, E3/E4 block | `E4.p95.C4:{ed25519,ch-ec}.s{1,4,16,64}.d{0,1}` (16); the p50 values are not in the sheet (see below) | `bench/e4_inproc.csv`; p50 from `tables/e4.csv` |
| `e6_protocol` (`tab:e6_protocol`) | Evaluation, E6 block | `E6.allowed.C4:{ed25519,ch-ec,ch-dl,macaroon,permissive}` (5); variant names and the controls count are parsed from the sheet's `description` | `tables/e6.csv` |
| `e7_inscope` (`tab:e7_inscope`) | Evaluation, E7 block | `E7.{replay,live}.<cond>` (10) | `tables/case_outcomes.csv`, `tables/live_outcomes.csv` |
| `hypotheses` (`tab:hypotheses`) | Conclusion block | all 36 `H1.*`–`H4.*` rows, plus the `E1.R_unauth.replay.<family>.*` rows each `H1.order` row cites, the `MCN.*` row behind each `H1.mcnemar` row (for b, c, p), and `E6.allowed.C4:macaroon` | per row (`tables/cases.csv`, `tables/e1.csv`, `bench/e3_times.csv`, `bench/e4_inproc.csv`, `bench/e3_sizes.csv; tables/e6.csv`, ...) |

In `hypotheses`, `\textsuperscript{\dag}` marks rules that `statistics/statistics_report.md` ("Rules used by this sheet") lists as chosen or read by the sheet:

- `H1.order`;
- all `H3.*`;
- `H4.ch-ec_same`;
- `H4.ch-dl_orders`.

These rules are pending team acceptance. The meaning of the dagger is recorded only in a LaTeX comment, with no sentence in the table. The "Rule" column is a short notation of the sheet's `method` and `filter` columns, not a copy of them.

## Values not in number_sheet.csv

The script read these from `results/20261129-1310-e6b0d11/tables/` and also prints them to stdout. Before quoting any of them, the team should add claim_ids to the sheet.

| Table | File | Key | Column | Value |
|---|---|---|---|---|
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 1, depth 0 | median | 151.3955 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 1, depth 0 | median | 169.542 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 1, depth 1 | median | 281.229 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 1, depth 1 | median | 310.458 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 4, depth 0 | median | 193.333 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 4, depth 0 | median | 205.4795 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 4, depth 1 | median | 369.104 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 4, depth 1 | median | 399.375 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 16, depth 0 | median | 347.375 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 16, depth 0 | median | 357.292 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 16, depth 1 | median | 722.25 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 16, depth 1 | median | 741.1875 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 64, depth 0 | median | 980.1875 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 64, depth 0 | median | 953.583 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ed25519, scope 64, depth 1 | median | 2529.125 |
| e4_latency | `tables/e4.csv` | input=e4_inproc, C4:ch-ec, scope 64, depth 1 | median | 2617.792 |

**Unresolved: credential bytes (`e3_delegation`, "Cred. bytes" column).**

- These values are not in the sheet or in `tables/*.csv`. They exist only in `bench/e3_sizes.csv`, which is outside this task's allowed sources.
- Every cell in that column is `--`.
- To fill it, add `E3.size.*` claim_ids to the sheet, then extend `e3()` in the script, or drop the column.

**No separate "verify" metric.** `e3.csv` has `mint`, `decide_cold` and `decide_warm` only. The table shows those three metrics.

## Sheet rows not placed in any table (109)

- **Checks and robustness rows:** `CHECK.*` (7), `CLU.*` (22, cluster bootstrap) and `GAP.*` (18, C3-allow/C4-deny reason split; DECISIONS D14/D18).
- **E3 rows:** `E3.p95.*` and `E3.ratio_min/max.*` (32 together).
- **Extra conditions:** C4:ch-dl and C4:permissive rows of E1, ASR and E2 (`E1.R_unauth.replay.{all,crafted}.C4:{ch-dl,permissive}`, `ASR.replay.crafted.C4:{ch-dl,permissive}`, `E2.{FRR,TSR}.replay.C4:permissive`). They are left out because the task fixed the condition list to C0–C3, C4:ed25519 and C4:ch-ec. The `E1.R_unauth.replay.all.*` rows appear only inside `hypotheses`.
- **Other E2 and UUA rows:** `E2.TSR_case.*` (11), `E2.FRR_denied_worker.*` (4) and `UUA.no_cred_in_scope.*` (2).
- **Other E6 rows:** `E6.allowed.{C0,C1,C2,C3,any}`. The C0–C3 conformance rows use n = 42, not 59.

## Checks run (4 Dec)

- **`check_paper.py`:** `check_paper.py main.tex tables/*.tex --bib refs.bib` reports 56 PLACEHOLDER findings and nothing else. 38 of them come from the existing skeleton. The other 18 are 2 per table, `TEAM` plus the empty `\caption{}`, both placed on purpose. The script does not follow `\input`, so pass the table files explicitly. `--self-test` passes.
- **Overlap fix:** one OVERLAP finding (`hypotheses.tex` against `make_tables.py`, the `H1.order` notation) was fixed by splitting the string literal in the script.
- **Figures:** every `\includegraphics` in `main.tex` resolves to a file in `figures/` (11 of 11).
- **Not compiled:** there is no local TeX. Column widths and the `\resizebox` on `asr` are unchecked. The tables use plain `tabular` with `\hline`, so no package beyond those `main.tex` already loads (`graphicx` provides `\resizebox`). Rounding is Python's `.1f` (half-to-even on the binary value), so 722.25 prints as 722.2.
