# PROPOSAL P1: optional step-up approval for selected calls

**Status: PROPOSAL, not applied.** `docs/SPEC.md` is unchanged. This text describes the code on branch `phase2-integration` (from `phase2-final-extensions`, commit `0a7e649`) so that the team can adopt, amend or reject it. Local `main` was moved to the integration commit `b6a3dac` on 9 Dec (not pushed; `origin/main` is `d70c65d`); that commit predates the 9 Dec audit fixes described below. Code: `capauth/stepup.py`, `capauth/broker/app.py` (`Gateway`, `create_app`). Tests: `tests/unit/test_stepup.py`, `tests/unit/test_gateway_stepup.py`. User-facing notes: `docs/stepup-authorization.md`.

Implemented by Het Patel (4 Dec). Proposal text written 9 Dec in the integration session.

## Why

Eq. 3′ decides whether a call is inside a grant. It cannot tell whether the principal wants this particular in-scope call now. E7 measures that gap: harmful actions already inside scope are allowed (replay 10/12, live 7/12). Step-up adds a second, independent signature over the exact call for a configured set of `(tool, op)` pairs. It does not change Eq. 3′, `decide()` or any D-check.

## Proposed SPEC changes

### §4.5, reason-code table: add one row

| ReasonCode | Raised at step |
|---|---|
| `E_STEPUP` | S1 (gateway, after D11; only when step-up is enabled) |

### §6.1, domain tags: add

- `capauth/stepup/approval/v1` followed by one NUL byte (`0x00`): Ed25519 signature over an approval payload.
- `capauth/stepup/call/v1` followed by one NUL byte: hash of the approved call.

The NUL terminator differs from the existing §6.1 tags, which have none. The code uses the NUL form. Either keep it and say so here, or change the code before adopting the proposal; the two must not differ.

### §6.6, keys and secrets: add

- **Step-up approver key:** an Ed25519 key pair held by a trusted approval service or a human-controlled interface. The private key is never available to the LLM, the agent runtime, the broker or the tool adapter. The broker holds only the 32-byte public key, from trusted operator configuration.

### New §7.1 "Step-up approval (optional)"

Step-up is off by default. When it is off, the broker behaves exactly as §7 says.

**Configuration** (trusted operator configuration; a request can never set it):

```yaml
stepup:
  enabled: true
  required_calls: [{tool: outbox, op: send}]   # non-empty; every pair must be in the §8 registry
  approver_public_key_hex: "<64 hex chars>"
  max_ttl_ms: 30000          # integer, 0 < max_ttl_ms <= 30000; default 30000
  nonce_window_ms: 30000     # integer, >= max_ttl_ms; default max_ttl_ms
  nonce_db_path: null        # optional; SQLite file for restart-safe nonces (PROPOSAL P2)
```

An unknown key, an `enabled` that is not a boolean, an empty or malformed `required_calls`, a pair outside the registry, a public key that is not 64 hex characters or fails the D9 point check (small-order or the identity), or an out-of-range lifetime or window refuses the configuration (the broker does not start). Step-up is off only for an empty block or `enabled: false`. A non-empty block without `enabled` also refuses the configuration (9 Dec audit fix; before it, such a block turned step-up off silently).

**Approval** (built by the approver, carried by the runtime):

```
Approval = { payload: bstr (<= 4096 B), signature: bstr(64) }
payload  = enc({ v: 1, gid: bstr(16), sub: tstr, call_sha256: bstr(32), iat: uint, exp: uint, nonce: bstr(16) })
call_sha256 = SHA-256( "capauth/stepup/call/v1\0" ‖ enc(call) )
signature   = Ed25519.Sign( sk_approver, "capauth/stepup/approval/v1\0" ‖ payload )
```

- `gid` and `sub` are those of the leaf grant `g_n` of the request's chain.
- `call` is the normalised call of §4.2, including `res` and `args`. Any change to the tool, operation, resource or any argument changes `call_sha256`.
- `nonce` is 16 bytes from `secrets`. `exp − iat ≤ max_ttl_ms`.

**Transport.** HTTP header `X-CapAuth-StepUp: b64(enc(Approval))`, standard base64 alphabet, strict decoding, at most 8192 characters. The request body of §4.4 is unchanged. A header that is too long, is not valid base64, or is not deterministic CBOR (D1 decoder) is treated as absent. The broker reads the header only when step-up is enabled.

**Check S1.** S1 runs in the broker's app layer (`Gateway.handle`), after the condition's `check` has returned `allow` (for C4, after D11 has inserted `rid`) and before the call is forwarded to the adapter. It runs only when `(call.tool, call.op)` is in `required_calls`. Every other call is forwarded unchanged. S1 denies with `E_STEPUP` unless all of the following hold, in this order:

