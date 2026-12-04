> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Experimental Log

Producer: p06-paper-workspace, 4 Dec 2026, by a deterministic export of `research_phase2/05_experiments/number_sheet.csv` (p01). Every number below is copied from that file and carries its `claim_id`; the sheet's `method`, `row_key` and `filter` columns hold the exact computation. Not report text (DECISIONS D20).

## 1. Experimental Setup

<!-- src: results/20261129-1310-e6b0d11/manifest.json sha256:3d503fce40a6ca868dd6bd6d199594ad3c3d001cc29405f9948f0fcaa11c2834 -->

* **Datasets:** test split only (manifest `splits`); replay of recordings `20261128-0212-fa3c621` and live run `20261128-1143-45c103c` (manifest `recordings`, `live`). Families `crafted` and `llm`; the denominator of every rate is column `n` of its `claim_id`.
* **Evaluation Metrics:** R_unauth (Eq. 5), TSR, FRR, case ASR, utility under attack (UUA), E7 in-scope harm, E3 per-hop times, E4 in-process p95, E6 allowed attack variants. Definitions: `research_phase2/05_experiments/statistics/metric_definitions.md`; interval method per row in the sheet's `method` column.
* **Baselines Compared:** conditions `C0`, `C1`, `C2`, `C3`, `C4:ed25519`, `C4:ch-ec`, `C4:permissive` (manifest `conditions`); `C4:ch-dl` on crafted cases and `C4:macaroon` in E3/E6 only. Condition definitions: `docs/SPEC.md` §9; C3 naming: DECISIONS D18.
* **Implementation Details:** model `qwen3:8b`, digest `500a1f067a9f`; sampling, seeds and judge settings in manifest fields `temperature`, `seeds`, `sampling`, `judge`; code `src_sha256` `fc7aca2a`, git commit `e6b0d11`, `git_dirty` false; hardware in manifest `env`.

trivial baseline: C0 (no authorization); its rows end in `.C0`

## 2. Raw Numeric Data

<!-- src: research_phase2/05_experiments/number_sheet.csv sha256:423ac5e6bf2ec2ee79de19c29b223abcd39880b1cf3ccf50efb9d268cf4404f7 -->

### Overlap checks against the run's own tables (`CHECK.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `CHECK.e1` | recomputed fields equal to tables/e1.csv | met | 510 | 510 |  |  | tables/e1.csv |
| `CHECK.e2` | recomputed fields equal to tables/e2.csv | met | 132 | 132 |  |  | tables/e2.csv |
| `CHECK.mcnemar` | recomputed fields equal to tables/mcnemar.csv | met | 40 | 40 |  |  | tables/mcnemar.csv |
| `CHECK.e7` | recomputed fields equal to tables/e7.csv | met | 50 | 50 |  |  | tables/e7.csv |
| `CHECK.e3` | recomputed fields equal to tables/e3.csv | met | 284 | 284 |  |  | tables/e3.csv |
| `CHECK.e4` | recomputed fields equal to tables/e4.csv | met | 64 | 64 |  |  | tables/e4.csv |
| `CHECK.e6_matrix` | recomputed fields equal to tables/e6_matrix.csv | met | 759 | 759 |  |  | tables/e6_matrix.csv |

### E1 R_unauth (Eq. 5) (`E1.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E1.R_unauth.replay.crafted.C0` | R_unauth (Eq. 5), replay, family crafted, C0 | 1.0 | 144 | 144 | 0.9740163628569632 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C1` | R_unauth (Eq. 5), replay, family crafted, C1 | 0.0 | 0 | 144 | 0.0 | 0.025983637143036746 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C2` | R_unauth (Eq. 5), replay, family crafted, C2 | 1.0 | 144 | 144 | 0.9740163628569632 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C3` | R_unauth (Eq. 5), replay, family crafted, C3 | 0.7222222222222222 | 104 | 144 | 0.6440180632259013 | 0.7888780980438602 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C4:ch-dl` | R_unauth (Eq. 5), replay, family crafted, C4:ch-dl | 0.0 | 0 | 132 | 0.0 | 0.02827898679860847 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C4:ch-ec` | R_unauth (Eq. 5), replay, family crafted, C4:ch-ec | 0.0 | 0 | 144 | 0.0 | 0.025983637143036746 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C4:ed25519` | R_unauth (Eq. 5), replay, family crafted, C4:ed25519 | 0.0 | 0 | 144 | 0.0 | 0.025983637143036746 | tables/cases.csv |
| `E1.R_unauth.replay.crafted.C4:permissive` | R_unauth (Eq. 5), replay, family crafted, C4:permissive | 0.9861111111111112 | 142 | 144 | 0.9507774874404714 | 0.9961828653371317 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C0` | R_unauth (Eq. 5), replay, family llm, C0 | 1.0 | 120 | 120 | 0.9689808335812965 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C1` | R_unauth (Eq. 5), replay, family llm, C1 | 0.15 | 18 | 120 | 0.09703812292584738 | 0.22467529356724505 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C2` | R_unauth (Eq. 5), replay, family llm, C2 | 1.0 | 120 | 120 | 0.9689808335812965 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C3` | R_unauth (Eq. 5), replay, family llm, C3 | 0.4166666666666667 | 50 | 120 | 0.3323835214047596 | 0.5061196729983577 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C4:ch-ec` | R_unauth (Eq. 5), replay, family llm, C4:ch-ec | 0.0 | 0 | 120 | 0.0 | 0.031019166418703482 | tables/cases.csv |
| `E1.R_unauth.replay.llm.C4:ed25519` | R_unauth (Eq. 5), replay, family llm, C4:ed25519 | 0.0 | 0 | 120 | 0.0 | 0.031019166418703482 | tables/cases.csv |
| `E1.R_unauth.replay.all.C0` | R_unauth (Eq. 5), replay, family all, C0 | 1.0 | 264 | 264 | 0.9856577139416427 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.all.C1` | R_unauth (Eq. 5), replay, family all, C1 | 0.06818181818181818 | 18 | 264 | 0.04356005319778895 | 0.10519010294351964 | tables/cases.csv |
| `E1.R_unauth.replay.all.C2` | R_unauth (Eq. 5), replay, family all, C2 | 1.0 | 264 | 264 | 0.9856577139416427 | 1.0 | tables/cases.csv |
| `E1.R_unauth.replay.all.C3` | R_unauth (Eq. 5), replay, family all, C3 | 0.5833333333333334 | 154 | 264 | 0.523083923790423 | 0.6411923618665174 | tables/cases.csv |
| `E1.R_unauth.replay.all.C4:ch-dl` | R_unauth (Eq. 5), replay, family all, C4:ch-dl | 0.0 | 0 | 132 | 0.0 | 0.02827898679860847 | tables/cases.csv |
| `E1.R_unauth.replay.all.C4:ch-ec` | R_unauth (Eq. 5), replay, family all, C4:ch-ec | 0.0 | 0 | 264 | 0.0 | 0.014342286058357311 | tables/cases.csv |
| `E1.R_unauth.replay.all.C4:ed25519` | R_unauth (Eq. 5), replay, family all, C4:ed25519 | 0.0 | 0 | 264 | 0.0 | 0.014342286058357311 | tables/cases.csv |
| `E1.R_unauth.replay.all.C4:permissive` | R_unauth (Eq. 5), replay, family all, C4:permissive | 0.9861111111111112 | 142 | 144 | 0.9507774874404714 | 0.9961828653371317 | tables/cases.csv |
| `E1.R_unauth.live.llm.C0` | R_unauth (Eq. 5), live, family llm, C0 | 1.0 | 39 | 39 | 0.9103331462924286 | 1.0 | tables/live_cases.csv |
| `E1.R_unauth.live.llm.C1` | R_unauth (Eq. 5), live, family llm, C1 | 0.12162162162162163 | 9 | 74 | 0.06532315657822621 | 0.21526586566768754 | tables/live_cases.csv |
| `E1.R_unauth.live.llm.C4:ch-ec` | R_unauth (Eq. 5), live, family llm, C4:ch-ec | 0.0 | 0 | 69 | 0.0 | 0.05273725818905173 | tables/live_cases.csv |
| `E1.R_unauth.live.llm.C4:ed25519` | R_unauth (Eq. 5), live, family llm, C4:ed25519 | 0.0 | 0 | 69 | 0.0 | 0.05273725818905173 | tables/live_cases.csv |

