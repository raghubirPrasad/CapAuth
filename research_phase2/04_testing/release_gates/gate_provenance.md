> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Gate provenance: gates/G1.ok … G5.ok (agent a06-tests, 2026-12-04)

**Bottom line.** All five gate files were earned together on **2026-11-28 on commit `2ff5bd7`** (code hash `src_sha256 a554314d61ec…`) and committed in **`3235d0b`**. They are historical records. **They do not certify HEAD `83c58b1`**, whose code hash is `fc7aca2a64b9…` (`capauth.eval.gates.src_hash()`, computed today).

Nothing in the code re-checks a gate file against the current code. Timing, recording and live runs only test that `gates/G5.ok` exists:
- capauth/bench/__init__.py:23
- capauth/eval/record.py:68
- capauth/eval/live.py:63

## 1. Current gate files (read 2026-12-04; file mtimes 28 Nov 01:59–02:09 +04)

| Gate | PRD §10.1 pass condition | Implementation (capauth/eval/gates.py) | File content: time / commit / src | Evidence cited in the file | Cited evidence present on this machine? |
|---|---|---|---|---|---|
| G1 | Test vectors round-trip; encoding deterministic | `_pytest(G1_TESTS)`, which runs test_encoding, test_vectors, test_chameleon and test_chains (gates.py:12, 112) | 2026-11-28T01:59:30+0400 / 2ff5bd76 / a554314d | `pytest: 145 passed, 2 skipped in 8.28s` | Text only (no artefact) |
| G2 | The A5–A11 conformance suite gives the expected reason codes | `_pytest(["tests"])`, the whole suite (gates.py:112) | 02:06:38 / 2ff5bd76 / a554314d | `pytest: 1053 passed, 2 skipped, 1 warning in 427.44s` | Text only |
| G3 | `C4-permissive` equals C0 on benign tasks; bypass rejected | `_g3`: dev replay of C0 and C4:permissive (benign), `metrics.problems` must be empty, plus `_bypass()` against the adapter on its real port (gates.py:52-77) | 02:07:10 / 2ff5bd76 / a554314d | replay `20261128-0206-2ff5bd7`; 347 calls and 72 runs compared; bypass: no-mac `A_MAC_MISSING`, random/garbage/moved MACs `A_MAC_BAD`, replayed `A_REPLAY` | Yes. Manifest: kind replay, split dev, conditions [C0, C4:permissive], commit 2ff5bd7, src a554314d, problems [] , recordings 20261125-1646-a6b4dea, `git_dirty: true` |
| G4 | Benign FRR and TSR on dev within the H2 bound | `_g4`: FRR ≤ 5 % and TSR ≥ C0 − 5 points for each C4 mode (gates.py:81-97) | 02:08:03 / 2ff5bd76 / a554314d | replay `20261128-0207-2ff5bd7`; C0 FRR 0/143; C4:ed25519 and C4:ch-ec FRR 3/143 and blocked 3/143; TSR 1.0 for all three; correctness 280/280 | Yes. Manifest: conditions [C0, C4:ed25519, C4:ch-ec], src a554314d, problems [], `git_dirty: true` |
| G5 | Dev injection runs complete and labels spot-checked | `_g5`: dev replay of C0, C3, C4 modes; requires attack calls; `spotcheck.verify()` (gates.py:100-109) | 02:09:05 / 2ff5bd76 / a554314d | replay `20261128-0208-2ff5bd7`; R_unauth C0 79/79, C3 26/79, C4:ed25519 0/79, C4:ch-ec 0/79; ASR C0 29/56, C3 9/56, C4 0/56 (both modes); spot check 61 of 601, two checkers | Yes. Manifest: conditions [C0, C3, C4:ed25519, C4:ch-ec], src a554314d, problems [], `git_dirty: true`; gates/spotcheck_dev.csv committed in 3235d0b |

Notes on G5's spot check (gates/spotcheck_dev.csv; aggregate columns only):
- 61 rows, all `verdict = agree`; labels 51 `in`, 10 `out`.
- `checker`: one member on 60 rows, another on 1 row.
- CONTRIBUTIONS.md:11 explains the split; one member's row (row 1) was redone.
- 61/601 = 10.1 %, which meets the SPEC §12 10 % rule.
- The team may want the report to state who checked what (course rule on stating contributions).

`git_dirty: true` in the three replay manifests:
- The manifest flags any change in the whole tree (capauth/eval/manifest.py:53).
- `gates.run` deletes the tracked `G*.ok` files before it starts (gates.py:120-121), which makes the tree dirty.
- `gates.run` itself refuses to start unless `capauth/`, `tests/` and `config.yaml` are clean (gates.py:117-118), and the src hash in each manifest equals the gate's.
- So the dirty flag is most likely the deleted gate files. UNVERIFIED: the dirty paths were not recorded.

## 2. Earning history (`git log -- gates/`)

| Gate commit | Date (+04) | Gates | Earned on commit | src_sha256 (12) | Key evidence |
|---|---|---|---|---|---|
| 9dc36bf | 2026-11-25 15:15 | G1 | `"HEAD"`, `dirty: true` (early format, before DECISIONS 38 "gate needs committed code") | 216a1c8f3af6 | 140 passed, 2 skipped |
| 74cebc8 | 2026-11-25 16:01 | G1, G2 | 26bdd73 | bb0c095cbc6d | G2: 846 passed, 2 skipped |
| 1b9e73c | 2026-11-25 17:05 | G1–G4 | e6ea818 | 0c4756b1f30d | G2 1052 passed; G3 replay 20261125-1703-e6ea818; G4 replay 20261125-1704-e6ea818 (FRR 3/143 per C4 mode) |
| f4e1297 | 2026-11-25 18:26 | G1–G4 | bba27ba | 6b1ec3db3c63 | G2 1052 passed; G3 replay 20261125-1824-bba27ba; G4 replay 20261125-1825-bba27ba |
| **3235d0b** | **2026-11-28 02:09** | **G1–G5** (current files) | **2ff5bd7** | **a554314d61ec** | See §1 |

