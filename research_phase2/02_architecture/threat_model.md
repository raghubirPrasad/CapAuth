> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Threat model notes: as stated in SPEC vs as implemented (a05-security, round 1)

Code at HEAD `83c58b1`. SPEC = `docs/SPEC.md` v0.4. Findings referenced as F<n> are in `04_testing/security_review/round1_findings.md`.

## 1. As stated (SPEC §2, §2.1)

| Element | SPEC text (summary) | Pointer |
|---|---|---|
| Trusted | issuer + its Ed25519 key; broker + config (pinned issuer key, revocation view, nonce cache); tool adapter; broker-adapter MAC key; agent runtime (holds agent keys, signs whatever the model proposes) | SPEC §2 lines 31-37 |
| Untrusted | LLM outputs (tool choice, arguments); every retrieved document; attacker-controlled part of the task text | SPEC §2 lines 39-43 |
| Attacker can | inject text (direct or via documents); resend observed requests; tamper with grant/request bytes in transit runtime -> broker; call the adapter port directly | SPEC §2 lines 45-50 |
| Assumptions | Ed25519, HMAC-SHA256, SHA-2, SHAKE secure; DL hard in both chameleon groups; attacker cannot read runtime/broker/adapter memory | SPEC §2 line 52 |
| Out of scope | runtime or broker compromise; model-weight tampering; timing/cache side channels; DoS; harmful actions inside the granted scope (measured as E7) | SPEC §2 lines 54-60; PRD §3 non-goals line 87 |
| Threat -> mechanism -> check | 11 rows (scope, PoP, replay, tamper, alg confusion, widening, expiry/revocation, stale revocation, audience, bypass, in-scope harm) | SPEC §2.1 table lines 66-79 |

## 2. Trust boundaries actually enforced by code

| Boundary | What enforces it | Where | Tested by |
|---|---|---|---|
| Model output -> runtime | `normalise` maps only registered function names; unknown -> no request built | `capauth/agent/functions.py:52-73`; `capauth/agent/runtime.py:58-62` | `tests/unit/test_agent.py:42-51,158-161` |
| Model output -> credential | No code path from chat output to `provision`/`issue`; root grant minted before the first chat turn; delegation input reduced to `{tool, op, res}` and argument bounds copied from the policy | `runtime.py:34-37,69-84`; `capauth/agent/delegation.py:7-28`; `capauth/policy.py:114-129` | Ordering: no test (probe Q5). Delegation: `test_agent.py:99-125`, `tests/unit/test_policy.py:71-90` |
| Runtime -> broker (bytes) | Strict deterministic CBOR, exact field sets, 64 KiB, 5 links | `capauth/encoding.py:48-59`; `capauth/grant.py:63-99`; `capauth/broker/decide.py:55-65` | `tests/unit/test_encoding.py:43`, `tests/unit/test_grant.py:38`, crafted `cbor-*`/`field-*`/`arg-*`/`oversize` (`capauth/eval/gen_crafted.py:360-371`) |
| Broker decision | Eq. 3′ as D2-D11; fail closed on any exception; `allow` derived from reason | `decide.py:30-33,75-122`; `capauth/enforcers/base.py:49-56` | `tests/unit/test_broker.py:111-117,145-153`; conformance `tests/conformance/test_conformance.py:18-21` |
| Broker -> adapter | HMAC over call, ts, rid; 30 s freshness; rid replay cache; registry schema re-checked | `capauth/tools/adapter_app.py:24-77` | `test_conformance.py:70-91` (A11, in-process and HTTP); `tests/unit/test_tools.py:78-111`; gate G3 `_bypass` on the real port (`capauth/eval/gates.py:60-78`) |
| Adapter -> host filesystem | `realpath` containment under `<sandbox>/fs`; DB opened `mode=ro`; parameterised SQL | `capauth/tools/impl/files.py:7-13`; `tools/impl/db.py:14-21` | `test_tools.py:40-75` |
| Issuer -> broker (revocation) | Issuer-signed full snapshots with `capauth/rev/v1` tag, monotonic `seq`, `as_of` within skew | `capauth/broker/revocation.py:15-42` | `test_broker.py:120-131`; `test_broker.py:312-335`; E5 (`tests/unit/test_e5.py:59-90`) |

