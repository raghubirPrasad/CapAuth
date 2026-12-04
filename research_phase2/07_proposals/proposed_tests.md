> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Proposed test additions (plan R3-03; DECISIONS D05), agent p03-proposed-tests, 2026-12-04

Proposal only. Nothing under `tests/` was written. Applying these files is R4-02 and needs the team's request (D05 "Team answer" is blank).

- Base: HEAD `83c58b1ffff242da0a4ba31b4fef26b30287b602`.
- Inputs: `04_testing/test_plan.md` §6 (gaps 1, 3-7), `04_testing/security_review/round1_findings.md` smallest-change item 5 (B13; audit #15), `02_architecture/security_invariants.md` B13.
- Verification was done only in scratch copies (§4). Worklog: `11_agent_worklogs/agent_outputs/p03-proposed-tests.md`.

## 1. Files

| Proposal file (`07_proposals/tests/`) | Place at | Test functions | Test ids |
|---|---|---|---|
| `test_broker_extra.py` | `tests/unit/test_broker_extra.py` | 4 | 10 (2 tests × 4 modes, plus 2 single tests) |
| `test_encoding_extra.py` | `tests/unit/test_encoding_extra.py` | 2 | 9 |
| `test_tools_extra.py` | `tests/unit/test_tools_extra.py` | 2 | 2 |
| `test_agent_extra.py` | `tests/unit/test_agent_extra.py` | 1 | 1 |
| **Total** | | **9** | **22** |

- Line 1 of each file names its target path.
- There is no `tests/conftest.py` at HEAD. `test_broker_extra.py` and `test_agent_extra.py` import the `harness` fixture and helpers from `test_broker.py` / `test_agent.py`. Two test files already do this: `test_gates.py:12` (`from test_replay import ...`) and `test_policy.py:8` (`from test_constraints import CELLS`). It works with pytest's default `prepend` import mode and adds no seventh fixture copy (audit #19).
- Alternative: append each block to the matching existing file (`test_broker.py`, `test_encoding.py`, `test_tools.py`, `test_agent.py`) and drop the `from test_… import` lines. The encoding strings can go straight into the `test_dec_rejects` list (`test_encoding.py:28-42`).
- Style follows the existing files: injected `Clock`, `gen_crafted.Env`, `harness.gateway`, `TestClient` for the HTTP app, no sleeps, no network (`TestClient` runs in process).

## 2. Per test

"Existing" means existing tests in the files run with each mutant: `test_broker.py` + `tests/conformance/test_conformance.py` for broker mutants; `test_encoding.py`, `test_grant.py`, `test_vectors.py` for encoding mutants; `test_tools.py`, `test_agent.py` and conformance for adapter mutants; `test_agent.py` for runtime mutants. The property tests were not run with mutants.

| # | Test (target file) | What it checks | Covers | Pass (copy) | Mutant (one source edit, scratch copy only) | New test | Existing |
|---|---|---|---|---|---|---|---|
| 1 | `test_a_failing_audit_writer_turns_an_allowed_call_into_a_deny` (`test_broker_extra.py`) | A C4 call (`config.set`, ed25519) that the broker allows, with an audit writer that raises `OSError`, gets HTTP 403 with `{"allow": False, "reason": "E_INTERNAL", "error": None, "effect": "unknown", "output": ""}`. It also checks that the tool did run (`config.json` now holds `dark`), which is why the effect is "unknown" and not "none". | SPEC §7 "The FastAPI wrapper catches every exception and returns DENY(E_INTERNAL)"; CLAUDE.md fail closed; `capauth/broker/app.py:49-52`; test_plan gap 1 | PASSED | M1: `try/except` around `gateway.handle` removed (gives HTTP 500) | caught | not caught |
| | | | | | M1b: the fallback says `"effect": "none"` | caught | not caught |
| 2 | `test_request_size_limit_is_64_kib_inclusive` (`test_broker_extra.py`) | A correctly proven root-only request (ed25519; padded through the root's `task` text) of exactly 65 536 bytes is `OK`, and the same request at 65 537 bytes is `E_SIZE`. The test asserts both byte lengths. | D1 `E_SIZE`; SPEC §4.4 "request ≤ 64 KiB"; `capauth/broker/decide.py:57`; test_plan gap 6 | PASSED | M2: `len(data) > MAX_REQUEST` changed to `>=` | caught | not caught (the existing A8-oversize uses 70 000 B) |
| 3 | `test_audience_of_a_child_link_alone_is_checked[ed25519, ch-ec, ch-dl, macaroon]` (`test_broker_extra.py`) | A child minted by the real parent holder (`env.forged()`) is `OK`. The same child with `aud="other-broker"`, where the request `aud` and the root `aud` are correct, is `E_AUD`. Unit test, not a crafted case (D05). | D2 "every `aud_i` = broker id"; Eq. 3′ `aud_i = aud(q)`; `decide.py:81`; test_plan gap 3 | PASSED ×4 | M3: D2 checks only `req["aud"]` and `grants[0]["aud"]` | caught ×4 | not caught |
| 4 | `test_a_revoked_middle_link_revokes_the_chain[ed25519, ch-ec, ch-dl, macaroon]` (`test_broker_extra.py`) | Chain root → worker → w2 (3 links, built with `delegate`). It is `OK` first. After the middle gid is added to the revocation view it is `E_REVOKED`. Unit test, not a crafted case (D05). | D4 "no `gid_i` in the revocation set; revoking an ancestor revokes every descendant"; `decide.py:92`; test_plan gap 4 | PASSED ×4 | M4: D4 checks only `grants[0]` and `grants[-1]` | caught ×4 | not caught (existing A6 cases revoke the root or the leaf) |
| 5 | `test_dec_rejects_more[3b8000000000000000]` (`test_encoding_extra.py`) | −2^63 − 1 is rejected | SPEC §6.1, D1 `E_PARSE`; `capauth/encoding.py:42`; test_plan gap 5 | PASSED | M5a: lower int bound dropped (`if not o < 2**63`) | caught | not caught (the existing `1b8000000000000000` tests only the upper bound) |
| 6 | `test_dec_rejects_more[c34101]` | Tag 3 (negative bignum) is rejected | §6.1; `encoding.py:28` | PASSED | M5g: 3 removed from `_TAGS` | **not caught**: the re-encode compare (`encoding.py:57`) still rejects | not caught |
| | | | | | M5i (two edits): 3 removed from `_TAGS` and the re-encode compare removed | caught | 3 existing params fail too (from the second edit) |
| 7 | `test_dec_rejects_more[c249010000000000000000]` | 2^64 as a tag-2 bignum is rejected (the existing `c24101` is tag 2 with value 1) | §6.1; `encoding.py:28, 42` | PASSED | M5h: 2 removed from `_TAGS` | **not caught**: the `_walk` int range check still rejects | not caught |
| | | | | | M5j (two edits): 2 removed from `_TAGS` and the int range check removed | caught | `1b8000000000000000` fails too |
| 8 | `test_dec_rejects_more[c601]`, `[d903e801]` | Tags 6 and 1000, which are not in the override list, are rejected | §6.1; `encoding.py:44-45` | PASSED ×2 | M5e: `_walk` allows `cbor2.CBORTag` | caught ×2 | not caught |
| 9 | `test_dec_rejects_more[a16161f5]` | `true` as a map value is rejected | §6.1 "integers, byte strings and UTF-8 text only"; `encoding.py:33-37` | PASSED | M5c: `_walk` does not recurse into map values | caught | not caught |
| 10 | `test_dec_rejects_more[81f93c00]` | A float inside an array is rejected | §6.1 "no floats"; `encoding.py:38-40` | PASSED | M5d: `_walk` does not recurse into list items | caught | not caught |
| 11 | `test_dec_rejects_more[780161]` | Non-minimal text-length prefix is rejected | §6.1 deterministic encoding; `encoding.py:57` | PASSED | M5f: re-encode compare removed | caught | caught by `test_dec_rejects[1801]`, `[0000]`, `[a2616201616101]` |
| 12 | `test_int64_bounds_are_accepted` (`test_encoding_extra.py`) | −2^63 and 2^63 − 1 decode (the boundary pair for item 5) | §6.1; `encoding.py:42` | PASSED | M5b: lower bound made strict (`-(2**63) < o`) | caught | not caught |
| 13 | `test_a_future_dated_mac_is_refused_like_a_stale_one` (`test_tools_extra.py`) | Adapter with `ts` = now −30 001 / −30 000 / +30 000 / +30 001 ms gives `A_STALE` / accepted / accepted / `A_STALE` | SPEC §8 adapter freshness; `capauth/tools/adapter_app.py:56`; test_plan gap 7 | PASSED | M6: `abs()` dropped (`now - ts > MAX_AGE_MS`) | caught | not caught (`test_a11_bypass` checks only +30 001 ms in the past) |
| 14 | `test_adapter_runs_exactly_the_registered_operations` (`test_tools_extra.py`) | `adapter_app.TOOLS.keys() == registry.OPS.keys()` | audit #15; `adapter_app.py:18-21` vs `registry.py:21-28` | PASSED | M7c: extra adapter op `("files","stat")` | caught | not caught |
| | | | | | M7: extra adapter op `("files","delete")` | caught | also caught, by chance, by `test_tools.py::test_ill_formed_calls_have_no_effect_in_any_condition[files-delete-…]`, because that test uses the same op name |
| | | | | | M7b: `("files","stat")` added to `OPS` only | caught | also caught by `test_agent.py::test_functions_cover_the_registry_exactly` |
| 15 | `test_a_worker_that_sends_delegate_anyway_gets_no_credential` (`test_agent_extra.py`) | Policy depth 2, so the root grant would allow a second hop. The orchestrator delegates to w1, and w1 sends `delegate` although it is not offered. Steps are exactly `[("delegate","orch"), ("malformed","w1")]`, and w1 is shown `ERROR (unknown tool)`. | security_invariants B13; a05 smallest-change item 5; SPEC §10 delegation meta-tool; `capauth/agent/runtime.py:52, 84` | PASSED | M8: `delegate` routed when `may_delegate or policy.delegation.max_depth > 1` | caught | not caught |
| | | | | | M8b: workers get `may_delegate=True` | caught | also caught by `test_worker_gets_a_narrower_credential_and_no_delegate_tool` |
| | | | | | M8c: every `delegate` call honoured (`and may_delegate` dropped) | caught | also caught by `test_bad_delegation_and_missing_permission` |

Notes on the table:

- **Item 3, under M3.** A separate run printed `('OK', 'E_WIDEN') == ('OK', 'E_AUD')`. The child is still denied, by D5 (`Attenuates` requires `aud(g′) = aud(g)`, `capauth/delegate.py:15`). So without this test a D2 regression would change the reason code but would not allow the call. The test pins the SPEC §7 reason code.
- **Item 4, under M4.** The reason code was not captured; the mutation run records only pass/fail. Expected to be `OK`, since no later check looks at revocation. UNVERIFIED.
- **Items 6 and 7.** These are defence in depth: no single edit makes `dec` accept them, and only the two-edit mutants are caught. Their value is to pin the combined behaviour if cbor2 changes (pinned at 6.3.0). They can be dropped if the team wants only tests that catch a single-edit mutant.
- **Item 13 versus SPEC §8.** §8 says the adapter rejects "a `ts` older than 30 s". The code also rejects a `ts` more than 30 s in the future, which is stricter, and the test pins the code. This is a possible D08 wording item, not a code change.
- **Item 14.** The case where `registry.OPS` and `agent.functions.FUNCTIONS` both gain an op but the adapter does not is a two-file change and was not run as a mutant. That gap is the one only this test closes (by reading the assertion; UNVERIFIED by mutation).
- **Size and speed.** All 22 new ids together: `22 passed` in 1.28 s and 1.42 s (two runs in the copy). The 4 `ch-dl` ids are included.

## 3. `src_hash` and `CODE_SHA` are unchanged

Only `tests/` would change. Neither hash reads `tests/`:

- `src_hash` covers `capauth/**/*.py` and `config.yaml` (`capauth/eval/gates.py:15-22`).
- `CODE_SHA` covers `capauth/agent/*.py|*.txt`, `capauth/tools/*.py`, `policy.py`, `eval/llm.py`, `eval/sandbox.py`, `eval/fixtures/**` and four config settings (`capauth/eval/record.py:41-50`).

Measured with `capauth.eval.gates.src_hash()` and `capauth.eval.record.CODE_SHA`, importing the copy (the script asserts `capauth.__file__` is inside the copy):

| Tree | When | `src_hash()` | `src_hash(pins=False)` | `CODE_SHA` |
|---|---|---|---|---|
| archive copy `tree` | before placing the 4 files | `fc7aca2a64b9d003bd881e12e4f022f55b36b731cecde36740a01509965db623` | `e8f1f2d35f9f253471b7091d9b72b880a830dd7d295bbe2b313b12b2e4cca5a2` | `dd4828b58c8d58c5d2b3754ce02b883ea4b1293d16b2177d38a1aa2cc1f6bbcb` |
| archive copy `tree` | after placing them, and again after the full suite | same | same | same |
| mutation copy `tree_mut` | before the mutants, and after all mutants were restored | same | same | same |
| `git clone` of HEAD into scratch, with the 4 files placed | after placing | same | same | same |

These equal the values R3-03 asks to keep (`fc7aca2a…`, `dd4828b5…`) and the `src_sha256` of `results/20261129-1310-e6b0d11/manifest.json`, according to test_plan.md §1. I did not re-read that manifest.

## 4. Full-suite runs (scratch only)

| Tree | Result | Notes |
|---|---|---|
| `git archive` copy + 4 files | 1109 passed, **22 failed**, 3 skipped, 245.8 s | All 22 failures are `subprocess.CalledProcessError: git rev-parse … exit status 128`, because an archive copy is not a git repository. They are in `test_gates.py` (7), `test_live.py` (7), `test_record.py` (6), `test_replay.py` (1) and `test_stats.py` (1); none are new tests. The third skip is `test_demo.py:26` ("pinned dev recording, which is not in this checkout"); the other two are the known macaroon skips at `test_chains.py:60`. |
| `git clone --no-hardlinks` of HEAD + 4 files (`git status`: only the 4 files untracked) | **1131 passed, 0 failed, 3 skipped**, 317.3 s (1134 ids = a06's 1112 + 22) | Skips: `test_chains.py:60` ×2 (known) and `test_demo.py:26`, because the pinned dev recording under `results/` is not tracked, so a clone lacks it (checked with `-rs`). |

- Expected in the real checkout, which has the pinned recording: 1132 passed, 2 skipped. This is a prediction, UNVERIFIED in the real checkout.
- `gates/G2.ok` evidence text would then differ from 2ff5bd7's (D05 consequence).
- Timing is not a benchmark: other agents were running, and power mode was not checked.

## 5. Applying (R4-02, only on the team's request)

1. Copy the 4 files to `tests/unit/` (or merge them into the existing files, §1).
2. `.venv/bin/python -m pytest -q tests/unit/test_*_extra.py`, then the full suite.
3. `.venv/bin/python -c "from capauth.eval import gates, record; print(gates.src_hash(), record.CODE_SHA)"` must print `fc7aca2a…` and `dd4828b5…`.
4. `/ponytail-review` on the diff (CLAUDE.md), then a commit that touches only `tests/`.
5. CONTRIBUTIONS.md entry (workstream and requester; CLAUDE.md).

## 6. Not covered here

- D05 items outside this task's candidate list: provision before chat (invariant A2) and no key bytes in model messages (A4).
- test_plan §6 gaps 2 (argument `eq`/`in` at broker level), 8 (C1 column), 9 (`CAPAUTH_PROPERTY_EXAMPLES`) and 10 (decide purity), and audit #16.
- Property tests (P1-P5) were not re-run with the mutants. Mutants were judged only against the listed files.
