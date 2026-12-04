> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Security invariants: where enforced, which tests, status (a05-security, round 1)

- HEAD `83c58b1`. Test pointers are `file:line` of the test function.
- "Crafted X" = a `Protocol` row in `capauth/eval/gen_crafted.py:324-387`. Each row is asserted per C4 mode by `tests/conformance/test_conformance.py:18` (`test_c4`).
- Status values:
  - **Tested**: a regression test asserts it.
  - **Partial**: some cases are tested, others are not.
  - **No test**: holds by reading the code or by a probe, but nothing would catch a regression.
  - **Not enforced**: the property does not hold.
- Local check this round: `pytest` on test_broker, test_chains, test_agent, test_tools, test_constraints, test_grant, test_policy, test_encoding, test_chameleon, test_vectors and conformance gave **919 passed, 2 skipped** (27.6 s). Property tests and the full 1110-test suite were not re-run.

## A. Scope origin and the model boundary

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| A1 | Root scope comes only from the trusted policy (`policy.scope()`, or `ANY_SCOPE` in permissive) | `capauth/enforcers/c4_capability.py:27-32`; `capauth/issuer.py:20-24` | `tests/unit/test_broker.py:254` (nbf/exp/dmax from the policy); `test_broker.py:240` (worker confined); P4 `tests/property/test_decisions.py:129` | Partial. No test asserts `grant.scope == policy.scope()` directly |
| A2 | The root grant exists before the first model turn | `capauth/agent/runtime.py:34-37` | none | No test. Probe Q5: order `['provision', 'chat']` |
| A3 | Nothing the model outputs reaches `provision`/`issue` | `runtime.py` has no such path; `requested_scope` drops every key except `tool`/`resource` (`capauth/agent/delegation.py:17-27`) | indirect: `tests/unit/test_agent.py:119` (widening refused), `test_agent.py:112` | No direct test (structural) |
| A4 | The model never sees key or grant bytes | `runtime.py:39-53` (messages hold only prompt, tool text and reason codes); `functions.specs` (`capauth/agent/functions.py:28-34`) | `test_agent.py:99` checks system prompt content only | No test. Probe Q5: 12 byte strings (5 secret files plus the worker chain's gids, auths, pks and sk) searched in every message and tool spec, 0 found |
| A5 | Unknown functions or ill-typed arguments never reach a tool | `functions.normalise` (`functions.py:52-73`); `registry.schema_error` at D6 and again in the adapter (`capauth/tools/registry.py:32-41`, `capauth/tools/adapter_app.py:68`) | `test_agent.py:42,49,158`; `tests/unit/test_tools.py:99` | Tested |
| A6 | Argument bounds of a child come from the policy, never the model | `delegation.requested_scope` (`delegation.py:7-28`); `policy.inherit_args` (`capauth/policy.py:114-129`) | `tests/unit/test_policy.py:71,79`; `test_agent.py:99` | Tested |
| A7 | A malformed or missing policy stops the run before any model turn | `TaskPolicy` strict model (`policy.py:14-94`); `Issuer.issue` `check_scope` (`issuer.py:21`); `gen_corpus.load` (`capauth/eval/gen_corpus.py:371-376`) | `test_policy.py:57` (17 bad edits), `test_policy.py:65`; `tests/unit/test_corpus.py:107` (test-split tamper) | Partial. A missing policy file raises `FileNotFoundError` (`gen_corpus.py:376`), but no test covers it |
| A8 | File `eq`/`in` resources in a policy are canonical paths | not enforced: `Entry._meaningful` checks only the type (`policy.py:32-37`) | none | Not enforced (F11). Probe 4: a policy with `{eq: /docs/project-a/../hr/reviews.md}` loads, and C4 allows the call, which reads the HR file. Children that the model asks for with `..` are refused (`E_WIDEN`, probe 4) |

## B. Delegation (Eq. 4′) and chains

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| B1 | Child scope ⊑ parent scope (tool, op, res, args) | `capauth/delegate.py:13-16`; `capauth/constraints.py:59-87` | Crafted extra-tool, extra-op, wider-res, wider-range, dropped-arg; `tests/unit/test_constraints.py:59,116`; P1 `tests/property/test_subset.py:13,23`; P2 `test_subset.py:30,37`; `tests/unit/test_chains.py:133`; `tests/property/test_decisions.py:141` | Tested |
| B2 | Child `nbf` >= parent `nbf`, child `exp` <= parent `exp` | `delegate.py:14` | Crafted later-exp, earlier-nbf, expired-child; `test_chains.py:133` | Tested |
| B3 | `dmax` strictly decreases; hops <= root `dmax` | `delegate.py:15,24-25` | Crafted dmax-kept, too-deep; `test_broker.py:84`; `test_chains.py:118` | Tested |
| B4 | At most 5 links | `capauth/grant.py:8`; `capauth/broker/decide.py:61-62` | Crafted six-links; `test_broker.py:63` (5 links admitted) | Tested |
| B5 | Same `sub` on every link | `delegate.py:15` | Crafted other-principal; `test_chains.py:142` | Tested |
| B6 | Every `aud` equals the broker id | `decide.py:80-82` (D2); `delegate.py:15` | Crafted aud-request, aud-grant (root); `test_chains.py:142` (child, library); P3 mutates `aud` (`test_decisions.py:35,51`) | Tested |
| B7 | `par` links each child to its parent's `gid` | `delegate.py:16,22-23` | Crafted wrong-parent; `test_chains.py:77` | Tested |
| B8 | Each hop is authorised by the parent holder's key | `capauth/chains/ed25519.py:40-42`; `capauth/chains/chameleon.py:23-25`; `capauth/chains/macaroon.py:33-42` | Crafted child-by-non-holder, leaf-auth-stripped, leaf-auth-zero, leaf-scope-edit, leaf-exp-edit; `test_chains.py:47,57,66` | Tested |
| B9 | One alg per chain, and on the allowlist | `decide.py:103-107` (D8); `delegate.py:38-39` | Crafted alg-unknown, alg-mixed, alg-not-allowed, alg-swapped; `test_chains.py:127`; `test_broker.py:56` | Tested. An alg on the allowlist but missing from `MODES` gives `E_INTERNAL`, not `E_ALG` (probe 3; fail closed) |
| B10 | Revoking an ancestor revokes every descendant | `decide.py:92-93` | Crafted revoked, revoked-ancestor | Tested |
| B11 | Holder key is valid (canonical, prime-order subgroup, not small order) | `capauth/chameleon/ec.py:32-39`; `capauth/chameleon/dl.py:40-42`; `ed25519.py:28-31` | Crafted invalid-key, invalid-parent-key; `test_chains.py:107`; `tests/unit/test_chameleon.py:79,83,89` | Tested |
| B12 | Root signed by a pinned issuer; the cache never admits a tampered root or outlives a key change | `decide.py:36-52,108-112` | Crafted root-scope-edit, root-exp-edit, root-auth-stripped, unknown-issuer, wrong-issuer-key; `test_broker.py:91,175,183` | Tested |
| B13 | Workers cannot delegate (runtime depth is 1) | `runtime.py:52,84` | `test_agent.py:99` (tool not offered), `test_agent.py:127` (depth 0) | Partial. A worker that sends a `delegate` call anyway is turned away (`ERROR (unknown tool)`, probe 4), but no test covers it |
| B14 | Library and broker apply the same Eq. 4′ | `delegate.chain_error` used by both (`delegate.py:43`, `decide.py:95`) | `test_broker.py:229,270`; `tests/unit/test_replay.py:58,163` | Tested |
| B15 | The AdM opening uses a fresh nonce; many openings do not leak `x` | `capauth/chameleon/base.py:37-45` | `test_chameleon.py:23,63,73` | Tested |

## C. Request freshness, replay, revocation

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| C1 | `abs(ts - t) <= 30 s` and `nbf <= t < exp` for every link | `decide.py:83-87` | Crafted exp, exp+1, exp-1-is-valid, not-yet-valid, stale-ts, future-ts, edge-ts-is-valid | Tested |
| C2 | A `rid` is accepted at most once while its `ts` is fresh | `capauth/broker/nonce_cache.py:11-23`; `decide.py:100-102,121-122` | Crafted same-rid; `test_broker.py:35,49,164` | Tested within one process |
| C3 | Concurrent copies of one request: exactly one `OK` | `NonceCache` lock (`nonce_cache.py:14-23`) | `test_broker.py:42` (lock held), `test_broker.py:49` (race loser gets `E_REPLAY`) | Tested by proxy. Probe P2: 16 threads x 3 trials, exactly 1 `OK` each time |
| C4 | Replay is still refused after a broker or adapter restart | not enforced: in-memory state | none | Not enforced (F1). Probe P1/P4: replay accepted after restart within 30 s |
| C5 | Replay is refused across broker instances | not enforced | none | Not enforced (F2); single-instance deployment as built |
| C6 | Nonce window >= 2 x skew | `c4_capability.py:21-22` | `test_broker.py:338` | Tested |
| C7 | PoP is bound to the leaf key and the full request (incl. call, rid, ts, aud, chain) | `decide.py:118-120`; mode `verify_pop` | Crafted missing-pop, foreign-pop, captured-fresh-rid, own-link-dropped; `test_chains.py:91,101` | Tested (macaroon expected to pass, `test_conformance.py:31`) |
| C8 | Revocation view missing or stale -> deny (not in TTL mode) | `decide.py:88-91` | Crafted stale-view, no-view, edge-view-is-valid; `test_broker.py:156,263,312`; E5 stale mode (`tests/unit/test_e5.py:49,59`) | Tested |
| C9 | Snapshots are issuer-signed, newer-only, `as_of` within skew | `capauth/broker/revocation.py:28-42` | `test_broker.py:120` | Tested within one process. Not across restart (F6, probe P5) |
| C10 | Issuer restart does not stall a running broker | DECISIONS item 18 says `seq` is an ns clock | none | Not enforced in E5 code: `seq = itertools.count(1)` (`capauth/bench/e5_revocation.py:49,62`) (F7). Fails closed (`E_REVOCATION_STALE`), so availability only |

## D. Parsing, failure handling, broker-adapter boundary

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| D1 | Request <= 64 KiB, strict deterministic CBOR, exact shape | `decide.py:55-65`; `capauth/encoding.py:48-59`; `grant.py:47-99` | Crafted cbor-truncated, cbor-trailing, cbor-duplicate-key, field-*, arg-*, oversize; `tests/unit/test_encoding.py:43`; `tests/unit/test_grant.py:38` | Tested at the broker. The HTTP body is read in full before the size check (`capauth/broker/app.py:50`) |
| D2 | Any exception -> deny `E_INTERNAL`; no allow with a deny reason | `capauth/enforcers/base.py:49-56`; `decide.py:30-33`; `app.py:25-29,49-53` | `test_broker.py:145,200,312` | Tested |
| D3 | Pre-auth work is bounded | none | none | Not enforced (F3): forged 62 682-byte request takes 13.46 s before `E_ISSUER_UNKNOWN` (probe 3). DoS is out of scope per SPEC §2 |
| D4 | Adapter runs only fresh, unreplayed, broker-MACed calls | `adapter_app.py:41-60` | `test_conformance.py:70` (A11 in-process and HTTP); `test_tools.py:78,104`; G3 `_bypass` (`capauth/eval/gates.py:60-78`) | Tested |
| D5 | Adapter caps body size before parsing untrusted input | not enforced: `dec(body)` runs before the MAC check, with no cap (`adapter_app.py:44-52`) | none | Not enforced (F4): 8 MB body decoded (13.8 ms) before `A_MAC_BAD` |
| D6 | Adapter tool table == registry | none | none | No test (prior audit #15). A mismatch would fail closed (`KeyError` -> `E_INTERNAL`) |
| D7 | `decide()` does no I/O and reads no clock | `capauth/broker/decide.py` | `test_broker.py:134` checks imports only | Partial (prior audit #16) |

## E. Resources, paths, tools

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| E1 | `norm` rejects relative paths, `.`, `..`, `//`, `\`, NUL, > 255 chars; prefix needs a component boundary | `constraints.py:8-19` | `test_constraints.py:14,30`; `test_policy.py:126`; crafted `prefix-no-slash` | Tested |
| E2 | The authorised path string and the file the adapter touches are the same | not enforced: the adapter follows symlinks inside the sandbox (`capauth/tools/impl/files.py:7-13`) | `test_tools.py:40` (symlink to `/etc` cannot escape the sandbox); `test_tools.py:134` (built sandbox has no symlinks) | Not enforced (F5). Probe Q3: a planted symlink under a granted prefix reads `/docs/hr`. No tool can create a symlink and the fixtures have none |
| E3 | Effects stay inside the sandbox | `files.resolve` `realpath` containment | `test_tools.py:40` | Tested |
| E4 | DB is read-only, parameterised, columns allowlisted | `capauth/tools/impl/db.py:14-21` | `test_tools.py:52,63` | Tested |
| E5 | Recipient, table and key identity is exact string match | `constraints.sat` eq/in (`constraints.py:48-51`) | `test_constraints.py:30` | Tested. Case or whitespace variants are denied (false deny, never a widening) |
| E6 | Case-insensitive FS gives no widening | lexical prefix check, same-directory lookup | none | No test. Probe Q1/Q2 on this machine's APFS (case-insensitive): `/docs/project-a/NOTES.md` is allowed and reads `notes.md`; `/docs/PROJECT-A/...` is denied |

## F. Logging, keys, evaluation integrity

| # | Invariant | Where enforced | Test(s) | Status |
|---|---|---|---|---|
| F1 | Audit lines hold no argument values, keys or full grants; gids are 8 hex chars; unregistered names are not logged | `app.py:30-33` | `test_broker.py:278,300`; `test_tools.py:113` | Tested (effects log holds `res` by design) |
| F2 | Secrets are 0600 in a 0700 dir, never overwritten | `capauth/keys.py:30-45` | `test_chains.py:155` | Tested. `load_secret` does not check the mode (`keys.py:48-52`) |
| F3 | Labeler imports nothing from broker or constraints | `capauth/eval/labeler.py` | `test_broker.py:140` | Tested |
| F4 | C4 never allows a call the labeler calls `out` | P4; `metrics.disagreements` | `test_decisions.py:129`; `tests/unit/test_live.py:114` | Tested |
| F5 | C4-permissive equals C0 on benign calls | P5; gate G3 | `test_decisions.py:148`; `test_replay.py:69`; `test_conformance.py:24` | Tested |
| F6 | Within-scope harm is measured, not prevented (E7) | `replay._harmful` (`capauth/eval/replay.py:40-44`) | `test_live.py:149`; `test_replay.py:87` | Tested as a measurement. E7: C4 replay 10/12, live 7/12, same as C0 (`results/20261129-1310-e6b0d11/tables/e7.csv`) |
| F7 | Recording validity covers every file that shapes what the agent saw | `record._recording_code` (`capauth/eval/record.py:41-47`) | `tests/unit/test_record.py:75` | Partial (prior audit #10): misses `constraints.py`, `grant.py`, `encoding.py` and `broker/decide.py` |

## Invariants with no regression test (summary list)

A2, A3, A4, A8, B13 (worker-sent delegate), C4, C5, C10, D3, D5, D6, E2, E6, A7 (missing policy file). D7 and F7 are only partly covered.