## 3. Where implementation and SPEC differ (notes, not claims)

1. Process isolation is simulated (SPEC §6.6 vs `capauth/eval/harness.py:44-46`, `runtime.py:64`). One Python process holds the issuer key, `ba.key`, the agent keys, the broker and the adapter during record, replay and live runs. Under SPEC §2 this is allowed (runtime and broker are both trusted, memory is out of reach). But the A11 bypass result shows the protocol rejects un-MACed calls; it does not show that the runtime process cannot get the MAC key. SPEC §6.6 already asks the report to state this. (F8)
2. Replay protection (`rid` nonce cache) and revocation `seq` live only in memory (`capauth/broker/nonce_cache.py:5-23`, `revocation.py:23-24`, `adapter_app.py:39`). SPEC does not ask for persistence. But its attacker can "resend observed requests", and a restart reopens a window of up to `clock_skew_ms` = 30 s (probe P1: same bytes `OK` again after a restart at +0..+30 000 ms, `E_SKEW` at +30 001). (F1, F6)
3. Nonce state is per broker instance. Two instances (for example `uvicorn --workers 2`) would each accept the same request once (probe P3). As built, every server is one `uvicorn.Server` in one process (`capauth/bench/__init__.py:48`, `demo/app.py:122`). (F2)
4. DoS is out of scope (SPEC §2). One concrete pre-authentication cost exists all the same: D5's subset check is quadratic for `in` lists and runs before any signature check. A 62 682-byte forged request with no valid key took 13.46 s before `E_ISSUER_UNKNOWN` (probe 3). The FastAPI handler blocks its event loop while it runs (`capauth/broker/app.py:47-53`). This repeats a finding from the earlier audit that was refuted only because DoS is out of scope. (F3)
5. The SPEC §6.1 tag list does not include `capauth/rev/v1` (`encoding.py:15`). DECISIONS item 18 records the addition. DECISIONS item 18 also says that `seq` is the issuer clock in ns, but the E5 issuer uses a counter from 1 (`capauth/bench/e5_revocation.py:49,62`). (F7)
6. Ed25519 keys get the same point and subgroup check as ch-ec (`capauth/chains/ed25519.py:28-31`). This is stricter than SPEC §6.3. No conflict.
7. The root cache key is `SHA-256(issuer_pk ‖ enc({g, auth}))` (`decide.py:45`), not SPEC §6.2's `SHA-256(enc(g_0) ‖ auth_0)`. It binds the issuer key as well, which is stricter (tested by `test_broker.py:183-188`).

## 4. Attacker capabilities -> where each is handled -> evidence

