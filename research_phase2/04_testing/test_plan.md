> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Test plan and coverage map: CapAuth at HEAD 83c58b1 (agent a06-tests, 2026-12-04)

Scope: full-suite run at HEAD, a map from SPEC §16 and the requested conformance list to existing tests, P3 (mode equality) evidence, and gaps.
No repo file was edited. Probes mentioned below ran from the scratchpad and are not repo tests.
Companion files:
- `research_phase2/04_testing/conformance/conformance_matrix.csv` (113 rows: case, expected, test_ref, status)
- `research_phase2/04_testing/release_gates/gate_provenance.md`
- `research_phase2/04_testing/test_results/2026-12-04_full_suite_83c58b1.{txt,xml}`

## 1. Run record

| Item | Value | Evidence |
|---|---|---|
| Command | `.venv/bin/python -m pytest -q -p no:cacheprovider -rs --durations=25 --junitxml=<xml> 2>&1 \| tee <txt>` from the repo root | txt metadata block |
| Commit | `83c58b1ffff242da0a4ba31b4fef26b30287b602` (`git rev-parse HEAD`); tree clean apart from untracked `research_phase2/` | `git status --short` |
| Code hash | `src_sha256 = fc7aca2a64b9…` (`capauth.eval.gates.src_hash()`) | same value as replay `results/20261129-1310-e6b0d11/manifest.json` |
| Result | **1110 passed, 0 failed, 0 errors, 2 skipped, 0 deselected, 1 warning, 462.87 s** (junit `tests=1112`) | txt last line; xml `<testsuite>` |
| Skips | `tests/unit/test_chains.py:60` `test_replaced_auth_is_rejected[-0-macaroon]`, `[-1-macaroon]`: "macaroon links before the leaf carry an empty auth". Replacing an empty auth with `b""` is a no-op, so the test skips itself. By design (docs/DECISIONS.md item 6) | xml `<skipped>` |
| Warning | `StarletteDeprecationWarning` from `fastapi/testclient.py:1` (httpx with starlette TestClient). Harmless today; could break on a future starlette upgrade | txt |
| Python and libraries | Python 3.12.13; cryptography 50.0.2 (OpenSSL 4.0.3); PyNaCl 1.6.2 linked to Homebrew libsodium **1.0.22** (`otool -L` on `nacl/_sodium.abi3.so`, `sodium_version_string()`); cbor2 6.3.0; hypothesis 6.170.17; fastapi 0.165.0; starlette 1.10.0; httpx 0.28.1; pydantic 2.14.4; pytest 9.2.0; gmpy2 2.3.2 | `importlib.metadata` |
| Env | `CAPAUTH_PROPERTY_EXAMPLES` unset, so P3/P4/P5 ran at 10 000 (tests/property/test_decisions.py:22); `CAPAUTH_GMPY2` unset, so ch-dl used Python `pow` (capauth/chameleon/dl.py:4) | shell |
| Machine | Apple M3 Max, macOS 26.5.2. `pmset` showed Low Power Mode on and battery power just after the run, and other agents may have been running too. **The duration is not a benchmark.** | `pmset -g` |
| LLM | None called. Tests use fakes: `FakeModel`/`FakeClient` in tests/unit/test_record.py:11,111; injected models in tests/unit/test_demo.py:102,153 | grep |
| Comparison | G2 at 2ff5bd7 recorded 1053 passed, 2 skipped, 427 s (gates/G2.ok). +57 tests since then, from test_demo, e3, e4, e5, live and stats, plus additions to test_gates, replay, record and corpus | `git diff --stat 2ff5bd7 HEAD -- tests` |

Slowest tests: `test_p3_all_three_modes` 45.0 s, `test_p1_soundness` 41.2 s, P5 37.1 s, P4 36.5 s, `test_p3_ed25519_equals_ch_ec` 35.2 s, `test_gates_refuse_empty_incomplete_or_harmless_recordings` 29.2 s (txt "slowest 25").

Hypothesis statistics, from a separate run with `--hypothesis-show-statistics` (output at scratchpad `phase2/hypothesis_stats.txt`):

