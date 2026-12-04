> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 09: Implementation and Testing (main.tex `sec:impl`; outline section_plan[8])

Writer: Member B. Budget: 1.0 page.

## (a) What it must do

- Course Phase 3 items 1-3 (G18): functional prototype; core crypto operations; testing that shows correctness of crypto operations and security properties.
- No professor feedback item maps here directly; supports item 2 (formalism implemented and tested, matrix l.65, l.69).
- Test counts come from the test-results file, not from `number_sheet.csv`.

## (b) Facts

- Code: Python >= 3.11; libraries `cryptography` (Ed25519), `hmac`/`hashlib`, `nacl.bindings` (edwards25519); only hand-written crypto is the AdM chameleon hash in `capauth/chameleon/` (CLAUDE.md "Rules"; `docs/SPEC.md:264-399`). Versions: cryptography 50.0.2, pynacl 1.6.2, cbor2 6.3.0, gmpy2 off (`results/20261129-1310-e6b0d11/manifest.json`, env fields).
- Full suite at `83c58b1`: 1110 passed, 2 skipped (`04_testing/test_results/2026-12-04_full_suite_83c58b1.txt:51`, `:66`); both skips = macaroon empty-auth links (`:67-68`; `docs/DECISIONS.md:17`).
- Gates G1-G5 re-earned 4 Dec on commit `83c58b1`, src `fc7aca2a` = same code hash as the canonical run (`gates/G1.ok:3-5` ... `gates/G5.ok:3-5`; commit `d70c65d`).
  - G1: 145 passed, 2 skipped (`gates/G1.ok:7`).
  - G2: 1110 passed, 2 skipped (`gates/G2.ok:7`).
  - G3: 347 calls / 72 runs compared C0 vs C4:permissive on benign dev; bypass rejected (`gates/G3.ok:8-17`).
  - G4 (dev): C4 FRR 3/143 both modes, C0 0/143, TSR 1.0, correctness 280/280 (`gates/G4.ok:8-47`).
  - G5 (dev): R_unauth C0 79/79, C3 26/79, C4 0/79 both modes; ASR C4 0/56; spot check 61 of 601 labels (`gates/G5.ok:8-46`).
- Disagreement to report: main.tex `sec:impl` comment ("gates certify 2ff5bd7") and `04_testing/release_gates/gate_provenance.md:5` say gates certify `2ff5bd7`; the gate files now say `83c58b1` (re-earned after those notes). Use the gate files.
- Conformance: 62 cases x 4 C4 modes in `tests/conformance/test_conformance.py::test_c4` (matrix l.69); case-to-test map `04_testing/conformance/conformance_matrix.csv` (113 rows).
- Property tests: P1 subset soundness 10 000 passing examples measured; P3 ed25519 = ch-ec decisions 10 000 measured, all three modes 200 (`04_testing/test_plan.md:34-37`, `:114`); P2, P4, P5 10 000 configured, not measured (`test_plan.md:39`).
- Test vectors per mode `tests/vectors/{ed25519,ch-ec,ch-dl,macaroon}.json`, checked by `tests/unit/test_vectors.py` against an independent generator (matrix l.221).
- Every reason code reachable: `tests/unit/test_broker.py::test_every_reason_code_is_reachable` (matrix l.69).
- Pre-registration: hypotheses and G4 rule frozen at tag `prerun-freeze` = `fa3c621` before the test split (matrix l.65, l.73).
- Labels hand-checked on dev only (61/601); test-split labels not hand-checked (LIMITATIONS E15, `LIMITATIONS.md:48`).
- No v1.0 tag yet; run of record for numbers = `20261129-1310-e6b0d11` (`12_release/STATUS_CHECK_2026-12-04.md:13`, `:61`).

## (c) Citation keys

- `rfc8032` [V], `bernstein2012ed25519` [V], `rfc8949` [V].

## (d) Do not claim

- Gates certify a commit other than `83c58b1`; or a `v1.0` tag (none: `git tag -l` = `prerun-freeze` only).
- P2/P4/P5 example counts as measured.
- Constant-time crypto (S10).
- Test-split labels hand-verified.
- That passing tests prove security (no formal proof, `docs/PRD.md:85`).

## (e) Figures/tables

- None from kit-tables. Optional small team table: gate -> pass condition -> evidence (from `gates/G*.ok` and `docs/PRD.md` §10.1).

## (f) Page budget

- 1.0 page.