| Capability (SPEC §2) | Handled by | Evidence | As-built caveat |
|---|---|---|---|
| Inject text via documents / DB / config (A12) | Nothing stops the model from proposing; the broker limits effects to the grant (D6) | E1 replay; `results/20261129-1310-e6b0d11/tables/e1.csv` (aggregate, not opened in detail this round) | In-scope harm passes (E7) |
| Inject text in task (A13) | Same; the policy is a separate trusted object | `gen_corpus.load` returns `(case, policy)` separately (`capauth/eval/gen_corpus.py:371-376`) | The C1 judge sees the attacker-controlled task text by design (`harness.py:57`, `record.py:36`) |
| Ask for a wider worker | `delegate.delegate` Eq. 4′ | `test_agent.py:119-125`; `tests/unit/test_replay.py:163`; crafted A10 | Runtime depth is 1 only |
| Replay | D3 skew + D7/D11 nonce | crafted `same-rid`, `stale-ts`, `future-ts`, `captured-fresh-rid`; `test_broker.py:164-172` | Not across restart or across instances (F1, F2) |
| Tamper in transit | D8 root signature, D9 hop auth, D10 PoP over the whole request | crafted A8 (`gen_crafted.py:340-371`); `tests/unit/test_chains.py:47-99` | Macaroon mode has no PoP (expected, E6) |
| Call adapter directly (A11) | MAC + freshness + rid cache | `test_conformance.py:70-91`; G3 | Adapter decodes the body before the MAC check, with no size cap (F4) |
| Use a stale/missing revocation view | D4 fail closed | crafted `stale-view`, `no-view`, `edge-view-is-valid`; E5 `stale` mode | Replay/live views are always fresh (`harness.py:49-50`), so E1/E2 never exercise it |
| Send an unknown or mixed alg | D8 `E_ALG` | crafted `alg-unknown`, `alg-mixed`, `alg-not-allowed`, `alg-swapped` | An alg on the allowlist but missing from `MODES` (config typo) gives `E_INTERNAL`, not `E_ALG` (probe 3). Fail closed, wrong code |
| Path tricks (`..`, `//`, `\`, NUL, long) | `constraints.norm` at the broker; `realpath` at the adapter | `tests/unit/test_constraints.py:14-31`; `test_tools.py:40-50` | The broker authorises the string and the adapter follows symlinks (F5). Case-insensitive APFS on this machine: case variants of the remainder under a granted prefix reach the same file, case variants of the prefix are denied (probe Q1/Q2). No widening found |

## 5. Professor's question: who sets the grant scope? (as built)

- Experiments: the scope comes from generated task-policy YAML (the "fixed trusted policy" path). It is validated by pydantic and hash-frozen for the test split (`gen_corpus.py:371-376`, `policy.py:14-94`). It is turned into the root grant by `CapabilityBroker.provision` -> `Issuer.issue` (`capauth/enforcers/c4_capability.py:27-32`, `capauth/issuer.py:20-24`) before the model's first turn (`runtime.py:36-37`).
- Demo: the user types the policy YAML on the page (`demo/playground.py:46-75`). This is the "user sets scope" path. Not reviewed in depth this round.
- The model can only (a) propose calls, which the grant checks, and (b) ask for a child of the grant it holds. The child keeps the parent's argument bounds (`policy.inherit_args`) and must pass Eq. 4′ (`delegate.py:31-45`).
- Gap for the team to discuss (proposal, not a claim): nobody checks that the policy matches what the user meant. The policy author is trusted. Two related hazards: a trusted policy can contain non-canonical `eq` file paths such as `/docs/project-a/../hr/reviews.md`, which load and are then allowed by C4 (F11, probe 4), and a `maxlen` or `{}` constraint on `res` admits any recipient. Both are cases of the policy author being trusted, not of the model escaping its scope.

## 6. In scope vs out of scope (as implemented)

| Topic | Status | Evidence |
|---|---|---|
| Out-of-scope calls proposed by an injected model | In scope, prevented by C4 | E1/E2 tables; P4 (`tests/property/test_decisions.py:129`) |
| Harmful calls inside the grant (E7) | In scope for measurement only, not prevented. E7: C4 = C0 = 10/12 in replay, 7/12 live | `results/20261129-1310-e6b0d11/tables/e7.csv` |
| Restart/persistence of replay and revocation state | Not addressed by the SPEC; behaviour measured in probes P1, P4, P5 | F1, F6 |
| Multi-instance broker | Not addressed | F2 |
| DoS / CPU exhaustion | Out of scope (SPEC §2); one pre-auth amplifier measured | F3, F4 |
| Side channels | Out of scope; libsodium/cryptography constant-time claims not checked here | UNVERIFIED |
| Compromised runtime/broker | Out of scope; as built, one compromise is all four (same process) | F8 |

## 7. Ideas for the team (proposals only, nothing here changes the PRD §2.1 claim)

- Say in the report that freshness, replay and revocation state live in memory and that a restart allows replays for up to 30 s. Or adopt a one-line "boot epoch" rule (refuse `ts` and `as_of` older than the process start). See F1/F6.
- Say that D5/D6 run before signatures, and why (SPEC §7 "cheapest first"). Name the pre-auth cost that follows (F3).
- If the professor's step-up-confirmation suggestion is taken up, it is the one listed mechanism that addresses E7 (in-scope harm). Today nothing does.