1. The approval is a map with exactly the keys `payload` and `signature`; `payload` is bytes of at most 4096 B; `signature` is 64 bytes. The request's chain is non-empty.
2. The call passes `check_call`.
3. The signature verifies under the configured approver key (library `verify`).
4. `payload` decodes (D1 decoder) to a map with exactly the seven keys above and the stated types; `v = 1`.
5. `payload.gid = gid(g_n)`, `payload.sub = sub(g_n)`, and `payload.call_sha256` equals the hash of the call (`hmac.compare_digest`).
6. `0 ≤ iat ≤ t < exp` and `exp − iat ≤ max_ttl_ms`, where `t` is the broker's injected clock.
7. Atomic check-and-insert of `nonce` into the step-up nonce store (namespace `stepup`, window `nonce_window_ms`) succeeds. A second use is denied.

Consequences that the SPEC should state:

- `decide()` is unchanged and stays pure; S1 is not a D-step.
- A request denied at S1 has already consumed its `rid` at D11, so a retry needs a fresh request and a fresh approval.
- The nonce is consumed only when checks 1–6 pass, so a malformed or mismatched approval does not use up a valid one.
- Under C0–C3 the chain is empty, so every protected call is denied with `E_STEPUP`. Step-up is meant for C4.
- The audit line (§7) records `reason = E_STEPUP` and `effect = none`. The approval and its payload are never logged.
- A malformed or unverifiable approval is a deny with `E_STEPUP`. A failing nonce store (step 7) is a deny with `E_INTERNAL`, as §17 requires, so the audit can tell a store outage from a rejected approval.

### §15, configuration

Add the `stepup:` block above to the `config.yaml` defaults with `enabled: false`. Today the code exposes step-up only as a library option (`runtime_from_config(mapping)` and `Gateway(..., stepup=...)`). No CLI command, `config.yaml` key or harness path turns it on, and no E1–E7 run used it.

### §16, tests that must exist

| Test | Exists on this branch |
|---|---|
| Valid approval allows the protected call once; the same approval a second time is `E_STEPUP` | yes, `test_valid_stepup_approval_is_accepted_once` |
| Two concurrent consumers of one approval: exactly one succeeds | yes, `test_stepup_approval_cannot_be_consumed_concurrently_twice` |
| Missing approval, bad signature, expired, wrong `gid`, wrong `sub`, wrong call each give `E_STEPUP` | yes, `test_stepup_rejects_missing_bad_signature_expiry_and_wrong_bindings` |
| Approver refuses to sign, and verifier refuses, a lifetime over `max_ttl_ms` or a nonce window shorter than it | yes, `test_stepup_issue_and_verification_reject_invalid_lifetime_and_request` |
| Over HTTP: protected call without header is denied and has no effect; with a valid header it is allowed | yes, `test_required_call_fails_closed_without_approval_and_accepts_valid_http_approval` |
| Changing `res` or one argument after approval gives `E_STEPUP` | yes, `test_approval_is_bound_to_exact_resource_and_arguments` |
| Step-up disabled: decisions equal the current broker | yes, `test_disabled_stepup_preserves_existing_behavior` |
| SQLite nonce file created only when `nonce_db_path` is set | yes, `test_sqlite_replay_state_is_created_only_when_configured` |
| A failing nonce store denies with `E_INTERNAL` and the adapter is not called | yes, `test_a_failing_replay_store_denies_with_e_internal_and_calls_no_tool`, `test_a_failing_replay_store_raises_instead_of_looking_like_a_bad_approval` |
| Unprotected calls under enabled step-up are forwarded without a header | yes, `test_an_unprotected_call_needs_no_approval_under_enabled_stepup` |
| Each invalid configuration field refuses the configuration | partly: `enabled` typos (`test_a_mistyped_enabled_field_refuses_the_configuration`, `test_only_an_empty_or_explicitly_disabled_config_turns_stepup_off`), a non-empty block without `enabled` (`test_a_non_empty_block_without_enabled_refuses_the_configuration`, 9 Dec audit fix), lifetime (`test_stepup_issue_and_verification_reject_invalid_lifetime_and_request`); one case per remaining field must be added |
| The approver public key passes the same point check as D9 (DECISIONS item 5: not small-order, not the identity) | yes, `test_identity_and_small_order_approver_keys_are_refused` |

### What this does not establish

No approval UI, no human-approval or usability study, no key rotation, and no shared state across several brokers unless they share one durable nonce store (PROPOSAL P2). It does not stop prompt injection. It only blocks the configured effects unless the exact call has a valid approval.