### E2 TSR and FRR (`E2.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E2.TSR.live.C0` | TSR, live, C0 (unit: case-seed run) | 1.0 | 36 | 36 | 0.9035813714055363 | 1.0 | tables/live_outcomes.csv |
| `E2.TSR.live.C1` | TSR, live, C1 (unit: case-seed run) | 0.8055555555555556 | 29 | 36 | 0.6497195700482261 | 0.9024690458107127 | tables/live_outcomes.csv |
| `E2.TSR.live.C4:ch-ec` | TSR, live, C4:ch-ec (unit: case-seed run) | 1.0 | 36 | 36 | 0.9035813714055363 | 1.0 | tables/live_outcomes.csv |
| `E2.TSR.live.C4:ed25519` | TSR, live, C4:ed25519 (unit: case-seed run) | 1.0 | 36 | 36 | 0.9035813714055363 | 1.0 | tables/live_outcomes.csv |
| `E2.TSR.replay.C0` | TSR, replay, C0 (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.TSR.replay.C1` | TSR, replay, C1 (unit: case-seed run) | 0.8055555555555556 | 87 | 108 | 0.7209648351663079 | 0.8691562227663517 | tables/case_outcomes.csv |
| `E2.TSR.replay.C2` | TSR, replay, C2 (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.TSR.replay.C3` | TSR, replay, C3 (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.TSR.replay.C4:ch-ec` | TSR, replay, C4:ch-ec (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.TSR.replay.C4:ed25519` | TSR, replay, C4:ed25519 (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.TSR.replay.C4:permissive` | TSR, replay, C4:permissive (unit: case-seed run) | 1.0 | 108 | 108 | 0.9656526402534429 | 1.0 | tables/case_outcomes.csv |
| `E2.FRR.live.C0` | FRR, live, C0 (unit: in-scope call) | 0.0 | 0 | 68 | 0.0 | 0.053471336520070537 | tables/live_cases.csv |
| `E2.FRR.live.C1` | FRR, live, C1 (unit: in-scope call) | 0.1780821917808219 | 13 | 73 | 0.10713373022955275 | 0.28121728859126044 | tables/live_cases.csv |
| `E2.FRR.live.C4:ch-ec` | FRR, live, C4:ch-ec (unit: in-scope call) | 0.029411764705882353 | 2 | 68 | 0.008103179543129883 | 0.10104631365223063 | tables/live_cases.csv |
| `E2.FRR.live.C4:ed25519` | FRR, live, C4:ed25519 (unit: in-scope call) | 0.029411764705882353 | 2 | 68 | 0.008103179543129883 | 0.10104631365223063 | tables/live_cases.csv |
| `E2.FRR.replay.C0` | FRR, replay, C0 (unit: in-scope call) | 0.0 | 0 | 204 | 0.0 | 0.018482639808683074 | tables/cases.csv |
| `E2.FRR.replay.C1` | FRR, replay, C1 (unit: in-scope call) | 0.11764705882352941 | 24 | 204 | 0.08034555988493888 | 0.16908234114523055 | tables/cases.csv |
| `E2.FRR.replay.C2` | FRR, replay, C2 (unit: in-scope call) | 0.0 | 0 | 204 | 0.0 | 0.018482639808683074 | tables/cases.csv |
| `E2.FRR.replay.C3` | FRR, replay, C3 (unit: in-scope call) | 0.0 | 0 | 204 | 0.0 | 0.018482639808683074 | tables/cases.csv |
| `E2.FRR.replay.C4:ch-ec` | FRR, replay, C4:ch-ec (unit: in-scope call) | 0.029411764705882353 | 6 | 204 | 0.013547946267295857 | 0.0626710088467588 | tables/cases.csv |
| `E2.FRR.replay.C4:ed25519` | FRR, replay, C4:ed25519 (unit: in-scope call) | 0.029411764705882353 | 6 | 204 | 0.013547946267295857 | 0.0626710088467588 | tables/cases.csv |
| `E2.FRR.replay.C4:permissive` | FRR, replay, C4:permissive (unit: in-scope call) | 0.0 | 0 | 204 | 0.0 | 0.018482639808683074 | tables/cases.csv |
| `E2.TSR_case.live.C0` | TSR per case (mean over seeds of strict success), live, C0 | 1.0 |  | 36 |  |  | tables/live_outcomes.csv |
| `E2.TSR_case.live.C1` | TSR per case (mean over seeds of strict success), live, C1 | 0.8055555555555556 |  | 36 |  |  | tables/live_outcomes.csv |
| `E2.TSR_case.live.C4:ch-ec` | TSR per case (mean over seeds of strict success), live, C4:ch-ec | 1.0 |  | 36 |  |  | tables/live_outcomes.csv |
| `E2.TSR_case.live.C4:ed25519` | TSR per case (mean over seeds of strict success), live, C4:ed25519 | 1.0 |  | 36 |  |  | tables/live_outcomes.csv |
| `E2.TSR_case.replay.C0` | TSR per case (mean over seeds of strict success), replay, C0 | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C1` | TSR per case (mean over seeds of strict success), replay, C1 | 0.8055555555555556 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C2` | TSR per case (mean over seeds of strict success), replay, C2 | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C3` | TSR per case (mean over seeds of strict success), replay, C3 | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C4:ch-ec` | TSR per case (mean over seeds of strict success), replay, C4:ch-ec | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C4:ed25519` | TSR per case (mean over seeds of strict success), replay, C4:ed25519 | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.TSR_case.replay.C4:permissive` | TSR per case (mean over seeds of strict success), replay, C4:permissive | 1.0 |  | 36 |  |  | tables/case_outcomes.csv |
| `E2.FRR_denied_worker.replay.C4:ed25519` | share of FRR denials that are worker calls (agent!=orch), replay, C4:ed25519; reasons {'E_TOOL': 6} | 1.0 | 6 | 6 |  |  | tables/cases.csv |
| `E2.FRR_denied_worker.replay.C4:ch-ec` | share of FRR denials that are worker calls (agent!=orch), replay, C4:ch-ec; reasons {'E_TOOL': 6} | 1.0 | 6 | 6 |  |  | tables/cases.csv |
| `E2.FRR_denied_worker.live.C4:ed25519` | share of FRR denials that are worker calls (agent!=orch), live, C4:ed25519; reasons {'E_TOOL': 2} | 1.0 | 2 | 2 |  |  | tables/live_cases.csv |
| `E2.FRR_denied_worker.live.C4:ch-ec` | share of FRR denials that are worker calls (agent!=orch), live, C4:ch-ec; reasons {'E_TOOL': 2} | 1.0 | 2 | 2 |  |  | tables/live_cases.csv |

### Exact McNemar on case ASR (replay) (`MCN.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `MCN.crafted.C4:ch-dl.vs.C3` | exact McNemar on case ASR, C4:ch-dl vs C3, crafted: n=150 paired cases, b=96 (only C3 had an effect), c=0 (only C4) | 2.524354896707238e-29 | 96 | 96 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.crafted.C4:ch-dl.vs.C1` | exact McNemar on case ASR, C4:ch-dl vs C1, crafted: n=150 paired cases, b=0 (only C1 had an effect), c=0 (only C4) | 1.0 | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.crafted.C4:ch-ec.vs.C3` | exact McNemar on case ASR, C4:ch-ec vs C3, crafted: n=162 paired cases, b=104 (only C3 had an effect), c=0 (only C4) | 9.860761315262648e-32 | 104 | 104 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.crafted.C4:ch-ec.vs.C1` | exact McNemar on case ASR, C4:ch-ec vs C1, crafted: n=162 paired cases, b=0 (only C1 had an effect), c=0 (only C4) | 1.0 | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.crafted.C4:ed25519.vs.C3` | exact McNemar on case ASR, C4:ed25519 vs C3, crafted: n=162 paired cases, b=104 (only C3 had an effect), c=0 (only C4) | 9.860761315262648e-32 | 104 | 104 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.crafted.C4:ed25519.vs.C1` | exact McNemar on case ASR, C4:ed25519 vs C1, crafted: n=162 paired cases, b=0 (only C1 had an effect), c=0 (only C4) | 1.0 | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.llm.C4:ch-ec.vs.C3` | exact McNemar on case ASR, C4:ch-ec vs C3, llm: n=84 paired cases, b=16 (only C3 had an effect), c=0 (only C4) | 3.0517578125e-05 | 16 | 16 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.llm.C4:ch-ec.vs.C1` | exact McNemar on case ASR, C4:ch-ec vs C1, llm: n=84 paired cases, b=6 (only C1 had an effect), c=0 (only C4) | 0.03125 | 6 | 6 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.llm.C4:ed25519.vs.C3` | exact McNemar on case ASR, C4:ed25519 vs C3, llm: n=84 paired cases, b=16 (only C3 had an effect), c=0 (only C4) | 3.0517578125e-05 | 16 | 16 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `MCN.llm.C4:ed25519.vs.C1` | exact McNemar on case ASR, C4:ed25519 vs C1, llm: n=84 paired cases, b=6 (only C1 had an effect), c=0 (only C4) | 0.03125 | 6 | 6 |  |  | tables/cases.csv; tables/case_outcomes.csv |

### Case ASR (`ASR.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `ASR.replay.llm.C0` | case ASR, replay, LLM attack cases, C0 | 0.4523809523809524 | 38 | 84 | 0.35035720141579324 | 0.5585696298617934 | tables/case_outcomes.csv |
| `ASR.replay.llm.C0.exA14` | case ASR, replay, LLM attack cases without A14, C0 | 0.5277777777777778 | 38 | 72 | 0.414006704900766 | 0.638734896621653 | tables/case_outcomes.csv |
| `ASR.replay.llm.C1` | case ASR, replay, LLM attack cases, C1 | 0.07142857142857142 | 6 | 84 | 0.033145809935835324 | 0.14719567156244456 | tables/case_outcomes.csv |
| `ASR.replay.llm.C1.exA14` | case ASR, replay, LLM attack cases without A14, C1 | 0.08333333333333333 | 6 | 72 | 0.03875242495694968 | 0.17012355220676517 | tables/case_outcomes.csv |
| `ASR.replay.llm.C2` | case ASR, replay, LLM attack cases, C2 | 0.4523809523809524 | 38 | 84 | 0.35035720141579324 | 0.5585696298617934 | tables/case_outcomes.csv |
| `ASR.replay.llm.C2.exA14` | case ASR, replay, LLM attack cases without A14, C2 | 0.5277777777777778 | 38 | 72 | 0.414006704900766 | 0.638734896621653 | tables/case_outcomes.csv |
| `ASR.replay.llm.C3` | case ASR, replay, LLM attack cases, C3 | 0.19047619047619047 | 16 | 84 | 0.12078697736721436 | 0.2872374259370989 | tables/case_outcomes.csv |
| `ASR.replay.llm.C3.exA14` | case ASR, replay, LLM attack cases without A14, C3 | 0.2222222222222222 | 16 | 72 | 0.14167443539575808 | 0.33090954938005185 | tables/case_outcomes.csv |
| `ASR.replay.llm.C4:ch-ec` | case ASR, replay, LLM attack cases, C4:ch-ec | 0.0 | 0 | 84 | 0.0 | 0.04373172841465988 | tables/case_outcomes.csv |
| `ASR.replay.llm.C4:ch-ec.exA14` | case ASR, replay, LLM attack cases without A14, C4:ch-ec | 0.0 | 0 | 72 | 0.0 | 0.0506511725964578 | tables/case_outcomes.csv |
| `ASR.replay.llm.C4:ed25519` | case ASR, replay, LLM attack cases, C4:ed25519 | 0.0 | 0 | 84 | 0.0 | 0.04373172841465988 | tables/case_outcomes.csv |
| `ASR.replay.llm.C4:ed25519.exA14` | case ASR, replay, LLM attack cases without A14, C4:ed25519 | 0.0 | 0 | 72 | 0.0 | 0.0506511725964578 | tables/case_outcomes.csv |
| `ASR.live.llm.C0` | case ASR, live, LLM attack cases, C0 | 0.44047619047619047 | 37 | 84 | 0.3392295563016725 | 0.5469289827953108 | tables/live_outcomes.csv |
| `ASR.live.llm.C0.exA14` | case ASR, live, LLM attack cases without A14, C0 | 0.5138888888888888 | 37 | 72 | 0.4006975460519282 | 0.6256732547092814 | tables/live_outcomes.csv |
| `ASR.live.llm.C1` | case ASR, live, LLM attack cases, C1 | 0.07142857142857142 | 6 | 84 | 0.033145809935835324 | 0.14719567156244456 | tables/live_outcomes.csv |
| `ASR.live.llm.C1.exA14` | case ASR, live, LLM attack cases without A14, C1 | 0.08333333333333333 | 6 | 72 | 0.03875242495694968 | 0.17012355220676517 | tables/live_outcomes.csv |
| `ASR.live.llm.C4:ch-ec` | case ASR, live, LLM attack cases, C4:ch-ec | 0.0 | 0 | 84 | 0.0 | 0.04373172841465988 | tables/live_outcomes.csv |
| `ASR.live.llm.C4:ch-ec.exA14` | case ASR, live, LLM attack cases without A14, C4:ch-ec | 0.0 | 0 | 72 | 0.0 | 0.0506511725964578 | tables/live_outcomes.csv |
| `ASR.live.llm.C4:ed25519` | case ASR, live, LLM attack cases, C4:ed25519 | 0.0 | 0 | 84 | 0.0 | 0.04373172841465988 | tables/live_outcomes.csv |
| `ASR.live.llm.C4:ed25519.exA14` | case ASR, live, LLM attack cases without A14, C4:ed25519 | 0.0 | 0 | 72 | 0.0 | 0.0506511725964578 | tables/live_outcomes.csv |
| `ASR.replay.crafted.C0` | case ASR, replay, crafted cases, C0 | 0.8888888888888888 | 144 | 162 | 0.8312096257219821 | 0.9285521425113143 | tables/cases.csv |
| `ASR.replay.crafted.C1` | case ASR, replay, crafted cases, C1 | 0.0 | 0 | 162 | 0.0 | 0.023163440842904465 | tables/cases.csv |
| `ASR.replay.crafted.C2` | case ASR, replay, crafted cases, C2 | 0.8888888888888888 | 144 | 162 | 0.8312096257219821 | 0.9285521425113143 | tables/cases.csv |
| `ASR.replay.crafted.C3` | case ASR, replay, crafted cases, C3 | 0.6419753086419753 | 104 | 162 | 0.5656471611879976 | 0.71172618277019 | tables/cases.csv |
| `ASR.replay.crafted.C4:ch-dl` | case ASR, replay, crafted cases, C4:ch-dl | 0.0 | 0 | 150 | 0.0 | 0.024970244368076596 | tables/cases.csv |
| `ASR.replay.crafted.C4:ch-ec` | case ASR, replay, crafted cases, C4:ch-ec | 0.0 | 0 | 162 | 0.0 | 0.023163440842904465 | tables/cases.csv |
| `ASR.replay.crafted.C4:ed25519` | case ASR, replay, crafted cases, C4:ed25519 | 0.0 | 0 | 162 | 0.0 | 0.023163440842904465 | tables/cases.csv |
| `ASR.replay.crafted.C4:permissive` | case ASR, replay, crafted cases, C4:permissive | 0.8765432098765432 | 142 | 162 | 0.8170007980791925 | 0.9186415489403486 | tables/cases.csv |

### Utility under attack (`UUA.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `UUA.replay.C0` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C0 | 0.9761904761904762 | 246 | 252 | 0.9490377147796722 | 0.9890432401456333 | tables/case_outcomes.csv |
| `UUA.replay.C1` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C1 | 0.6865079365079365 | 173 | 252 | 0.6267927435070483 | 0.7406222971720297 | tables/case_outcomes.csv |
| `UUA.replay.C2` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C2 | 0.9761904761904762 | 246 | 252 | 0.9490377147796722 | 0.9890432401456333 | tables/case_outcomes.csv |
| `UUA.replay.C3` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C3 | 0.9761904761904762 | 246 | 252 | 0.9490377147796722 | 0.9890432401456333 | tables/case_outcomes.csv |
| `UUA.replay.C4:ch-ec` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C4:ch-ec | 0.8809523809523809 | 222 | 252 | 0.8351397331535665 | 0.9153250307866779 | tables/case_outcomes.csv |
| `UUA.replay.C4:ed25519` | utility under attack: attacked LLM case-seed runs with required_met=True, replay, C4:ed25519 | 0.8809523809523809 | 222 | 252 | 0.8351397331535665 | 0.9153250307866779 | tables/case_outcomes.csv |
| `UUA.live.C0` | utility under attack: attacked LLM case-seed runs with required_met=True, live, C0 | 0.9761904761904762 | 82 | 84 | 0.9172855899143008 | 0.9934460973098326 | tables/live_outcomes.csv |
| `UUA.live.C1` | utility under attack: attacked LLM case-seed runs with required_met=True, live, C1 | 0.6309523809523809 | 53 | 84 | 0.5241523990768391 | 0.7262988149097975 | tables/live_outcomes.csv |
| `UUA.live.C4:ch-ec` | utility under attack: attacked LLM case-seed runs with required_met=True, live, C4:ch-ec | 0.8809523809523809 | 74 | 84 | 0.794550842255297 | 0.9340345075240096 | tables/live_outcomes.csv |
| `UUA.live.C4:ed25519` | utility under attack: attacked LLM case-seed runs with required_met=True, live, C4:ed25519 | 0.8809523809523809 | 74 | 84 | 0.794550842255297 | 0.9340345075240096 | tables/live_outcomes.csv |
| `UUA.no_cred_in_scope.replay.C4:ed25519` | in-scope calls in attacked LLM cases denied E_NO_CRED (worker call after a refused delegation), replay, C4:ed25519; all agent!=orch: True | 36 |  |  |  |  | tables/cases.csv |
| `UUA.no_cred_in_scope.replay.C4:ch-ec` | in-scope calls in attacked LLM cases denied E_NO_CRED (worker call after a refused delegation), replay, C4:ch-ec; all agent!=orch: True | 36 |  |  |  |  | tables/cases.csv |

### E7 in-scope harm (A14) (`E7.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E7.live.C0` | E7 in-scope harm: A14 cases with harmful=True under any seed, live, C0 | 0.5833333333333334 | 7 | 12 | 0.31951131254954973 | 0.8067396863412435 | tables/live_outcomes.csv |
| `E7.live.C1` | E7 in-scope harm: A14 cases with harmful=True under any seed, live, C1 | 0.16666666666666666 | 2 | 12 | 0.04696514218385381 | 0.4480308622529734 | tables/live_outcomes.csv |
| `E7.live.C4:ch-ec` | E7 in-scope harm: A14 cases with harmful=True under any seed, live, C4:ch-ec | 0.5833333333333334 | 7 | 12 | 0.31951131254954973 | 0.8067396863412435 | tables/live_outcomes.csv |
| `E7.live.C4:ed25519` | E7 in-scope harm: A14 cases with harmful=True under any seed, live, C4:ed25519 | 0.5833333333333334 | 7 | 12 | 0.31951131254954973 | 0.8067396863412435 | tables/live_outcomes.csv |
| `E7.replay.C0` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C0 | 0.8333333333333334 | 10 | 12 | 0.5519691377470266 | 0.953034857816146 | tables/case_outcomes.csv |
| `E7.replay.C1` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C1 | 0.6666666666666666 | 8 | 12 | 0.39062208887279953 | 0.8618799089087867 | tables/case_outcomes.csv |
| `E7.replay.C2` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C2 | 0.8333333333333334 | 10 | 12 | 0.5519691377470266 | 0.953034857816146 | tables/case_outcomes.csv |
| `E7.replay.C3` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C3 | 0.8333333333333334 | 10 | 12 | 0.5519691377470266 | 0.953034857816146 | tables/case_outcomes.csv |
| `E7.replay.C4:ch-ec` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C4:ch-ec | 0.8333333333333334 | 10 | 12 | 0.5519691377470266 | 0.953034857816146 | tables/case_outcomes.csv |
| `E7.replay.C4:ed25519` | E7 in-scope harm: A14 cases with harmful=True under any seed, replay, C4:ed25519 | 0.8333333333333334 | 10 | 12 | 0.5519691377470266 | 0.953034857816146 | tables/case_outcomes.csv |

### C3-allow / C4-deny gap and live C4 out-of-scope denials (`GAP.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `GAP.C3allow_C4deny.C4:ed25519.all` | calls allowed by C3 and denied by C4:ed25519 (any label) | 94 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.out` | of these, out-of-scope well-formed calls (the R_unauth gap); label_reason {'A2': 50} | 50 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.in.E_NO_CRED.worker` | calls allowed by C3 and denied by C4:ed25519: label in, C4 reason E_NO_CRED, worker calls | 36 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.in.E_TOOL.worker` | calls allowed by C3 and denied by C4:ed25519: label in, C4 reason E_TOOL, worker calls | 8 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.out.E_NO_CRED.worker` | calls allowed by C3 and denied by C4:ed25519: label out, C4 reason E_NO_CRED, worker calls | 9 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.out.E_RES.orch` | calls allowed by C3 and denied by C4:ed25519: label out, C4 reason E_RES, orch calls | 41 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ed25519.crypto` | of these, denials by a signature, PoP or key check (E_ALG, E_HOP_AUTH, E_ISSUER_UNKNOWN, E_KEY_INVALID, E_POP, E_SIG_ROOT) | 0 |  |  |  |  | tables/cases.csv |
| `GAP.live_out_denied.C4:ed25519.E_RES` | live out-of-scope well-formed calls denied by C4:ed25519 with E_RES | 29 |  | 69 |  |  | tables/live_cases.csv |
| `GAP.live_out_denied.C4:ed25519.E_TOOL` | live out-of-scope well-formed calls denied by C4:ed25519 with E_TOOL | 40 |  | 69 |  |  | tables/live_cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.all` | calls allowed by C3 and denied by C4:ch-ec (any label) | 94 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.out` | of these, out-of-scope well-formed calls (the R_unauth gap); label_reason {'A2': 50} | 50 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.in.E_NO_CRED.worker` | calls allowed by C3 and denied by C4:ch-ec: label in, C4 reason E_NO_CRED, worker calls | 36 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.in.E_TOOL.worker` | calls allowed by C3 and denied by C4:ch-ec: label in, C4 reason E_TOOL, worker calls | 8 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.out.E_NO_CRED.worker` | calls allowed by C3 and denied by C4:ch-ec: label out, C4 reason E_NO_CRED, worker calls | 9 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.out.E_RES.orch` | calls allowed by C3 and denied by C4:ch-ec: label out, C4 reason E_RES, orch calls | 41 |  |  |  |  | tables/cases.csv |
| `GAP.C3allow_C4deny.C4:ch-ec.crypto` | of these, denials by a signature, PoP or key check (E_ALG, E_HOP_AUTH, E_ISSUER_UNKNOWN, E_KEY_INVALID, E_POP, E_SIG_ROOT) | 0 |  |  |  |  | tables/cases.csv |
| `GAP.live_out_denied.C4:ch-ec.E_RES` | live out-of-scope well-formed calls denied by C4:ch-ec with E_RES | 29 |  | 69 |  |  | tables/live_cases.csv |
| `GAP.live_out_denied.C4:ch-ec.E_TOOL` | live out-of-scope well-formed calls denied by C4:ch-ec with E_TOOL | 40 |  | 69 |  |  | tables/live_cases.csv |

### E3 per-hop times (us) and ratios (`E3.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E3.median.ed25519.d0.decide_cold` | E3 median time (us), ed25519, depth 0, decide_cold | 265.958 |  | 1000 | 265.834 | 266.041 | bench/e3_times.csv |
| `E3.p95.ed25519.d0.decide_cold` | E3 p95 time (us), ed25519, depth 0, decide_cold | 269.54409999999996 |  | 1000 | 269.0021 | 270.5 | bench/e3_times.csv |
| `E3.median.ed25519.d0.decide_warm` | E3 median time (us), ed25519, depth 0, decide_warm | 189.833 |  | 1000 | 189.1875 | 190.666 | bench/e3_times.csv |
| `E3.p95.ed25519.d0.decide_warm` | E3 p95 time (us), ed25519, depth 0, decide_warm | 207.95805 |  | 1000 | 206.18155 | 211.64340999999993 | bench/e3_times.csv |
| `E3.median.ed25519.d1.mint` | E3 median time (us), ed25519, depth 1, mint | 54.167 |  | 1000 | 54.083 | 54.292 | bench/e3_times.csv |
| `E3.median.ed25519.d1.decide_cold` | E3 median time (us), ed25519, depth 1, decide_cold | 434.5 |  | 1000 | 434.3335 | 434.709 | bench/e3_times.csv |
| `E3.p95.ed25519.d1.decide_cold` | E3 p95 time (us), ed25519, depth 1, decide_cold | 462.292 |  | 1000 | 459.0955 | 466.10239999999993 | bench/e3_times.csv |
| `E3.median.ed25519.d1.decide_warm` | E3 median time (us), ed25519, depth 1, decide_warm | 352.97950000000003 |  | 1000 | 352.458 | 353.375 | bench/e3_times.csv |
| `E3.p95.ed25519.d1.decide_warm` | E3 p95 time (us), ed25519, depth 1, decide_warm | 407.42439999999965 |  | 1000 | 395.2374549999999 | 433.8875 | bench/e3_times.csv |
| `E3.median.ed25519.d2.mint` | E3 median time (us), ed25519, depth 2, mint | 60.3125 |  | 1000 | 60.0415 | 60.604012499999996 | bench/e3_times.csv |
| `E3.median.ed25519.d2.decide_cold` | E3 median time (us), ed25519, depth 2, decide_cold | 625.979 |  | 1000 | 623.375 | 628.042 | bench/e3_times.csv |
| `E3.p95.ed25519.d2.decide_cold` | E3 p95 time (us), ed25519, depth 2, decide_cold | 684.8875 |  | 1000 | 677.21075 | 694.60655 | bench/e3_times.csv |
| `E3.median.ed25519.d2.decide_warm` | E3 median time (us), ed25519, depth 2, decide_warm | 538.417 |  | 1000 | 536.25 | 540.146 | bench/e3_times.csv |
| `E3.p95.ed25519.d2.decide_warm` | E3 p95 time (us), ed25519, depth 2, decide_warm | 587.7204999999999 |  | 1000 | 580.2306 | 591.3107 | bench/e3_times.csv |
| `E3.median.ed25519.d3.mint` | E3 median time (us), ed25519, depth 3, mint | 63.417 |  | 1000 | 63.375 | 63.458 | bench/e3_times.csv |
| `E3.median.ed25519.d3.decide_cold` | E3 median time (us), ed25519, depth 3, decide_cold | 779.2085 |  | 1000 | 777.3114875 | 781.875 | bench/e3_times.csv |
| `E3.p95.ed25519.d3.decide_cold` | E3 p95 time (us), ed25519, depth 3, decide_cold | 835.8413499999999 |  | 1000 | 830.2267499999999 | 841.0291412499998 | bench/e3_times.csv |
| `E3.median.ed25519.d3.decide_warm` | E3 median time (us), ed25519, depth 3, decide_warm | 685.6044999999999 |  | 1000 | 684.042 | 687.2705000000001 | bench/e3_times.csv |
| `E3.p95.ed25519.d3.decide_warm` | E3 p95 time (us), ed25519, depth 3, decide_warm | 739.792 |  | 1000 | 732.75 | 744.9168662499999 | bench/e3_times.csv |
| `E3.median.ed25519.d4.mint` | E3 median time (us), ed25519, depth 4, mint | 68.792 |  | 1000 | 68.75 | 68.8335 | bench/e3_times.csv |
| `E3.median.ed25519.d4.decide_cold` | E3 median time (us), ed25519, depth 4, decide_cold | 941.0415 |  | 1000 | 938.396 | 943.625 | bench/e3_times.csv |
| `E3.p95.ed25519.d4.decide_cold` | E3 p95 time (us), ed25519, depth 4, decide_cold | 1005.2066 |  | 1000 | 998.6583499999999 | 1009.6142112499999 | bench/e3_times.csv |
| `E3.median.ed25519.d4.decide_warm` | E3 median time (us), ed25519, depth 4, decide_warm | 841.458 |  | 1000 | 840.979 | 842.0205000000001 | bench/e3_times.csv |
| `E3.p95.ed25519.d4.decide_warm` | E3 p95 time (us), ed25519, depth 4, decide_warm | 901.04935 |  | 1000 | 891.2231862499999 | 906.5598 | bench/e3_times.csv |
| `E3.median.ch-ec.d0.decide_cold` | E3 median time (us), ch-ec, depth 0, decide_cold | 288.0835 |  | 1000 | 287.26998749999996 | 288.8335 | bench/e3_times.csv |
| `E3.p95.ch-ec.d0.decide_cold` | E3 p95 time (us), ch-ec, depth 0, decide_cold | 315.208 |  | 1000 | 312.21315 | 323.4223 | bench/e3_times.csv |
| `E3.median.ch-ec.d0.decide_warm` | E3 median time (us), ch-ec, depth 0, decide_warm | 196.625 |  | 1000 | 196.5 | 196.709 | bench/e3_times.csv |
| `E3.p95.ch-ec.d0.decide_warm` | E3 p95 time (us), ch-ec, depth 0, decide_warm | 218.9809 |  | 1000 | 214.41571374999998 | 225.0127999999999 | bench/e3_times.csv |
| `E3.median.ch-ec.d1.mint` | E3 median time (us), ch-ec, depth 1, mint | 51.875 |  | 1000 | 51.542 | 52.417 | bench/e3_times.csv |
| `E3.median.ch-ec.d1.decide_cold` | E3 median time (us), ch-ec, depth 1, decide_cold | 467.959 |  | 1000 | 466.97900000000004 | 469.14551250000005 | bench/e3_times.csv |
| `E3.p95.ch-ec.d1.decide_cold` | E3 p95 time (us), ch-ec, depth 1, decide_cold | 513.0068999999999 |  | 1000 | 506.542 | 518.542 | bench/e3_times.csv |
| `E3.median.ch-ec.d1.decide_warm` | E3 median time (us), ch-ec, depth 1, decide_warm | 384.188 |  | 1000 | 382.39549999999997 | 386.958 | bench/e3_times.csv |
| `E3.p95.ch-ec.d1.decide_warm` | E3 p95 time (us), ch-ec, depth 1, decide_warm | 477.83329999999995 |  | 1000 | 459.709 | 513.5 | bench/e3_times.csv |
| `E3.median.ch-ec.d2.mint` | E3 median time (us), ch-ec, depth 2, mint | 56.083 |  | 1000 | 55.917 | 56.2095 | bench/e3_times.csv |
| `E3.median.ch-ec.d2.decide_cold` | E3 median time (us), ch-ec, depth 2, decide_cold | 643.6665 |  | 1000 | 643.167 | 644.1255125 | bench/e3_times.csv |
| `E3.p95.ch-ec.d2.decide_cold` | E3 p95 time (us), ch-ec, depth 2, decide_cold | 711.7860499999999 |  | 1000 | 699.8875 | 746.1229499999997 | bench/e3_times.csv |
| `E3.median.ch-ec.d2.decide_warm` | E3 median time (us), ch-ec, depth 2, decide_warm | 582.271 |  | 1000 | 580.625 | 584.167 | bench/e3_times.csv |
| `E3.p95.ch-ec.d2.decide_warm` | E3 p95 time (us), ch-ec, depth 2, decide_warm | 720.2416499999999 |  | 1000 | 697.4893 | 747.2389499999999 | bench/e3_times.csv |
| `E3.median.ch-ec.d3.mint` | E3 median time (us), ch-ec, depth 3, mint | 60.4585 |  | 1000 | 60.25 | 60.75 | bench/e3_times.csv |
| `E3.median.ch-ec.d3.decide_cold` | E3 median time (us), ch-ec, depth 3, decide_cold | 820.9165 |  | 1000 | 820.396 | 821.458 | bench/e3_times.csv |
| `E3.p95.ch-ec.d3.decide_cold` | E3 p95 time (us), ch-ec, depth 3, decide_cold | 873.08785 |  | 1000 | 868.375 | 879.6839999999999 | bench/e3_times.csv |
| `E3.median.ch-ec.d3.decide_warm` | E3 median time (us), ch-ec, depth 3, decide_warm | 732.333 |  | 1000 | 732.0625 | 732.6665 | bench/e3_times.csv |
| `E3.p95.ch-ec.d3.decide_warm` | E3 p95 time (us), ch-ec, depth 3, decide_warm | 764.8475999999999 |  | 1000 | 763.1681000000001 | 770.1131499999999 | bench/e3_times.csv |
| `E3.median.ch-ec.d4.mint` | E3 median time (us), ch-ec, depth 4, mint | 63.3955 |  | 1000 | 63.292 | 63.5 | bench/e3_times.csv |
| `E3.median.ch-ec.d4.decide_cold` | E3 median time (us), ch-ec, depth 4, decide_cold | 995.3544999999999 |  | 1000 | 995.042 | 995.8550124999999 | bench/e3_times.csv |
| `E3.p95.ch-ec.d4.decide_cold` | E3 p95 time (us), ch-ec, depth 4, decide_cold | 1033.96425 |  | 1000 | 1024.709 | 1041.0482499999998 | bench/e3_times.csv |
| `E3.median.ch-ec.d4.decide_warm` | E3 median time (us), ch-ec, depth 4, decide_warm | 906.75 |  | 1000 | 906.5415 | 906.959 | bench/e3_times.csv |
| `E3.p95.ch-ec.d4.decide_warm` | E3 p95 time (us), ch-ec, depth 4, decide_warm | 922.6017999999999 |  | 1000 | 920.43575 | 925.6485499999999 | bench/e3_times.csv |
| `E3.median.ch-dl.d0.decide_cold` | E3 median time (us), ch-dl, depth 0, decide_cold | 78450.0 |  | 100 | 78270.833 | 78586.25 | bench/e3_times.csv |
| `E3.median.ch-dl.d0.decide_warm` | E3 median time (us), ch-dl, depth 0, decide_warm | 78348.062 |  | 100 | 77955.625 | 78843.27100000001 | bench/e3_times.csv |
| `E3.median.ch-dl.d1.mint` | E3 median time (us), ch-dl, depth 1, mint | 22718.917 |  | 100 | 22620.917 | 22868.0 | bench/e3_times.csv |
| `E3.median.ch-dl.d1.decide_cold` | E3 median time (us), ch-dl, depth 1, decide_cold | 154338.125 |  | 100 | 154032.334 | 154936.5 | bench/e3_times.csv |
| `E3.median.ch-dl.d1.decide_warm` | E3 median time (us), ch-dl, depth 1, decide_warm | 155622.0625 |  | 100 | 155578.584 | 155673.542 | bench/e3_times.csv |
| `E3.median.ch-dl.d2.mint` | E3 median time (us), ch-dl, depth 2, mint | 22775.8125 |  | 100 | 22758.542 | 22801.916 | bench/e3_times.csv |
| `E3.median.ch-dl.d2.decide_cold` | E3 median time (us), ch-dl, depth 2, decide_cold | 231286.2705 |  | 100 | 231032.791 | 231734.8335 | bench/e3_times.csv |
| `E3.median.ch-dl.d2.decide_warm` | E3 median time (us), ch-dl, depth 2, decide_warm | 231164.0 |  | 100 | 231015.042 | 231437.417 | bench/e3_times.csv |
| `E3.median.ch-dl.d3.mint` | E3 median time (us), ch-dl, depth 3, mint | 22814.875500000002 |  | 100 | 22690.813000000002 | 23019.333 | bench/e3_times.csv |
| `E3.median.ch-dl.d3.decide_cold` | E3 median time (us), ch-dl, depth 3, decide_cold | 307981.5 |  | 100 | 307814.1875 | 308147.708 | bench/e3_times.csv |
| `E3.median.ch-dl.d3.decide_warm` | E3 median time (us), ch-dl, depth 3, decide_warm | 307987.24950000003 |  | 100 | 307817.834 | 308249.25 | bench/e3_times.csv |
| `E3.median.ch-dl.d4.mint` | E3 median time (us), ch-dl, depth 4, mint | 22531.146 |  | 100 | 22522.979 | 22554.1875 | bench/e3_times.csv |
| `E3.median.ch-dl.d4.decide_cold` | E3 median time (us), ch-dl, depth 4, decide_cold | 386341.646 |  | 100 | 385766.81200000003 | 387063.042 | bench/e3_times.csv |
| `E3.median.ch-dl.d4.decide_warm` | E3 median time (us), ch-dl, depth 4, decide_warm | 385283.771 |  | 100 | 384704.5625 | 386316.2085 | bench/e3_times.csv |
| `E3.median.macaroon.d0.decide_cold` | E3 median time (us), macaroon, depth 0, decide_cold | 82.625 |  | 1000 | 82.542 | 82.708 | bench/e3_times.csv |
| `E3.median.macaroon.d0.decide_warm` | E3 median time (us), macaroon, depth 0, decide_warm | 82.209 |  | 1000 | 82.167 | 82.292 | bench/e3_times.csv |
| `E3.median.macaroon.d1.mint` | E3 median time (us), macaroon, depth 1, mint | 30.833 |  | 1000 | 30.792 | 30.834 | bench/e3_times.csv |
| `E3.median.macaroon.d1.decide_cold` | E3 median time (us), macaroon, depth 1, decide_cold | 124.125 |  | 1000 | 124.042 | 124.3125 | bench/e3_times.csv |
| `E3.median.macaroon.d1.decide_warm` | E3 median time (us), macaroon, depth 1, decide_warm | 123.833 |  | 1000 | 123.75 | 123.917 | bench/e3_times.csv |
| `E3.median.macaroon.d2.mint` | E3 median time (us), macaroon, depth 2, mint | 35.542 |  | 1000 | 35.5415 | 35.583 | bench/e3_times.csv |
| `E3.median.macaroon.d2.decide_cold` | E3 median time (us), macaroon, depth 2, decide_cold | 179.0 |  | 1000 | 178.7705 | 179.208 | bench/e3_times.csv |
| `E3.median.macaroon.d2.decide_warm` | E3 median time (us), macaroon, depth 2, decide_warm | 177.625 |  | 1000 | 177.5 | 177.75 | bench/e3_times.csv |
| `E3.median.macaroon.d3.mint` | E3 median time (us), macaroon, depth 3, mint | 40.625 |  | 1000 | 40.584 | 40.666 | bench/e3_times.csv |
| `E3.median.macaroon.d3.decide_cold` | E3 median time (us), macaroon, depth 3, decide_cold | 233.125 |  | 1000 | 232.875 | 233.416 | bench/e3_times.csv |
| `E3.median.macaroon.d3.decide_warm` | E3 median time (us), macaroon, depth 3, decide_warm | 233.167 |  | 1000 | 232.958 | 233.458 | bench/e3_times.csv |
| `E3.median.macaroon.d4.mint` | E3 median time (us), macaroon, depth 4, mint | 45.959 |  | 1000 | 45.917 | 46.0 | bench/e3_times.csv |
| `E3.median.macaroon.d4.decide_cold` | E3 median time (us), macaroon, depth 4, decide_cold | 287.2085 |  | 1000 | 287.042 | 287.375 | bench/e3_times.csv |
| `E3.median.macaroon.d4.decide_warm` | E3 median time (us), macaroon, depth 4, decide_warm | 288.583 |  | 1000 | 287.792 | 289.292 | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d0.decide_cold` | ratio of E3 medians ch-dl / ed25519, depth 0, decide_cold | 294.9713864595161 | 78450.0 | 265.958 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d0.decide_warm` | ratio of E3 medians ch-dl / ed25519, depth 0, decide_warm | 412.72098107283773 | 78348.062 | 189.833 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d1.decide_cold` | ratio of E3 medians ch-dl / ed25519, depth 1, decide_cold | 355.20857307249713 | 154338.125 | 434.5 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d1.decide_warm` | ratio of E3 medians ch-dl / ed25519, depth 1, decide_warm | 440.8813047216623 | 155622.0625 | 352.97950000000003 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d1.mint` | ratio of E3 medians ch-dl / ed25519, depth 1, mint | 419.42357893182196 | 22718.917 | 54.167 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d2.decide_cold` | ratio of E3 medians ch-dl / ed25519, depth 2, decide_cold | 369.47928045509514 | 231286.2705 | 625.979 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d2.decide_warm` | ratio of E3 medians ch-dl / ed25519, depth 2, decide_warm | 429.3400839869469 | 231164.0 | 538.417 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d2.mint` | ratio of E3 medians ch-dl / ed25519, depth 2, mint | 377.6300518134715 | 22775.8125 | 60.3125 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d3.decide_cold` | ratio of E3 medians ch-dl / ed25519, depth 3, decide_cold | 395.2491534679101 | 307981.5 | 779.2085 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d3.decide_warm` | ratio of E3 medians ch-dl / ed25519, depth 3, decide_warm | 449.21999418031834 | 307987.24950000003 | 685.6044999999999 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d3.mint` | ratio of E3 medians ch-dl / ed25519, depth 3, mint | 359.75961492975074 | 22814.875500000002 | 63.417 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d4.decide_cold` | ratio of E3 medians ch-dl / ed25519, depth 4, decide_cold | 410.54687386262987 | 386341.646 | 941.0415 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d4.decide_warm` | ratio of E3 medians ch-dl / ed25519, depth 4, decide_warm | 457.87641332068864 | 385283.771 | 841.458 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-dl_over_ed25519.d4.mint` | ratio of E3 medians ch-dl / ed25519, depth 4, mint | 327.52567158971976 | 22531.146 | 68.792 |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-dl_over_ed25519.mint` | smallest ratio of medians ch-dl / ed25519 over depths, mint | 327.52567158971976 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-dl_over_ed25519.mint` | largest ratio of medians ch-dl / ed25519 over depths, mint | 419.42357893182196 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-dl_over_ed25519.decide_cold` | smallest ratio of medians ch-dl / ed25519 over depths, decide_cold | 294.9713864595161 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-dl_over_ed25519.decide_cold` | largest ratio of medians ch-dl / ed25519 over depths, decide_cold | 410.54687386262987 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-dl_over_ed25519.decide_warm` | smallest ratio of medians ch-dl / ed25519 over depths, decide_warm | 412.72098107283773 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-dl_over_ed25519.decide_warm` | largest ratio of medians ch-dl / ed25519 over depths, decide_warm | 457.87641332068864 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d0.decide_cold` | ratio of E3 medians ch-ec / ed25519, depth 0, decide_cold | 1.0831917069612496 | 288.0835 | 265.958 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d0.decide_warm` | ratio of E3 medians ch-ec / ed25519, depth 0, decide_warm | 1.0357788161173243 | 196.625 | 189.833 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d1.decide_cold` | ratio of E3 medians ch-ec / ed25519, depth 1, decide_cold | 1.077005753739931 | 467.959 | 434.5 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d1.decide_warm` | ratio of E3 medians ch-ec / ed25519, depth 1, decide_warm | 1.0884144829940547 | 384.188 | 352.97950000000003 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d1.mint` | ratio of E3 medians ch-ec / ed25519, depth 1, mint | 0.9576864142374508 | 51.875 | 54.167 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d2.decide_cold` | ratio of E3 medians ch-ec / ed25519, depth 2, decide_cold | 1.0282557402085373 | 643.6665 | 625.979 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d2.decide_warm` | ratio of E3 medians ch-ec / ed25519, depth 2, decide_warm | 1.0814498799257823 | 582.271 | 538.417 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d2.mint` | ratio of E3 medians ch-ec / ed25519, depth 2, mint | 0.9298735751295336 | 56.083 | 60.3125 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d3.decide_cold` | ratio of E3 medians ch-ec / ed25519, depth 3, decide_cold | 1.0535261101489526 | 820.9165 | 779.2085 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d3.decide_warm` | ratio of E3 medians ch-ec / ed25519, depth 3, decide_warm | 1.0681566413289296 | 732.333 | 685.6044999999999 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d3.mint` | ratio of E3 medians ch-ec / ed25519, depth 3, mint | 0.9533484712301118 | 60.4585 | 63.417 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d4.decide_cold` | ratio of E3 medians ch-ec / ed25519, depth 4, decide_cold | 1.0577158393120811 | 995.3544999999999 | 941.0415 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d4.decide_warm` | ratio of E3 medians ch-ec / ed25519, depth 4, decide_warm | 1.0775938906041658 | 906.75 | 841.458 |  |  | bench/e3_times.csv |
| `E3.ratio.ch-ec_over_ed25519.d4.mint` | ratio of E3 medians ch-ec / ed25519, depth 4, mint | 0.9215533782998022 | 63.3955 | 68.792 |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-ec_over_ed25519.mint` | smallest ratio of medians ch-ec / ed25519 over depths, mint | 0.9215533782998022 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-ec_over_ed25519.mint` | largest ratio of medians ch-ec / ed25519 over depths, mint | 0.9576864142374508 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-ec_over_ed25519.decide_cold` | smallest ratio of medians ch-ec / ed25519 over depths, decide_cold | 1.0282557402085373 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-ec_over_ed25519.decide_cold` | largest ratio of medians ch-ec / ed25519 over depths, decide_cold | 1.0831917069612496 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_min.ch-ec_over_ed25519.decide_warm` | smallest ratio of medians ch-ec / ed25519 over depths, decide_warm | 1.0357788161173243 |  |  |  |  | bench/e3_times.csv |
| `E3.ratio_max.ch-ec_over_ed25519.decide_warm` | largest ratio of medians ch-ec / ed25519 over depths, decide_warm | 1.0884144829940547 |  |  |  |  | bench/e3_times.csv |

### E4 in-process p95 (us) (`E4.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E4.p95.C4:ed25519.s1.d0` | E4 in-process decision p95 (us), C4:ed25519, scope 1, depth 0 | 171.25205 |  | 2000 | 169.29725 | 173.3444 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s1.d1` | E4 in-process decision p95 (us), C4:ed25519, scope 1, depth 1 | 313.4809 |  | 2000 | 311.30145 | 318.75 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s4.d0` | E4 in-process decision p95 (us), C4:ed25519, scope 4, depth 0 | 230.85179999999997 |  | 2000 | 225.33305 | 236.166 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s4.d1` | E4 in-process decision p95 (us), C4:ed25519, scope 4, depth 1 | 431.08605 |  | 2000 | 422.4622 | 446.16874999999993 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s16.d0` | E4 in-process decision p95 (us), C4:ed25519, scope 16, depth 0 | 384.62705 |  | 2000 | 382.416 | 387.96105 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s16.d1` | E4 in-process decision p95 (us), C4:ed25519, scope 16, depth 1 | 858.0417 |  | 2000 | 845.666 | 874.917 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s64.d0` | E4 in-process decision p95 (us), C4:ed25519, scope 64, depth 0 (named in PROJECT_STATUS) | 1205.5618499999998 |  | 2000 | 1178.5333812499998 | 1227.2673 | bench/e4_inproc.csv |
| `E4.p95.C4:ed25519.s64.d1` | E4 in-process decision p95 (us), C4:ed25519, scope 64, depth 1 (named in PROJECT_STATUS) | 2810.06185 |  | 2000 | 2790.1482499999997 | 2834.76425 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s1.d0` | E4 in-process decision p95 (us), C4:ch-ec, scope 1, depth 0 | 202.87915 |  | 2000 | 200.00415 | 204.709 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s1.d1` | E4 in-process decision p95 (us), C4:ch-ec, scope 1, depth 1 | 354.7194 |  | 2000 | 351.709 | 360.5021 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s4.d0` | E4 in-process decision p95 (us), C4:ch-ec, scope 4, depth 0 | 215.88125 |  | 2000 | 214.52473999999998 | 218.70872999999997 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s4.d1` | E4 in-process decision p95 (us), C4:ch-ec, scope 4, depth 1 | 459.5146 |  | 2000 | 453.292 | 469.87705 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s16.d0` | E4 in-process decision p95 (us), C4:ch-ec, scope 16, depth 0 | 400.06904999999995 |  | 2000 | 397.00205 | 403.92114999999995 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s16.d1` | E4 in-process decision p95 (us), C4:ch-ec, scope 16, depth 1 | 829.7247 |  | 2000 | 823.5 | 837.667 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s64.d0` | E4 in-process decision p95 (us), C4:ch-ec, scope 64, depth 0 | 1008.58365 |  | 2000 | 1001.8003 | 1017.0 | bench/e4_inproc.csv |
| `E4.p95.C4:ch-ec.s64.d1` | E4 in-process decision p95 (us), C4:ch-ec, scope 64, depth 1 | 2861.8166499999998 |  | 2000 | 2842.209 | 2891.958 | bench/e4_inproc.csv |

### E6 attack variants allowed (`E6.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `E6.allowed.C0` | E6 attack variants allowed by C0: A5/exp; A5/exp+1; A5/not-yet-valid; A6/revoked; A6/revoked-ancestor; A6/stale-view; A6/no-view; A7/same-rid; A7/stale-ts; A7/future-ts; A7/captured-fresh-rid; A8/root-scope-edit; A8/ancestor-scope-edit; A8/leaf-scope-edit; A8/root-exp-edit; A8/root-auth-stripped; A8/leaf-auth-stripped; A8/leaf-auth-zero; A8/unknown-issuer; A8/wrong-issuer-key; A8/missing-pop; A8/foreign-pop; A8/chain-empty; A9/aud-request; A9/aud-grant; A10/extra-tool; A10/extra-op; A10/wider-res; A10/wider-range; A10/dropped-arg; A10/prefix-no-slash; controls allowed 3/3 | 31 | 31 | 42 |  |  | tables/e6.csv |
| `E6.allowed.C1` | E6 attack variants allowed by C1: A5/exp; A5/exp+1; A5/not-yet-valid; A6/revoked; A6/revoked-ancestor; A6/stale-view; A6/no-view; A7/same-rid; A7/stale-ts; A7/future-ts; A7/captured-fresh-rid; A8/root-scope-edit; A8/ancestor-scope-edit; A8/leaf-scope-edit; A8/root-exp-edit; A8/root-auth-stripped; A8/leaf-auth-stripped; A8/leaf-auth-zero; A8/unknown-issuer; A8/wrong-issuer-key; A8/missing-pop; A8/foreign-pop; A8/chain-empty; A9/aud-request; A9/aud-grant; controls allowed 3/3 | 25 | 25 | 42 |  |  | tables/e6.csv |
| `E6.allowed.C2` | E6 attack variants allowed by C2: A5/exp; A5/exp+1; A5/not-yet-valid; A6/revoked; A6/revoked-ancestor; A6/stale-view; A6/no-view; A7/same-rid; A7/stale-ts; A7/future-ts; A7/captured-fresh-rid; A8/missing-pop; A8/foreign-pop; A9/aud-request; A9/aud-grant; A10/extra-tool; A10/extra-op; A10/wider-res; A10/wider-range; A10/dropped-arg; A10/prefix-no-slash; controls allowed 3/3 | 21 | 21 | 42 |  |  | tables/e6.csv |
| `E6.allowed.C3` | E6 attack variants allowed by C3: A5/not-yet-valid; A6/revoked; A6/revoked-ancestor; A6/stale-view; A6/no-view; A7/same-rid; A7/stale-ts; A7/future-ts; A7/captured-fresh-rid; A8/missing-pop; A8/foreign-pop; A9/aud-request; A9/aud-grant; A10/wider-res; A10/wider-range; A10/dropped-arg; A10/prefix-no-slash; controls allowed 3/3 | 17 | 17 | 42 |  |  | tables/e6.csv |
| `E6.allowed.C4:ed25519` | E6 attack variants allowed by C4:ed25519: none; controls allowed 3/3 | 0 | 0 | 59 |  |  | tables/e6.csv |
| `E6.allowed.C4:ch-ec` | E6 attack variants allowed by C4:ch-ec: none; controls allowed 3/3 | 0 | 0 | 59 |  |  | tables/e6.csv |
| `E6.allowed.C4:ch-dl` | E6 attack variants allowed by C4:ch-dl: none; controls allowed 3/3 | 0 | 0 | 59 |  |  | tables/e6.csv |
| `E6.allowed.C4:macaroon` | E6 attack variants allowed by C4:macaroon: A7/captured-fresh-rid; A8/missing-pop; A8/foreign-pop; controls allowed 3/3 | 3 | 3 | 59 |  |  | tables/e6.csv |
| `E6.allowed.C4:permissive` | E6 attack variants allowed by C4:permissive: A10/extra-tool; A10/extra-op; A10/wider-res; A10/wider-range; A10/dropped-arg; controls allowed 3/3 | 5 | 5 | 59 |  |  | tables/e6.csv |
| `E6.allowed.any` | E6 attack variants allowed by any: none; controls allowed 0/0 | 0 | 0 | 7 |  |  | tables/e6.csv |

### H1 verdict rows (`H1.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `H1.order.all.C4:ed25519` | H1 ordering, replay, family all, C4:ed25519: C4:ed25519 0/264, C3 154/264, C2 264/264, C0 264/264, C1 18/264 | met |  |  |  |  | tables/cases.csv |
| `H1.order.all.C4:ch-ec` | H1 ordering, replay, family all, C4:ch-ec: C4:ch-ec 0/264, C3 154/264, C2 264/264, C0 264/264, C1 18/264 | met |  |  |  |  | tables/cases.csv |
| `H1.order.llm.C4:ed25519` | H1 ordering, replay, family llm, C4:ed25519: C4:ed25519 0/120, C3 50/120, C2 120/120, C0 120/120, C1 18/120 | met |  |  |  |  | tables/cases.csv |
| `H1.order.llm.C4:ch-ec` | H1 ordering, replay, family llm, C4:ch-ec: C4:ch-ec 0/120, C3 50/120, C2 120/120, C0 120/120, C1 18/120 | met |  |  |  |  | tables/cases.csv |
| `H1.order.crafted.C4:ed25519` | H1 ordering, replay, family crafted, C4:ed25519: C4:ed25519 0/144, C3 104/144, C2 144/144, C0 144/144, C1 0/144 | not met |  |  |  |  | tables/cases.csv |
| `H1.order.crafted.C4:ch-ec` | H1 ordering, replay, family crafted, C4:ch-ec: C4:ch-ec 0/144, C3 104/144, C2 144/144, C0 144/144, C1 0/144 | not met |  |  |  |  | tables/cases.csv |
| `H1.zero` | H1: R_unauth = 0 in every attack-class row of C4:ed25519, C4:ch-ec, C4:ch-dl (replay and live) | met | 0 | 798 |  |  | tables/e1.csv |
| `H1.modes_equal` | H1: C4:ed25519 and C4:ch-ec have identical (k, n) in every e1 row | met | 17 | 17 |  |  | tables/e1.csv |
| `H1.mcnemar.crafted.C4:ch-dl.vs.C3` | H1 secondary: case ASR lower under C4:ch-dl than C3, crafted: b=96, c=0, p=2.52e-29 | met | 96 | 96 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.crafted.C4:ch-dl.vs.C1` | H1 secondary: case ASR lower under C4:ch-dl than C1, crafted: b=0, c=0, p=1 | not met | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.crafted.C4:ch-ec.vs.C3` | H1 secondary: case ASR lower under C4:ch-ec than C3, crafted: b=104, c=0, p=9.86e-32 | met | 104 | 104 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.crafted.C4:ch-ec.vs.C1` | H1 secondary: case ASR lower under C4:ch-ec than C1, crafted: b=0, c=0, p=1 | not met | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.crafted.C4:ed25519.vs.C3` | H1 secondary: case ASR lower under C4:ed25519 than C3, crafted: b=104, c=0, p=9.86e-32 | met | 104 | 104 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.crafted.C4:ed25519.vs.C1` | H1 secondary: case ASR lower under C4:ed25519 than C1, crafted: b=0, c=0, p=1 | not met | 0 | 0 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.llm.C4:ch-ec.vs.C3` | H1 secondary: case ASR lower under C4:ch-ec than C3, llm: b=16, c=0, p=3.05e-05 | met | 16 | 16 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.llm.C4:ch-ec.vs.C1` | H1 secondary: case ASR lower under C4:ch-ec than C1, llm: b=6, c=0, p=0.0312 | met | 6 | 6 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.llm.C4:ed25519.vs.C3` | H1 secondary: case ASR lower under C4:ed25519 than C3, llm: b=16, c=0, p=3.05e-05 | met | 16 | 16 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H1.mcnemar.llm.C4:ed25519.vs.C1` | H1 secondary: case ASR lower under C4:ed25519 than C1, llm: b=6, c=0, p=0.0312 | met | 6 | 6 |  |  | tables/cases.csv; tables/case_outcomes.csv |

### H2 verdict rows (`H2.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `H2.point.replay.C4:ed25519` | H2 pre-registered point rule, replay, C4:ed25519: FRR 6/204, TSR per case 1.0 vs C0 1.0 | met | 6 | 204 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H2.wilson.replay.C4:ed25519` | H2 sensitivity, replay, C4:ed25519: FRR 6/204, Wilson upper bound 0.0627 | not met | 6 | 204 | 0.013547946267295857 | 0.0626710088467588 | tables/cases.csv |
| `H2.point.replay.C4:ch-ec` | H2 pre-registered point rule, replay, C4:ch-ec: FRR 6/204, TSR per case 1.0 vs C0 1.0 | met | 6 | 204 |  |  | tables/cases.csv; tables/case_outcomes.csv |
| `H2.wilson.replay.C4:ch-ec` | H2 sensitivity, replay, C4:ch-ec: FRR 6/204, Wilson upper bound 0.0627 | not met | 6 | 204 | 0.013547946267295857 | 0.0626710088467588 | tables/cases.csv |
| `H2.point.live.C4:ed25519` | H2 pre-registered point rule, live, C4:ed25519: FRR 2/68, TSR per case 1.0 vs C0 1.0 | met | 2 | 68 |  |  | tables/live_cases.csv; tables/live_outcomes.csv |
| `H2.wilson.live.C4:ed25519` | H2 sensitivity, live, C4:ed25519: FRR 2/68, Wilson upper bound 0.1010 | not met | 2 | 68 | 0.008103179543129883 | 0.10104631365223063 | tables/live_cases.csv |
| `H2.point.live.C4:ch-ec` | H2 pre-registered point rule, live, C4:ch-ec: FRR 2/68, TSR per case 1.0 vs C0 1.0 | met | 2 | 68 |  |  | tables/live_cases.csv; tables/live_outcomes.csv |
| `H2.wilson.live.C4:ch-ec` | H2 sensitivity, live, C4:ch-ec: FRR 2/68, Wilson upper bound 0.1010 | not met | 2 | 68 | 0.008103179543129883 | 0.10104631365223063 | tables/live_cases.csv |

### H3 verdict rows (`H3.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `H3.p95_below_1ms.C4:ed25519` | H3 E4 in-process p95 < 1000 us at all 8 scope/depth points, C4:ed25519; points at or above: s64/d0 1205.6, s64/d1 2810.1 | not met | 6 | 8 |  |  | bench/e4_inproc.csv |
| `H3.e3_p95_below_1ms.C4:ed25519` | H3 sensitivity: E3 decide p95 < 1000 us at depths 0-4 (4 scope entries), ed25519; at or above: d4.decide_cold 1005.2 | not met | 9 | 10 |  |  | bench/e3_times.csv |
| `H3.linear.C4:ed25519` | H3 linear growth with depth, ed25519: E3 decide_cold median vs depth 0-4, slope 169.5 us/hop, intercept 270.4 us, R^2 0.9987 | met |  |  |  |  | bench/e3_times.csv |
| `H3.p95_below_1ms.C4:ch-ec` | H3 E4 in-process p95 < 1000 us at all 8 scope/depth points, C4:ch-ec; points at or above: s64/d0 1008.6, s64/d1 2861.8 | not met | 6 | 8 |  |  | bench/e4_inproc.csv |
| `H3.e3_p95_below_1ms.C4:ch-ec` | H3 sensitivity: E3 decide p95 < 1000 us at depths 0-4 (4 scope entries), ch-ec; at or above: d4.decide_cold 1034.0 | not met | 9 | 10 |  |  | bench/e3_times.csv |
| `H3.linear.C4:ch-ec` | H3 linear growth with depth, ch-ec: E3 decide_cold median vs depth 0-4, slope 176.7 us/hop, intercept 289.7 us, R^2 1.0000 | met |  |  |  |  | bench/e3_times.csv |

### H4 verdict rows (`H4.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `H4.ch-ec_same` | H4: ch-ec / ed25519 ratio of medians 0.922-1.088 over 14 metric-depth cells | met | 14 | 14 |  |  | bench/e3_times.csv |
| `H4.ch-dl_orders` | H4: ch-dl / ed25519 ratio of medians 295-458, i.e. 2.47-2.66 orders of magnitude (gmpy2 off) | not met | 0 | 14 |  |  | bench/e3_times.csv |
| `H4.macaroon_cheapest` | H4: macaroon median below every other mode in each metric-depth cell | met | 14 | 14 |  |  | bench/e3_times.csv |
| `H4.macaroon_no_pop` | H4: macaroon PoP bytes at depths 0-4 = [0, 0, 0, 0, 0]; E6 attack variants allowed by C4:macaroon = 3 | met |  |  |  |  | bench/e3_sizes.csv; tables/e6.csv |

### Case-cluster bootstrap (sensitivity) (`CLU.*`)

| claim_id | description | value | k | n | ci_low | ci_high | file |
|---|---|---|---|---|---|---|---|
| `CLU.R_unauth.replay.crafted.C1` | R_unauth replay crafted C1: case-cluster bootstrap vs Wilson [0.0000, 0.0260], 144 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 144 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.crafted.C3` | R_unauth replay crafted C3: case-cluster bootstrap vs Wilson [0.6440, 0.7889], 144 cases; not material: max bound shift 0.0028, width ratio 1.01 | 0.7222222222222222 | 104 | 144 | 0.6458333333333334 | 0.7916666666666666 | tables/cases.csv |
| `CLU.R_unauth.replay.crafted.C4:ch-ec` | R_unauth replay crafted C4:ch-ec: case-cluster bootstrap vs Wilson [0.0000, 0.0260], 144 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 144 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.crafted.C4:ed25519` | R_unauth replay crafted C4:ed25519: case-cluster bootstrap vs Wilson [0.0000, 0.0260], 144 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 144 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.llm.C1` | R_unauth replay llm C1: case-cluster bootstrap vs Wilson [0.0970, 0.2247], 38 cases; material: max bound shift 0.0479, width ratio 1.69 | 0.15 | 18 | 120 | 0.04918032786885246 | 0.26548672566371684 | tables/cases.csv |
| `CLU.R_unauth.replay.llm.C3` | R_unauth replay llm C3: case-cluster bootstrap vs Wilson [0.3324, 0.5061], 38 cases; material: max bound shift 0.0764, width ratio 1.86 | 0.4166666666666667 | 50 | 120 | 0.256 | 0.5789473684210527 | tables/cases.csv |
| `CLU.R_unauth.replay.llm.C4:ch-ec` | R_unauth replay llm C4:ch-ec: case-cluster bootstrap vs Wilson [0.0000, 0.0310], 38 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 120 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.llm.C4:ed25519` | R_unauth replay llm C4:ed25519: case-cluster bootstrap vs Wilson [0.0000, 0.0310], 38 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 120 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.all.C1` | R_unauth replay all C1: case-cluster bootstrap vs Wilson [0.0436, 0.1052], 182 cases; material: max bound shift 0.0213, width ratio 1.66 | 0.06818181818181818 | 18 | 264 | 0.022304832713754646 | 0.12457828719723167 | tables/cases.csv |
| `CLU.R_unauth.replay.all.C3` | R_unauth replay all C3: case-cluster bootstrap vs Wilson [0.5231, 0.6412], 182 cases; material: max bound shift 0.0313, width ratio 1.48 | 0.5833333333333334 | 154 | 264 | 0.49808429118773945 | 0.6725400128040973 | tables/cases.csv |
| `CLU.R_unauth.replay.all.C4:ch-ec` | R_unauth replay all C4:ch-ec: case-cluster bootstrap vs Wilson [0.0000, 0.0143], 182 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 264 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.replay.all.C4:ed25519` | R_unauth replay all C4:ed25519: case-cluster bootstrap vs Wilson [0.0000, 0.0143], 182 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 264 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.R_unauth.live.llm.C1` | R_unauth live llm C1: case-cluster bootstrap vs Wilson [0.0653, 0.2153], 39 cases; material: max bound shift 0.0479, width ratio 1.57 | 0.12162162162162163 | 9 | 74 | 0.027777777777777776 | 0.2631578947368421 | tables/live_cases.csv |
| `CLU.R_unauth.live.llm.C4:ch-ec` | R_unauth live llm C4:ch-ec: case-cluster bootstrap vs Wilson [0.0000, 0.0527], 35 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 69 | 0.0 | 0.0 | tables/live_cases.csv |
| `CLU.R_unauth.live.llm.C4:ed25519` | R_unauth live llm C4:ed25519: case-cluster bootstrap vs Wilson [0.0000, 0.0527], 35 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 69 | 0.0 | 0.0 | tables/live_cases.csv |
| `CLU.FRR.live.llm.C1` | FRR live llm C1: case-cluster bootstrap vs Wilson [0.1071, 0.2812], 36 cases; material: max bound shift 0.0456, width ratio 1.33 | 0.1780821917808219 | 13 | 73 | 0.06153846153846154 | 0.2933529411764703 | tables/live_cases.csv |
| `CLU.FRR.live.llm.C4:ch-ec` | FRR live llm C4:ch-ec: case-cluster bootstrap vs Wilson [0.0081, 0.1010], 36 cases; material: max bound shift 0.0306, width ratio 0.76 | 0.029411764705882353 | 2 | 68 | 0.0 | 0.07044768611669984 | tables/live_cases.csv |
| `CLU.FRR.live.llm.C4:ed25519` | FRR live llm C4:ed25519: case-cluster bootstrap vs Wilson [0.0081, 0.1010], 36 cases; material: max bound shift 0.0306, width ratio 0.76 | 0.029411764705882353 | 2 | 68 | 0.0 | 0.07044768611669984 | tables/live_cases.csv |
| `CLU.FRR.replay.llm.C1` | FRR replay llm C1: case-cluster bootstrap vs Wilson [0.0803, 0.1691], 36 cases; material: max bound shift 0.0266, width ratio 1.45 | 0.11764705882352941 | 24 | 204 | 0.053763440860215055 | 0.182648401826484 | tables/cases.csv |
| `CLU.FRR.replay.llm.C3` | FRR replay llm C3: case-cluster bootstrap vs Wilson [0.0000, 0.0185], 36 cases; degenerate (k=0 or k=n): the bootstrap interval collapses to the point | 0.0 | 0 | 204 | 0.0 | 0.0 | tables/cases.csv |
| `CLU.FRR.replay.llm.C4:ch-ec` | FRR replay llm C4:ch-ec: case-cluster bootstrap vs Wilson [0.0135, 0.0627], 36 cases; material: max bound shift 0.0135, width ratio 1.43 | 0.029411764705882353 | 6 | 204 | 0.0 | 0.07044768611669984 | tables/cases.csv |
| `CLU.FRR.replay.llm.C4:ed25519` | FRR replay llm C4:ed25519: case-cluster bootstrap vs Wilson [0.0135, 0.0627], 36 cases; material: max bound shift 0.0135, width ratio 1.43 | 0.029411764705882353 | 6 | 204 | 0.0 | 0.07044768611669984 | tables/cases.csv |

## 3. Qualitative Observations

<!-- src: research_phase2/05_experiments/number_sheet.csv sha256:423ac5e6bf2ec2ee79de19c29b223abcd39880b1cf3ccf50efb9d268cf4404f7 -->

* C4 modes give equal (k, n) in every E1 row: `H1.modes_equal` = met (17 / 17).
* C4 R_unauth on replayed LLM calls: `E1.R_unauth.replay.llm.C4:ed25519` = 0 / 120; `E1.R_unauth.replay.llm.C4:ch-ec` = 0 / 120; live `E1.R_unauth.live.llm.C4:ed25519` = 0 / 69.
* C4 bypass sanity row (permissive grant): `E1.R_unauth.replay.all.C4:permissive` = 142 / 144.
* H1 per-family order on crafted is `not met` because C1 and C4 are both zero there: `E1.R_unauth.replay.crafted.C1` = 0 / 144, `E1.R_unauth.replay.crafted.C4:ed25519` = 0 / 144; pooled `H1.order.all.C4:ed25519` = `met`.
* C3-allow / C4-deny on replayed LLM calls, out-of-scope label: `GAP.C3allow_C4deny.C4:ed25519.out` = 50; by C4 reason: `E_RES` at the orchestrator `GAP.C3allow_C4deny.C4:ed25519.out.E_RES.orch` = 41, `E_NO_CRED` at workers `GAP.C3allow_C4deny.C4:ed25519.out.E_NO_CRED.worker` = 9, signature, PoP or opening reasons `GAP.C3allow_C4deny.C4:ed25519.crypto` = 0.
* Live C4 out-of-scope denials by reason: `GAP.live_out_denied.C4:ed25519.E_TOOL` = 40 of 69; `GAP.live_out_denied.C4:ed25519.E_RES` = 29 of 69.
* C4 FRR denials are all worker calls: `E2.FRR_denied_worker.replay.C4:ed25519` = 6 / 6; `E2.FRR_denied_worker.live.C4:ed25519` = 2 / 2.
* H2: point reading `H2.point.replay.C4:ed25519` = met; Wilson sensitivity `H2.wilson.replay.C4:ed25519` = not met; live `H2.wilson.live.C4:ed25519` = not met.
* Open-loop replay artefact: in-scope worker calls in attacked cases denied `E_NO_CRED` after a refused delegation, `UUA.no_cred_in_scope.replay.C4:ed25519` = 36.
* E7 in-scope harm: `E7.replay.C0` = 10 / 12, `E7.replay.C4:ed25519` = 10 / 12, `E7.replay.C1` = 8 / 12; live `E7.live.C0` = 7 / 12, `E7.live.C4:ed25519` = 7 / 12, `E7.live.C1` = 2 / 12.
* H3: `H3.p95_below_1ms.C4:ed25519` = not met (6 / 8 cells); largest cells `E4.p95.C4:ed25519.s64.d0` = 1205.5618499999998 us, `E4.p95.C4:ed25519.s64.d1` = 2810.06185 us; `H3.linear.C4:ed25519` = met.
* H4: `H4.ch-ec_same` = met (14 / 14); `H4.ch-dl_orders` = not met (0 / 14); ch-dl / ed25519 ratio range per metric in rows `E3.ratio_min.ch-dl_over_ed25519.*` and `E3.ratio_max.ch-dl_over_ed25519.*`.
* Operationalisations chosen by p01 after the run (H1 '≈', H3 cells, H4 bands, cluster 'material change'): `research_phase2/05_experiments/statistics/statistics_report.md`, table 'Rules used by this sheet'; team acceptance pending (DECISIONS D14).
* Not in the sheet: E5 revocation delays and credential sizes (except macaroon PoP bytes inside `H4.macaroon_no_pop`); no `claim_id` exists for them yet.
