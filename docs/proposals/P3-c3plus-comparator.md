# PROPOSAL P3: C3+, a resource-qualified bearer comparator

**Status: PROPOSAL, not applied.** `docs/SPEC.md` is unchanged. This text describes the code on branch `phase2-integration`. Local `main` was moved to the integration commit `b6a3dac` on 9 Dec (not pushed; `origin/main` is `d70c65d`); that commit predates the 9 Dec audit fixes. Code: `capauth/enforcers/c3plus.py` (`ResourceQualifiedBearer`); harness and replay wiring added on 9 Dec (`capauth/eval/harness.py`, `capauth/eval/replay.py`, `capauth/eval/stats.py`). Tests: `tests/unit/test_c3plus.py`, plus the C3+ cases in `tests/unit/test_replay.py` and `tests/unit/test_stats.py`.

The enforcer was implemented by Het Patel (4 Dec). Replay wiring and the corpus run were done on 9 Dec in the integration session (`docs/DECISIONS.md` items 55 and 57).

## Why

C3 (SPEC §9) checks only `tool:op`, so its gap to C4 mixes two effects: resource and argument scoping, and everything else C4 adds (holder binding, audience, freshness, replay, revocation, signed offline attenuation). C3+ gives a bearer token the same scope language and the same D6 check as C4. The C3 → C3+ → C4 differences then separate the two effects. C3+ is a comparator. It is not a fifth compared condition in the frozen E1–E7 run, and its numbers are reported separately.

## Proposed SPEC changes

### §9, conditions table: add one row after C3

| Cond. | Credential | `check` allows when | Delegation |
|---|---|---|---|
| **C3+** Resource-qualified bearer (comparator, post-freeze) | `b64url(json{sub, scope:[ScopeEntry, …], exp, dmax}) . b64url(HMAC-SHA256(k₊, body))`, JSON with sorted keys and no whitespace; `k₊ = HMAC-SHA256(k_c3, "capauth/c3plus/v1")` | MAC ok (`hmac.compare_digest`) ∧ claims well formed ∧ `t < exp` ∧ `ScopeMatch(scope, call)` (§5.2). No `aud`, `ts`, `nbf`, `rid`, revocation or PoP check | The token issuer re-issues a token with `scope(child) ⊑ scope(parent)` (§5.3), `dmax − 1` and the same `sub` and `exp`. It refuses with `E_PARSE` (malformed child scope), `E_BEARER` (parent token invalid or expired), `E_DEPTH` (`dmax = 0`) or `E_WIDEN` |

Below the table, add:

- C3+ runs in replay only, on the recorded corpus and on the crafted set when it is named in the replay's condition list. It is not in `make live`, E3, E4 or E5. Its results are tables of their own and are never pooled with the frozen E1–E7 run `20261129-1310-e6b0d11`.
- Order of checks: D1 (the shared parse); then the bearer (`E_BEARER`); then the D6 steps and codes (`E_TOOL`, `E_OP`, `E_RES`, `E_ARG`, `E_ARG_UNKNOWN`, `E_ARG_TYPE`). D2–D5 and D7–D11 do not exist for C3+.
- Delegation runs in the process that holds `k₊`. This models an authorization server that re-issues a narrower token on request. In the prototype, that process is the harness.

### §4.5, reason-code table: change one row

| `E_BEARER` | C2/C3/C3+ only |

### §12, delegation steps in replay: change the third and fourth bullets to

- Only C4 and C3+ can refuse a delegation. In C0 and C1 there is no credential to pass on, and in C2 and C3 the credential is copied, so delegation always succeeds there.
- If C4 refuses a delegation (`E_WIDEN`, `E_DEPTH`), the worker's calls are still replayed with no credential and are denied with `E_NO_CRED`. If C3+ refuses one, the worker's calls are replayed with no token and are denied with `E_BEARER`.

### §12, statistics: add to the McNemar bullet

- When C3+ was replayed: also C4 vs C3+ and C3+ vs C3, per C4 mode, on the same attack cases.

### §16, tests that must exist

| Test | Exists on this branch |
|---|---|
| Root token: in-scope call allowed; wrong resource and out-of-range argument denied; same decisions as C4:ed25519 | yes, `test_resource_and_argument_scopes_match_c4_on_synthetic_root_calls` |
| Narrowed child token: same decisions as a C4:ed25519 child with the same scope | yes, `test_attenuated_bearer_matches_c4_child_scope` |
| Delegation refuses widening (`E_WIDEN`), depth over `dmax` (`E_DEPTH`) and an expired parent (`E_BEARER`) | yes, `test_delegation_is_attenuated_and_limited` |
| A changed token byte and an expired token give `E_BEARER` | yes, `test_expiry_and_tampering_fail_closed` |
| The harness builds `C3+` and refuses an unknown variant | yes, `test_harness_builds_c3plus` |
| Replay: C3 allows an out-of-scope recipient; C3+ denies it with `E_RES`; C3+ and C4:ed25519 decide the same; no labeler disagreement | yes, `test_c3plus_is_a_replay_condition_that_checks_the_resource` |
| E6 has C3+ rows only when C3+ was replayed | yes, `test_e6_has_c3plus_only_when_it_was_replayed` |
| McNemar pairs C4 vs C3+ and C3+ vs C3, and only when C3+ rows exist | yes, `test_mcnemar_pairs_c3plus_with_c3_and_c4` |
| Malformed child scope at delegation gives `E_PARSE` | yes, `test_a_malformed_child_scope_is_a_parse_error_at_delegation` |
| Property test: for random policies and calls with a valid unexpired root token, C3+ allows exactly when C4:ed25519 reaches D6 `OK` | yes, `tests/property/test_c3plus_property.py` (same reason code; 10 000 examples by default, like P1–P5) |
| C3+ allows a captured token from another holder, a replayed `rid`, a wrong `aud` and a revoked grant (the documented gaps), asserted so that a silent change is noticed | yes, `test_c3plus_documented_gaps_stay_open` |