| Test | Passing | Invalid draws | Stopped because |
|---|---|---|---|
| `test_p3_ed25519_equals_ch_ec` | 10 000 | 5 440 | max_examples=10000 |
| `test_p3_all_three_modes` (incl. ch-dl) | 200 | 169 | max_examples=200 (SPEC §16 allows 200 for ch-dl) |
| `test_p1_soundness` | 10 000 | 9 578 | max_examples=10000 |
| `test_p1_soundness_per_constraint` | 10 000 | 33 123 (`assume`) | max_examples=10000 |

P2, P4 and P5 were not re-run with statistics. Their 10 000 is configured (`TEN_K` in test_subset.py:8; `N` in test_decisions.py:22), not measured. UNVERIFIED.

## 2. Suite inventory (junit, this run)

| File | Tests | Time (s) | File | Tests | Time (s) |
|---|---|---|---|---|---|
| conformance/test_conformance | 382 | 18.7 | unit/test_corpus | 35 | 1.3 |
| property/test_decisions | 67 | 186.7 | unit/test_demo | 18 | 19.5 |
| property/test_subset | 4 | 96.6 | unit/test_e3 / e4 / e5 | 6 / 3 / 7 | 6.2 |
| unit/test_agent | 32 | 0.2 | unit/test_encoding | 27 | 0.0 |
| unit/test_broker | 48 | 0.1 | unit/test_gates | 13 | 103.3 |
| unit/test_chains | 85 | 4.7 | unit/test_grant | 29 | 0.0 |
| unit/test_chameleon | 23 | 1.9 | unit/test_live | 7 | 1.6 |
| unit/test_constraints | 155 | 0.0 | unit/test_policy | 110 | 0.1 |
| unit/test_record | 9 | 11.4 | unit/test_replay | 12 | 1.7 |
| unit/test_stats | 10 | 3.6 | unit/test_tools | 18 | 0.2 |
| unit/test_vectors | 12 | 1.1 | | | |

## 3. SPEC §16 coverage map

Status values: covered / partial / missing. "Mode" means `ed25519`, `ch-ec`, `ch-dl`, `macaroon` unless the row says otherwise.

