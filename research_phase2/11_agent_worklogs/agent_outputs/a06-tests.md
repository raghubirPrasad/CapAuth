> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: agent a06-tests (Testing and conformance), Round 1, 2026-12-04

## Assigned task
1. Run the full pytest suite once at HEAD and record the command, commit, versions, counts, duration and skip reasons. Investigate any failure.
2. Map SPEC §16 and the conformance list to existing tests (covered / partial / missing). Check where P3 (ch-ec = ch-dl = ed25519) is tested.
3. Gate provenance for gates/G*.ok: content, earning commit, cited evidence. Note that the files are historical.

## Inputs inspected
- Repo at HEAD 83c58b1 (branch main; clean except the untracked research_phase2/).
- docs/SPEC.md §2, §4–§9, §11, §12, §16–§19; docs/PRD.md §10.1; docs/DECISIONS.md (items 1-52); CLAUDE.md (in context); CONTRIBUTIONS.md:9-16; Makefile; README.md:13; .gitignore; pyproject.toml.
- Gate files gates/G1-G5.ok; gates/spotcheck_dev.csv (aggregate columns only); `git log -- gates/` and `git show <c>:gates/G<n>.ok` for 5 commits.
- Manifests of all 16 `results/*/manifest.json` (selected fields only).
- Aggregate tables: `results/20261129-1310-e6b0d11/tables/{e6.csv, e6_matrix.csv}`; `cases.csv` counted by (condition, family) only.
- No test-split corpus file and no raw recording was opened. Test-split policy and task **file names** appeared in two `git diff --stat` listings; no content was read.

## Files read (code and tests)
- tests/conformance/{conftest.py, test_conformance.py}
- tests/property/{test_decisions.py, test_subset.py, strategies.py}
- tests/unit/{test_broker.py, test_chains.py, test_chameleon.py, test_encoding.py, test_grant.py, test_constraints.py, test_vectors.py}
- Parts of tests/unit/{test_tools.py, test_policy.py, test_corpus.py, test_replay.py, test_gates.py, test_demo.py, test_live.py, test_record.py}
- tests/vectors/make_vectors.py (imports and function list)
- capauth/encoding.py; capauth/broker/decide.py; capauth/broker/app.py; capauth/enforcers/base.py:30-70; capauth/tools/adapter_app.py:1-90
- capauth/eval/gen_crafted.py; capauth/eval/gates.py; capauth/eval/metrics.py:63-106; capauth/eval/spotcheck.py:50-70; capauth/chains/__init__.py; capauth/bench/__init__.py:15-35; capauth/cli.py; grant.py:7-8 (limits); chameleon/ec.py:37-39

## Files written
- research_phase2/04_testing/test_results/2026-12-04_full_suite_83c58b1.txt (raw tee output, 4354 bytes, sha256 998cb103…, plus an appended metadata block after a separator; the home path on line 19 was later redacted, see that block)
- research_phase2/04_testing/test_results/2026-12-04_full_suite_83c58b1.xml (junit, sha256 d1b7d405…)
- research_phase2/04_testing/test_plan.md
- research_phase2/04_testing/conformance/conformance_matrix.csv (113 rows)
- research_phase2/04_testing/release_gates/gate_provenance.md
- this worklog
- Scratch only, outside the repo, under `…/scratchpad/phase2/`: `hypothesis_stats.txt`, `p3_reason_mix.py`, `probe_edges.py`, `write_matrix.py`, `probe/` (throwaway keys and a sandbox)

## Commands run (all read-only for the repo except the assigned output files)
- `git rev-parse HEAD`, `git status`, `git log`, `git diff --stat`, `git show <c>:gates/…`, `git tag -l`, `git merge-base --is-ancestor`
- The prescribed full pytest command (foreground, 462.87 s)
- `pytest --hypothesis-show-statistics` on test_p3_ed25519_equals_ch_ec, test_p3_all_three_modes, test_p1_soundness and test_p1_soundness_per_constraint (scratch output)
- Python one-liners: library versions; libsodium version via ctypes on the linked dylib; `src_hash()`; junit parsing; manifest field extraction; e6_matrix cross-check against `Protocol.expected`
- Scratch probes:
  - P3 reason-code mix (600 samples);
  - audit-writer failure through the broker FastAPI app;
  - child-link audience mismatch and middle-ancestor revocation in 3 modes;
  - CBOR decoder edge inputs.
- `sw_vers`, `uname -m`, `sysctl machdep.cpu.brand_string`, `pmset -g`, `otool -L`, `shasum -a 256`
- No installs, no git writes, no LLM or Ollama calls, no `make` targets.

## Verified findings (with evidence)
1. **Suite at HEAD 83c58b1: 1110 passed, 0 failed, 2 skipped, 0 deselected, 1 warning in 462.87 s.**
   - Evidence: test_results txt (last line), xml `<testsuite tests=1112 failures=0 errors=0 skipped=2>`.