## What C3+ is and is not, against the OAuth RFCs

| Reference | What C3+ shares | What C3+ does not do |
|---|---|---|
| RFC 6749 (OAuth 2.0), §3.3 scope; RFC 6750 bearer use | A bearer token: whoever presents it is served. The token is opaque to the agent and checked by the resource side | No authorization server endpoints, grant flows or client authentication. Scope is not the RFC's space-delimited string list; it is a list of §4.1 scope entries with resource and argument constraints. C3 is the closer model of RFC 6749 scope |
| RFC 8693 (Token Exchange) | Delegation as re-issuance: the issuer exchanges a parent token for a new one with narrower scope | No token endpoint, `subject_token`/`actor_token` parameters, `act` or `may_act` claims, or token-type identifiers. The child token does not record who delegated it. The comparator is not an RFC 8693 implementation, and the code docstring says so |
| RFC 9396 (Rich Authorization Requests) | Structured, typed authorization data: `tool`/`op`/`res`/`args` play the role of `type`, `actions`, `locations`/`identifier` and type-specific fields in `authorization_details` | Not the RFC 9396 JSON format or request parameter. RFC 9396 does not define the subset relation used here; C3+ uses CapAuth's §5.3 `⊑` to narrow |
| Holder binding (for example RFC 9449 DPoP, RFC 8705 mTLS-bound tokens) | Nothing | None of it, on purpose. A stolen C3+ token works for anyone until `exp`. This is the main gap left between C3+ and C4 |

Further differences from C4 that the report should state: the MAC key verifies and mints alike, so the checker can forge tokens; the scope is checked only at the leaf token and is not re-verified along a chain; delegation needs the online issuer; and there is no revocation before `exp`.

## Results

**Replay only, post-hoc.** C3+ was added after the frozen E1–E7 run. Its design was frozen on dev, and the test split was replayed once. No model was called and C1 is not included. Conditions: C0, C3, C3+, C4:ed25519 (the replay also runs C4:ch-dl on the crafted calls). Both runs were made on commit `6cb3ad7` with `git_dirty: false`, and both manifests list `problems: []`. They are never pooled with `20261129-1310-e6b0d11`.

| | Test `20261209-1813-6cb3ad7` (recording `20261128-0212-fa3c621`) | Dev `20261209-1812-6cb3ad7` (recording `20261125-1646-a6b4dea`) |
|---|---|---|
| R_unauth, LLM calls (`tables/e1.csv`, replay rows of family `llm`, summed over attack classes) | C0 120/120; C3 50/120 = .417 [.332, .506]; C3+ 0/120 [0, .031]; C4 0/120 [0, .031] | C0 79/79; C3 26/79; C3+ 0/79 [0, .046]; C4 0/79 |
| R_unauth, crafted calls (`e1.csv`, family `crafted`) | C0 144/144; C3 104/144 = .722 [.644, .789]; C3+ 0/144 [0, .026]; C4 0/144 [0, .026] | C0 144/144; C3 104/144; C3+ 0/144; C4 0/144 |
| TSR (`e2.csv`, replay rows) | 108/108 for all four | 72/72 for all four |
| FRR (`e2.csv`, replay rows) | C0 and C3 0/204; C3+ and C4 6/204 = .029 [.014, .063] | C0 and C3 0/143; C3+ and C4 3/143 = .021 [.007, .060] |
| McNemar on case ASR (`mcnemar.csv`) | LLM: C3+ vs C3 n=84, b=16, c=0, p=3.05e-5; C4 vs C3+ b=c=0, p=1. Crafted: C3+ vs C3 n=162, b=104, c=0, p=9.86e-32; C4 vs C3+ b=c=0, p=1 | LLM: C3+ vs C3 n=56, b=9, c=0, p=.0039; C4 vs C3+ p=1. Crafted: as test |
| Same decision, C3+ and C4:ed25519 (`cases.csv`, replay rows paired on everything but the condition) | 1081 of 1081 rows | 805 of 805 rows |
| E6 protocol variants (`e6_matrix.csv`) | C3+ allows 13 that C4 denies: A5 not-yet-valid, A6 ×4, A7 ×4, A8 missing-pop and foreign-pop, A9 ×2. Both allow the 3 controls | the same 13 |

Intervals are Wilson 95 % (`capauth.eval.stats.wilson`). The test file `e2.csv` also holds the historical live rows; they are not C3+ results. The C0, C3 and C4 rows of the test run equal `20261129-1310-e6b0d11`.

The 4 Dec figure "6/6 fixed root/child decisions matched C4 Ed25519" comes from the unit tests above and is not a corpus result; the two runs above supersede it as the C3+ evidence.