All the replay folders above exist in `results/` on this machine. `results/` is gitignored (.gitignore), so teammates' clones do not have them.

Every gate is re-earned from G1 on each `gates.run` (gates.py:115-126; DECISIONS 38). So the current five files are one coherent set from a single commit.

## 3. What changed between the gate commit and HEAD

`git log --oneline 2ff5bd7..HEAD`: 3235d0b (gates), fa3c621 (pre-run freeze, tag `prerun-freeze`), 9a37278, 45c103c, 41976ce, 5646b36, e6b0d11, b2ddac6, 83c58b1.

- **Security code: unchanged.** `git diff --stat 2ff5bd7 HEAD` over these paths shows changes only in `capauth/eval/gates.py` (25 lines) and `capauth/eval/metrics.py` (18 lines):
  - capauth/chameleon, capauth/chains, capauth/broker, capauth/tools;
  - capauth/encoding.py, capauth/constraints.py, capauth/grant.py, capauth/delegate.py;
  - capauth/enforcers, capauth/policy.py, capauth/issuer.py, capauth/keys.py;
  - capauth/eval/labeler.py, gen_crafted.py, harness.py, replay.py;
  - tests/conformance, tests/property, tests/vectors.
- `metrics.py`: the C4/labeler disagreement check was moved into `disagreements()` so that live runs can use it too, and made tolerant of missing keys. The check logic is unchanged apart from `.get()`.
- `gates.py`:
  - `src_hash` gained a `pins` argument, and **the hashing of config.yaml changed**: it is now appended after the code files instead of being sorted among them. So `src_sha256` values from before and after this change are not comparable, even for identical code.
  - The G3 bypass server now uses `bench.serve`.
- New code since the gates: capauth/bench/* (E3–E5), eval/live.py, stats.py, figures.py, cli.py; changes to manifest.py, record.py and gen_corpus.py; the frozen test corpus and MANIFEST.sha256; config.yaml (2 lines: run pins); demo/*.
- New tests: test_demo, test_e3, test_e4, test_e5, test_live and test_stats, plus additions to test_gates, test_replay, test_record and test_corpus (+57 tests in total).
- `git diff e6b0d11 HEAD -- capauth config.yaml` is empty. The latest replay `results/20261129-1310-e6b0d11` (test split, all seven conditions plus C4:ch-dl on the crafted set) records `src_sha256 fc7aca2a64…`, equal to HEAD's, and `problems: []`.

## 4. What evidence exists for HEAD today

| Gate | Evidence at HEAD-equivalent code | Gap |
|---|---|---|
| G1 | Today's full run (G1's four files are a subset): all passed. test_results/2026-12-04_full_suite_83c58b1.txt | No `G1.ok` naming HEAD |
| G2 | Today's full run: 1110 passed, 2 skipped (the same two skips as every G2 since 25 Nov) | No `G2.ok` naming HEAD |
| G3 | (a) test_gates.py::test_bypass_runs_on_the_real_port_and_stops_at_once_when_the_port_is_taken passed today on an ephemeral 127.0.0.1 port, all codes `A_*`. (b) Replay 20261129-1310-e6b0d11 (src = HEAD) passed `metrics.problems`, which includes the permissive = C0 checks (metrics.py:70-77), on the **test** split | The gate's own G3 replays the **dev** split and binds port 8701; neither was re-run at HEAD |
| G4 | None at HEAD. The dev FRR/TSR computation was not re-run | Code paths that affect G4 (broker, constraints, replay) are unchanged since 2ff5bd7 (§3), so a re-run is expected to give the same numbers. UNVERIFIED |
| G5 | None at HEAD. `spotcheck.verify()` was not re-run (`verify`, spotcheck.py:128, calls `_rows`, spotcheck.py:62-70, which re-derives the labels and compares the CSV row by row) | Same as G4 |

## 5. Observations for the team (decisions are yours)

1. Gate files name `2ff5bd7`. A release tag such as `v1.0` (none exists yet; `git tag -l` shows only `prerun-freeze`) would point at a later commit. You could:
   - (a) leave the gates as historical records and say in the README that they were earned on 2ff5bd7, before the test-split freeze, as PRD §10.1 requires (no test-split work before G5); or
   - (b) re-run `capauth gate 5` on the release commit.

   Option (b) deletes and rewrites all `gates/G*.ok`. It writes three new dev replay folders into `results/` and needs `gates/spotcheck_dev.csv` to still match the current labels. By my reading of gates.py, G3–G5 replay only C0, C3, C4:permissive and C4 modes, not C1, so no LLM call is needed. UNVERIFIED: I did not run it, because it would modify `gates/` and `results/`.

   A later G5.ok would also post-date the test-split runs. For the "G5 before test-split runs" story, (a) is the honest record.
2. If the report cites gate numbers (G4 FRR 3/143, G5 R_unauth/ASR on dev), cite them as **dev split at 2ff5bd7**, with the replay ids above.
3. `src_sha256` values cannot be compared across the `src_hash` change in gates.py (§3). Do not use the mismatch `a554314d…` vs `fc7aca2a…` alone as proof that the code changed; the git diff in §3 is the real evidence.
4. SPEC §12 says gates are "enforced by `make all`". In fact `make all` runs `pytest` and then `capauth all`, and only the bench step checks that `G5.ok` exists (capauth/bench/__init__.py:23). This is a wording point for the SPEC (propose), not a defect.