2. **Skips:** `test_chains.py:60` `test_replaced_auth_is_rejected[-0-macaroon]` and `[-1-macaroon]`. Non-leaf macaroon links carry an empty auth, so replacing it with `b""` is a no-op (DECISIONS 6). The same 2 skips appear in every G2 since 25 Nov.
3. **Versions:** Python 3.12.13; cryptography 50.0.2 (OpenSSL 4.0.3); PyNaCl 1.6.2 against Homebrew **libsodium 1.0.22**; cbor2 6.3.0; hypothesis 6.170.17; fastapi 0.165.0. capauth/chameleon/ec.py:37-39 refuses to import with an older libsodium.
4. **Property tests ran at the SPEC sizes:**
   - P3 ed25519 vs ch-ec: 10 000 passing.
   - P3 all three modes: 200 passing.
   - P1 tests: 10 000 passing each.
   - Evidence: Hypothesis statistics, scratch `hypothesis_stats.txt`.
   - The env var `CAPAUTH_PROPERTY_EXAMPLES` (test_decisions.py:22) can lower N silently; it was unset.
5. **Coverage:**
   - SPEC §16: every unit, property, conformance and vector item has tests. The E6 C1 column is the one partial (C1 is stubbed "deny" in tests/conformance/conftest.py:11).
   - Conformance list: 113 rows, 105 covered, 8 partial, 0 missing (conformance_matrix.csv).
6. **P3 is tested in 4 places:**
   - test_decisions.py random scenarios;
   - test_p3_crafted_attacks_decide_the_same (62 cases × 3 modes);
   - test_conformance::test_c4 and test_call_cases (same expected codes per mode);
   - the replay acceptance check at capauth/eval/metrics.py:78-82, guarded by test_gates[modes differ].
   - Results level: e6_matrix.csv in replay 20261129-1310-e6b0d11 has identical ed25519/ch-ec/ch-dl columns and 0 mismatches against the expected codes over 62 variants.
7. **The P3 random scenarios do reach the crypto stages.** In the probe, about 58 % passed or failed at D8–D10 (indicative only; `.example()` is not the test's distribution).
8. **Gates:**
   - All 5 were earned on 2ff5bd7 (src a554314d) and committed in 3235d0b on 2026-11-28.
   - HEAD's src is fc7aca2a, so the gates do not certify HEAD.
   - Security code paths are unchanged since 2ff5bd7; only eval/gates.py and eval/metrics.py changed among them.
   - The `src_hash` algorithm itself changed after the gates (gates.py diff), so hash values from before and after are not comparable.
   - Consumers check only that G5.ok exists (bench/__init__.py:23, record.py:68, live.py:63).
9. **The latest replay `results/20261129-1310-e6b0d11` was made with code identical to HEAD** (`src_sha256` equal; `git diff e6b0d11 HEAD -- capauth config.yaml` empty) and has `problems: []`.
10. **Spot check:** 61/601 rows, all agree; 60 rows by one member, 1 by another. CONTRIBUTIONS.md:11 explains that row 1 was redone.
11. **Untested but correct in probes:**
    - audit-writer failure in capauth/broker/app.py:49-52 (403 E_INTERNAL, effect unknown);
    - child-link aud mismatch (E_AUD);
    - middle-ancestor revocation (E_REVOKED);
    - CBOR: unknown tags, ints below −2^63, tag 3 and non-minimal length prefixes are rejected.
12. **SPEC vs code deviations relevant to tests** (all in DECISIONS.md; SPEC text unchanged):
    - range[u,u] ⊑ in T;
    - root alg swap gives E_SIG_ROOT, not E_ALG;
    - macaroon allows 3 holder-binding variants, not 2;
    - E_NO_CRED on an empty chain;
    - macaroon auth only at the leaf;
    - missing required argument gives E_ARG_TYPE.
    - Details: test_plan.md §7.

## Remaining uncertainty
- P2, P4 and P5 example counts are configured, not measured.
- Why the replay manifests at 2ff5bd7 have `git_dirty: true` is inferred (gate files deleted by `gates.run`), not verified.
- Whether `capauth gate 5` would pass at HEAD: not run, because it writes `gates/` and `results/`. That it needs no LLM call is my reading of gates.py, not tested.
- I did not open `tests/unit/test_demo.py` or `test_live.py` in full. That they make no Ollama call rests on grep (fake or injected models) and on the run finishing without Ollama traffic, which I did not monitor.
- The duration was measured in Low Power Mode on battery, possibly with other agents running.
- The junit XML (kept locally, not published) contains the local hostname and home paths. The txt had home paths only; they are now `<repo root>`.

## Recommendations (proposals; the team decides)
1. Add 5–7 tiny tests for the partial rows (test_plan.md §6, items 1–7). Item 1, the audit-writer failure, is a fail-closed P0 rule and is the most valuable.
2. Decide how gate provenance is presented. Either keep the gates as the 2ff5bd7 record (it precedes the test-split freeze, which matches PRD §10.1), or re-earn them at the release commit. Either way, cite G4/G5 numbers as dev-split numbers at 2ff5bd7.
3. Propose to the team SPEC wording fixes for C-1…C-7 (test_plan.md §7). Do not edit the SPEC without being asked.
4. Before the v1.0 tag, re-run the full suite on the tagged commit and archive the output next to this one.

## Dependencies on other agents
- Security review (04_testing/security_review): gaps 1, 3, 4 and 5 and the fail-closed paths are relevant inputs.
- Experiments / results agents: for gate numbers use dev replays 20261128-0206/0207/0208-2ff5bd7. The latest test-split replay is 20261129-1310-e6b0d11 (src = HEAD). The live run manifest 20261128-1143-45c103c records git_commit 41976ce (DECISIONS 52 explains resume semantics).
- Paper and presentation agents: gate and test numbers come from here. Do not paste these notes into the report.

## Completion status
Complete. All assigned files are written; no test failure needed investigating.