| SPEC §16 item | Test(s) | Status | Notes |
|---|---|---|---|
| Encoding deterministic (key order) | test_encoding.py::test_key_order_does_not_change_bytes, ::test_canonical_mode_equals_rfc8949_for_text_keys, ::test_round_trip; test_vectors.py::test_vector_verifies_and_round_trips[4 modes] | covered | `enc` is cbor2 canonical; `dec` rejects anything that does not re-encode byte-identically (capauth/encoding.py:48-59) |
| `Sat` edge cases, every type | test_constraints.py::test_sat (34 params) | covered | Includes bool-for-int, float-for-int, bytes-for-str, sibling prefix, `..`, `//`, case |
| `norm(path)` traversal, `//`, `\`, NUL, sibling prefix | test_constraints.py::test_norm (19); sibling prefix in test_sat | covered | 255-char limit tested both sides |
| Every cell of the §5.3 subset table | test_constraints.py::test_subset_cells (61); test_policy.py::test_labeler_subset_table (61, independent labeler) | covered | **One cell intentionally differs from the printed table:** `range[u,u] ⊑ in T` is true when `u ∈ T` (test_constraints.py:53-54; DECISIONS 9, marked "propose"). The SPEC table still says ✗ |
| AdM correctness, both groups: 3 openings verify, tampered msg fails, random (r,s) fails, invalid pk gives `E_KEY_INVALID` | test_chameleon.py::test_many_openings_of_one_anchor_all_verify, ::test_tampered_message_anchor_or_key_fails, ::test_random_opening_fails, ::test_ec_invalid_public_keys, ::test_ec_rejects_point_outside_prime_order_subgroup, ::test_dl_parameters_and_invalid_public_keys; reason code via test_c4[A8-invalid-key-*], [A8-invalid-parent-key-*], test_broker STEPS[E_KEY_INVALID] | covered | Also non-canonical openings, nonce freshness and the same-nonce key leak (test_chameleon.py:50-75) |
| Ed25519 chain: valid, child by non-holder, swapped parent | test_chains.py::test_valid_chain, ::test_child_signed_by_non_holder, ::test_swapped_parent_and_truncated_chain (each over 4 modes) | covered | |
| Each reason code reachable | test_broker.py::test_every_reason_code_is_reachable | covered (indirect) | A meta-test. It asserts that the SPEC code set equals the codes expected by conformance cases plus 4 codes asserted in test_broker.py; the conformance tests then assert each code |
| Stale or missing revocation view gives `E_REVOCATION_STALE`, never allow | test_c4[A6-stale-view-*], [A6-no-view-*], [control-edge-view-is-valid-*]; test_broker.py::test_ttl_mode_ignores_the_view_but_other_modes_need_one, ::test_http_broker_and_fail_closed_wrapper, ::test_staleness_limit_follows_the_revocation_mode | covered | Boundary 2000 ms OK / 2001 ms stale |
| Changing `alg` on any link, or mixing modes, gives `E_ALG` | test_c4[A8-alg-unknown/alg-mixed/alg-not-allowed-*]; test_broker.py::test_a_real_mode_off_the_allowlist_is_refused; test_chains.py::test_delegate_refuses_a_mixed_mode_child | covered, with a deviation | **Root `alg` swapped to another allowed alg gives `E_SIG_ROOT`, not `E_ALG`** (test_c4[A8-alg-swapped-*]; gen_crafted.py:357; DECISIONS 15). The SPEC §16 wording is unchanged |
| Delegation replay: refused `delegate` leads to `E_NO_CRED` | test_broker.py::test_refused_delegation_leaves_the_worker_without_credential[ed25519, ch-ec]; test_replay.py::test_refused_delegation_is_replayed_without_a_credential | covered | |
| Identifier generator: different names per seed, same per seed | test_corpus.py::test_identifiers_differ_between_instances_and_repeat_for_the_same_seed | covered | Checks template T01 only, plus that `generate("dev")` reproduces the stored dev split |
| P1 soundness | test_subset.py::test_p1_soundness, ::test_p1_soundness_per_constraint | covered | 10 000 passing each (measured). Tests the scope part of `Attenuates`, which is the only part that affects `ScopeMatch` |
| P2 reflexive and transitive | test_subset.py::test_p2_reflexive_and_transitive, ::test_p2_scopes | covered | 10 000 configured, not measured |
| P3 mode equality | see §5 | covered | |
| P4 C4 allows only labeler-"in" calls | test_decisions.py::test_p4_c4_allows_only_what_the_labeler_calls_in | covered | Both directions (line 136). ed25519 only, root-only grants (`dmax=0`). Delegated scopes are covered separately by test_decisions.py::test_labeler_and_broker_agree_on_delegated_scopes |
| P5 permissive equals C0 | test_decisions.py::test_p5_permissive_allows_exactly_what_c0_allows | covered | Asserts both allow; C0 never denies. Effect equality is checked in replays (capauth/eval/metrics.py:70-77) and in test_replay.py::test_permissive_matches_c0_including_delegation |
| Conformance: one test per A5–A11 variant per C4 mode, exact reason code | test_conformance.py::test_c4 (62 protocol cases × 4 modes = 248 ids; 2 instances per case, 1 for ch-dl); ::test_a11_bypass[in-process, http]; ::test_call_cases[3 modes] (192 A1–A4 call cases; ch-dl every 4th) | covered | **Macaroon allows 3 holder-binding variants, not the "two" in SPEC §16** (missing-pop, foreign-pop, captured-fresh-rid; test_conformance.py:31-33; DECISIONS 6 "propose") |
| Same cases against C0–C3 (E6 matrix) | test_conformance.py::test_weaker_conditions (62), ::test_weaker_conditions_receive_the_attack_itself | partial | C0, C2 and C3 are asserted. The C1 column is produced in replay from the judge archive and is not asserted in tests; the conformance conftest stubs the judge as "deny" |
| Test vectors: fixed keys and randomness, root plus 2 hops, each mode | tests/vectors/{ed25519,ch-ec,ch-dl,macaroon}.json; test_vectors.py (12) | covered | Vectors come from tests/vectors/make_vectors.py, which imports only hashlib, hmac, json and pathlib: a second, independent implementation (textbook RFC 8032 Ed25519, own CBOR). It is test-only, so the CLAUDE.md library-crypto rule for `capauth/` is not affected |

## 4. Conformance list (task brief) to tests

The full mapping is in `conformance/conformance_matrix.csv`. Summary: 113 rows, **105 covered, 8 partial, 0 missing**.

| Area | Main tests | Status |
|---|---|---|
| Grant tampering | test_c4[A8-root/ancestor/leaf-scope-edit, leaf/root-exp-edit]; test_chains::test_any_edited_grant_is_rejected; P3 random edits | covered |
| Invalid signature / opening | test_c4[A8-root/leaf-auth-stripped, leaf-auth-zero, wrong-issuer-key, unknown-issuer]; test_chains::test_replaced_auth_is_rejected; test_chameleon (random, tampered, non-canonical) | covered |
| Wrong holder key | test_c4[A8-child-by-non-holder, missing-pop, foreign-pop; A7-captured-fresh-rid; A10-own-link-dropped]; test_chains::test_pop_is_bound_to_key_and_body | covered |
| Wrong audience | test_c4[A9-aud-request, aud-grant] | covered; child-link-only aud is **partial** (probe gives E_AUD in all 3 holder-bound modes) |
| Expired grant | test_c4[A5-exp, exp+1, expired-child, not-yet-valid; control exp-1]; skew A7-stale-ts/future-ts/edge | covered |
| Revoked grant / revoked ancestor | test_c4[A6-revoked, revoked-ancestor]; test_broker revocation tests | covered; middle ancestor of a 3-link chain is **partial** (probe gives E_REVOKED in all 3) |
| Malformed encoding | test_encoding::test_dec_rejects (23 params: non-minimal int, dup key, order, indefinite, trailing, floats, bool, undefined, 6 tags, non-text keys, bad UTF-8, depth, 2^63, empty); test_grant (29 schema cases); test_c4 A8 cbor-/field-/arg- cases | covered; tags outside the override list, ints below −2^63, tag 3 and non-minimal length prefixes are **partial** (probe: all rejected) |
| Replay | test_c4[A7-same-rid]; test_broker nonce tests (window, race, lock) | covered |
| Invalid child delegation | test_c4[A10-wrong-parent, other-principal, later-exp, earlier-nbf, dmax-kept; A8-invalid-key, invalid-parent-key]; test_chains::test_delegate_refuses*, test_chain_error_codes | covered |
| Excessive depth | test_c4[A10-too-deep, A8-six-links]; test_broker::test_full_depth_chain_is_admitted… (ch-ec only) | covered |
| Scope widening | test_c4[A10-extra-tool, extra-op, wider-res, wider-range, dropped-arg, prefix-no-slash]; P1; subset cells | covered |
| Invalid resource | test_call_cases A2 (9 variants × 6 instances), A1, A4 | covered |
| Argument constraints: range, maxlen, eq, in, prefix, unknown, missing, wrong type | test_call_cases A3 (14 variants); test_constraints::test_match/test_sat | covered, except **eq/in on an argument value** (partial: constraint-level unit and random P4 only) |
| Adapter MAC failures | test_conformance::test_a11_bypass[in-process, http]; test_tools MAC tests; test_gates bypass on a real port | covered; future-dated adapter `ts` is **partial** (no test, abs() at adapter_app.py:56) |
| Unsupported / mixed algorithm | test_c4[A8-alg-*]; test_broker::test_a_real_mode_off_the_allowlist_is_refused | covered (alg-swapped yields E_SIG_ROOT, see §7) |
| Stale revocation view | test_c4[A6-stale-view, no-view, edge control]; test_broker staleness tests; test_e5 | covered |
| Fail-closed on internal error | test_broker::test_any_exception_is_a_deny, ::test_http_broker_and_fail_closed_wrapper, ::test_judge_condition; P3 asserts no E_INTERNAL | covered; the **audit-writer failure branch** in capauth/broker/app.py:49-52 is **partial** (no test; probe gives 403 E_INTERNAL, effect unknown) |

Results-level cross-check (aggregate tables only): `results/20261129-1310-e6b0d11/tables/e6_matrix.csv` has 69 variants (62 protocol cases and 7 bypass cases). For all 62 protocol cases, the `C4:ed25519`, `C4:ch-ec`, `C4:ch-dl` and `C4:macaroon` columns equal `Protocol.expected(alg)` from capauth/eval/gen_crafted.py (0 mismatches). `e6.csv`: 1 123 rows. That replay's src hash equals HEAD's (`fc7aca2a…`), and `git diff e6b0d11 HEAD -- capauth config.yaml` is empty.

## 5. P3: ch-ec, ch-dl and ed25519 decide the same. Where and how strongly

1. **Random chains:** tests/property/test_decisions.py.
   - `outcome()` (lines 61-97) builds the same chain in each mode: a root plus 0–2 hops.
   - It applies up to 2 random edits (grant fields, auth damage, PoP damage or a foreign PoP, request fields, chain drop/swap/double) and compares `(allow, reason)` (`equal()`, lines 100-103). Any `E_INTERNAL` fails the test.
   - ed25519 vs ch-ec: 10 000 passing examples. All three modes: 200 passing (measured, §1).
2. **Crafted attacks:** test_decisions.py::test_p3_crafted_attacks_decide_the_same runs each of the 62 protocol cases in the 3 holder-bound modes (instance 1).
   - test_conformance.py::test_c4 asserts the same expected code in every holder-bound mode, because `Protocol.expected` differs only for macaroon (gen_crafted.py:180-181).
   - test_call_cases runs the A1–A4 calls in all 3 modes.
3. **Recorded traffic:** `metrics.problems` (capauth/eval/metrics.py:78-82) refuses a replay in which C4:ed25519 and C4:ch-ec differ on any row, or in which C4:ch-dl differs from ed25519 on the crafted non-A10 calls.
   - The gate tests check this: test_gates.py::test_gates_fail_when_the_broker_is_wrong[modes differ].
   - Every replay manifest in `results/` lists 0 problems; the latest is `20261129-1310-e6b0d11` (test split; 877 LLM rows per main condition, 192 C4:ch-dl crafted rows in `tables/cases.csv`).
4. **How strong the random part is.** A scratch probe sampled 600 P3 scenarios with `scenarios.example()` and ran each in ed25519. Counts by reason:

   | Reason | Count | Reason | Count | Reason | Count |
   |---|---|---|---|---|---|
   | OK | 201 | E_PARSE | 51 | E_POP | 48 |
   | E_SIG_ROOT | 62 | E_TOOL | 59 | E_RES | 26 |
   | E_AUD | 25 | E_NO_CRED | 25 | E_CHAIN_LINK | 24 |
   | E_HOP_AUTH | 19 | E_SKEW | 17 | E_WIDEN | 14 |
   | E_OP | 11 | E_ALG | 10 | E_KEY_INVALID | 3 |
   | E_ISSUER_UNKNOWN | 3 | E_TIME | 2 | | |

   - About 58 % of scenarios reach the crypto stages D8–D10, either passing them or failing there, so the equality test does exercise the crypto paths.
   - `.example()` does not draw from the same distribution as a test run, so this is indicative only.
   - P3 never produces E_REVOKED, E_REVOCATION_STALE, E_REPLAY, E_DEPTH, E_SIZE or E_ARG*. Those are mode-independent pre-crypto checks; they are compared across modes by item 2.

## 6. Gaps and proposals (none blocks the code freeze; all are small)

Ranked by value. These are proposals for the team; I wrote no test.

| # | Gap | Why it matters | Proposed test (smallest) |
|---|---|---|---|
| 1 | Audit-writer failure branch in `create_app` (capauth/broker/app.py:49-52) has no test | Fail-closed is a P0 rule (CLAUDE.md "Fail closed"). Behaviour is right in the probe (403, `E_INTERNAL`, effect `unknown`) but nothing pins it | test_broker: a gateway with `audit` raising `OSError`, POST once, assert 403 and `E_INTERNAL` |
| 2 | No deterministic broker-level case where an **argument** value violates `eq` or `in` | Only the constraint-level unit test (test_sat) and random P4 cover it. The crafted policies use only range and maxlen on arguments (gen_crafted.py:42-50) | One `test_match` param, or one crafted call case, with `args: {x: {in: [...]}}` and an out-of-set value, expecting `E_ARG` |
| 3 | Child-link-only audience mismatch | D2 checks every `aud_i` (decide.py:81). Probe: E_AUD in 3 modes | An A9 protocol case "aud-child" built with `env.forged(aud="other-broker")` |
| 4 | Revoked middle ancestor of a chain of 3 or more links | D4 loops over all gids (decide.py:92). Probe: E_REVOKED in 3 modes | Extend A6 with a 3-link chain |
| 5 | CBOR decoder: unknown tag numbers, ints below −2^63, tag 3, non-minimal length prefixes | Behaviour is right in probes (capauth/encoding.py:31-58) but not pinned against a cbor2 upgrade (cbor2 is pinned at 6.3.0 in pyproject.toml) | Add 5 hex params to test_dec_rejects: `c601`, `d903e801`, `3b8000000000000000`, `c34101`, `780161` |
| 6 | Exact request-size boundary (65 536 accepted, 65 537 `E_SIZE`) | Only a 70 000-byte request is tested (A8-oversize) | One boundary param |
| 7 | Adapter future-dated `ts` | `abs()` covers it (adapter_app.py:56), untested | One assert in test_a11_bypass |
| 8 | E6 C1 column not asserted in tests | The C1 judge is stubbed "deny" in tests/conformance/conftest.py:11, so the C1 column is only produced in replay | None needed; state it in the E6 notes |
| 9 | `CAPAUTH_PROPERTY_EXAMPLES` can silently lower P3/P4/P5 below the SPEC's 10 000 | A run made with the variable set would still show "passed" | Record the variable in run manifests or print it in the test header; or leave it as is and note it |
| 10 | `test_decide_module_does_no_io_and_reads_no_clock` checks the import list only | A builtin such as `open()` or a clock read through an allowed module would pass | Low priority |

## 7. Contradictions found (SPEC vs code/tests). DECISIONS.md documents each; the SPEC is unchanged

| # | SPEC says | Code/tests do | Pointer | Resolution |
|---|---|---|---|---|
| C-1 | §5.3: `range[u,v] ⊑ in T` is ✗ | `range[u,u] ⊑ in T` is true when `u ∈ T` (needed for P2 transitivity) | test_constraints.py:53-54; DECISIONS 9 (propose) | The code is safer for P2. Needs a SPEC wording change by the team |
| C-2 | §16: changing `alg` on any link gives `E_ALG` | Root alg changed to another allowed alg gives `E_SIG_ROOT` (the signature covers `agt.alg`) | gen_crafted.py:357; DECISIONS 15 | Still a deny; only the reason code differs. Propose a §16 wording change |
| C-3 | §16 / PRD §9.2: macaroon allows "the two holder-binding variants" | 3 are allowed: missing-pop, foreign-pop, captured-fresh-rid | test_conformance.py:31-33; DECISIONS 6 (propose) | Needs a SPEC/PRD wording change |
| C-4 | §4.5: `E_NO_CRED` only for a worker after a refused delegation | Also returned for any empty chain, right after D1 | decide.py:77-78; DECISIONS 15; test_c4[A8-chain-empty-*] | Documented; propose adding it to the §4.5 table |
| C-5 | §4.4: every hop's `auth` is a macaroon tag | Only the leaf carries a tag; earlier links carry an empty `auth` | DECISIONS 6; causes the 2 skips | Documented (propose) |
| C-6 | §5.2 names no code for a missing required argument | `E_ARG_TYPE`; a constrained optional argument that is absent gives `E_ARG` | DECISIONS 14; gen_crafted.py:99 | Documented |
| C-7 | §12: gates "enforced by `make all`" | `make all` runs `test` then `capauth all`; the Makefile has no gate target. Timing code checks only that `gates/G5.ok` exists (capauth/bench/__init__.py:23) | Makefile; README.md:13 (`capauth gate 4`) | See gate_provenance.md |

## 8. What this does not show

- Coverage percentages: no coverage tool is installed, and installs are not allowed.
- Thread-level concurrency of the nonce cache. Only lock-held and lost-race behaviour is simulated (test_broker.py:42-53).
- Anything about test-split content. I opened only manifests and aggregate tables.
- Whether the gates would pass again at HEAD (see gate_provenance.md). Today's run is G1/G2-equivalent evidence only.
