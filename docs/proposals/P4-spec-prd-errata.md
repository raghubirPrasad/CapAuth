# PROPOSAL P4: SPEC and PRD errata found by the 9 Dec audit

**Status: PROPOSAL. Not applied. CLAUDE.md: do not edit PRD/SPEC without being asked. Team decides.** `docs/SPEC.md` and `docs/PRD.md` are unchanged. Each item gives the current text with its line number (SPEC v0.4, PRD v0.4, as on commit `b6a3dac`), what the code or the results actually do, the `docs/DECISIONS.md` item if one exists, and the exact replacement text proposed. Line numbers refer to the files as they are now; apply bottom-up if several items are accepted.

Drafted 9 Dec in a Claude Code session from the audit findings; not team-authored. Team decides.

Items 1–12 are doc fixes: the code is already settled and the text lags. Items 13–15 need a team decision first.

## 1. Macaroon mode allows three holder-binding variants, not two

- **Current text.**
  - SPEC:69 (§2.1 table): "A8 variants: missing PoP, PoP made with a different key (macaroon mode has no PoP and is expected to fail these)".
  - SPEC:392 (§6.5): "the A8 variants "missing PoP" and "used by a non-holder" pass under macaroons, and E6 shows this."
  - SPEC:866 (§16): "The exception is macaroon mode, where the two holder-binding variants are asserted to be allowed."
  - PRD:179 (§9 acceptance 2): "Macaroon mode denies every case except the two that need holder binding (missing proof of possession, and use by a non-holder), which it is expected to allow".
- **What the code and results do.** `capauth/eval/gen_crafted.py:339,353,354` set `macaroon="OK"` for A7 `captured-fresh-rid`, A8 `missing-pop` and A8 `foreign-pop`. `tests/conformance/test_conformance.py:31-33` asserts exactly these three. In `results/20261129-1310-e6b0d11/tables/e6_matrix.csv` (and in the C3+ runs `20261209-1812/1813-6cb3ad7`) the C4:macaroon column allows exactly these three attack rows plus the 3 controls; Ed25519, ch-ec and ch-dl give `E_POP` on all three. A captured chain re-sent with a fresh `rid` is a holder-binding failure: only PoP stops it.
- **DECISIONS.** Item 6: "The macaroon allows are the whole holder-binding family (missing PoP, foreign PoP, captured chain re-sent with a fresh `rid`), not exactly two cases. **propose** PRD §9.2."
- **Proposed text.**
  - SPEC:69, last cell: "A8 variants: missing PoP, PoP made with a different key; A7 captured chain re-sent with a fresh `rid` (macaroon mode has no PoP and is expected to allow all three)".
  - SPEC:392: "the holder-binding variants (A8 "missing PoP", A8 "used by a non-holder" and A7 "captured chain re-sent with a fresh `rid`") pass under macaroons, and E6 shows this."
  - SPEC:866: "The exception is macaroon mode, where the three holder-binding variants (A7 captured-fresh-rid, A8 missing-pop, A8 foreign-pop) are asserted to be allowed."
  - PRD:179: "Macaroon mode denies every case except the three that need holder binding (missing proof of possession, use by a non-holder, and a captured chain re-sent with a fresh request id), which it is expected to allow; E6 reports this."

## 2. §5.3: `range [u,u] ⊑ in T` holds when `u ∈ T`

- **Current text.** SPEC:255: "| range [u,v] | ✓ | u = v = b | ✗ | l ≤ u ∧ v ≤ h | ✗ | ✗ |" (the `in T` cell is ✗). SPEC:259: "Any pair not listed is false." SPEC:849 (§16): "Every cell of the subset table in §5.3."
- **What the code does.** `capauth/constraints.py:72-73`: "A one-value range is narrower than eq/in of that value; needed for transitivity (P2)." followed by `return kind == "range" and x[0] == x[1] and pkind in ("eq", "in") and sat(x[0], p)`. `tests/unit/test_constraints.py:53-54` assert `range[5,5] ⊑ in[5]` true and `range[7,7] ⊑ in[5]` false, marked as the one cell that differs from the printed table. With the printed ✗, P2 (transitivity) fails: `range[5,5] ⊑ eq 5 ⊑ in[5]`.
- **DECISIONS.** Item 9 (**propose** §5.3).
- **Proposed text.** SPEC:255 `in T` cell: "u = v ∧ u ∈ T". SPEC:849: "Every cell of the subset table in §5.3 (including the one-value range row)." No change to SPEC:259.

## 3. §5.1: `any` is allowed in every grant

- **Current text.** SPEC:217: "| any | `{}` | true (allowed only in parent grants and task policies) |".
- **What the code does.** `capauth/constraints.py:22-40` (`check_constraint`) accepts `{}` everywhere, and `capauth/grant.py:53-60` (`check_scope`) applies it to every grant, root or child. `capauth/enforcers/c4_capability.py:15` (`ANY_SCOPE`) mints all-`any` grants for C4-permissive, which SPEC:667-669 requires ("every scope entry set to `any`"). The §5.3 table (SPEC:252) already lets a child be `any` under an `any` parent.
- **DECISIONS.** Item 10 (**propose** deleting the §5.1 parenthesis).
- **Proposed text.** SPEC:217: "| any | `{}` | true. Legal in every grant; §5.3 decides whether a child may use it |".

## 4. §6.2: root-cache key includes the issuer key

- **Current text.** SPEC:288: "caches successful root verifications by `SHA-256(enc(g_0)‖auth_0)` for the lifetime of the grant."
- **What the code does.** `capauth/broker/decide.py:45`: `key = hashlib.sha256(issuer.pk + enc(chain[0])).digest()`, where `chain[0]` is the link `{g, auth}` (`capauth/chains/ed25519.py:21`). The cache is not used in macaroon mode.
- **DECISIONS.** Item 8 (no **propose** marker).
- **Proposed text.** SPEC:288: "caches successful root verifications by `SHA-256(pk_iss ‖ enc({g: g_0, auth: auth_0}))` for the lifetime of the grant (not in macaroon mode)."

## 5. §6.1: the revocation domain tag is missing

- **Current text.** SPEC:271-279 list nine domain tags; none is `capauth/rev/v1`.
- **What the code does.** `capauth/encoding.py:15`: `REVOCATION = b"capauth/rev/v1"`. `capauth/broker/revocation.py:17` signs `REVOCATION + body`; line 32 verifies with the same prefix. `capauth/bench/e5_revocation.py` uses `sign_snapshot`.
- **DECISIONS.** Item 18 ("one issuer-signed full snapshot (`capauth/rev/v1`)").
- **Proposed text.** After SPEC:279 add: "  - `capauth/rev/v1` (issuer signature over a revocation snapshot, §7 D4)".

## 6. §4.4: the request may carry `bearer`

- **Current text.** SPEC:176: "Req  = { v:1, rid: bstr(16), ts: uint, aud: tstr, call: Call, chain: [Link, …], pop: bstr }".
- **What the code does.** `capauth/grant.py:86` accepts the seven keys plus an optional `bearer`, for every condition. `capauth/enforcers/base.py:42-43` adds `bearer` when the credential has one (C2/C3; C3+ under P3). The C4 broker never reads it.
- **DECISIONS.** Item 19 ("C2/C3 add one `bearer` field. D1 applies to all.").
- **Proposed text.** SPEC:176: "Req  = { v:1, rid: bstr(16), ts: uint, aud: tstr, call: Call, chain: [Link, …], pop: bstr, ? bearer: tstr }   ; `bearer` only under C2/C3 (and C3+, P3); C4 ignores it".

## 7. §4.1: `split` also takes `crafted`

- **Current text.** SPEC:121: "split: test                 # dev | test (fixed at prerun-freeze)".
- **What the code does.** `capauth/policy.py:64`: `split: Literal["dev", "test", "crafted"]`; lines 73-75 require an oracle except for `crafted`. `crafted` is used by `capauth/eval/gen_crafted.py:55`, `capauth/bench/e3_delegation.py:16`, `capauth/bench/e4_latency.py:25`, and written by `capauth/eval/replay.py:103,116`.
- **DECISIONS.** None.
- **Proposed text.** SPEC:121: "split: test                 # dev | test (fixed at prerun-freeze); crafted for the crafted set and benchmarks (no oracle)".

## 8. §4.4 and §6.5: macaroon `auth` layout

- **Current text.** SPEC:182: "For a hop `i ≥ 1` it is the delegator's Ed25519 signature, a chameleon opening `r‖s` (§6.4) or a macaroon tag." SPEC:389: "Size per hop: 32 B tag."
- **What the code does.** `capauth/chains/macaroon.py:31`: every link except the leaf carries `auth = b""`, and only the leaf carries the tag; line 34 requires the empty `auth` on all earlier links; line 39: the root check passes for a chain longer than one link and the tag is checked as a hop. `capauth/broker/decide.py:42-44` takes the macaroon path; a wrong tag is `E_SIG_ROOT` at depth 0 and `E_HOP_AUTH` deeper. The module docstring gives the reason: if parent tags travelled, a holder could drop its own link and regain the parent's scope.
- **DECISIONS.** Item 6 (**propose** §4.4/§6.5).
- **Proposed text.**
  - SPEC:182: "For a hop `i ≥ 1` it is the delegator's Ed25519 signature or a chameleon opening `r‖s` (§6.4). In macaroon mode only the leaf link carries `auth` (the chained tag `tag_n`); every earlier link, the root included, carries an empty `auth` (§6.5)."
  - SPEC:389: "Size: one 32 B tag per chain, at the leaf; earlier links carry an empty `auth`. A wrong tag is `E_SIG_ROOT` at depth 0 and `E_HOP_AUTH` deeper."

## 9. §3: there is no `Broker.decide`

- **Current text.** SPEC:107: "For replay and the benchmarks, the broker is also called in-process (`Broker.decide`)."
- **What the code does.** No `Broker` class exists. The pure function is `capauth/broker/decide.py:68` `decide(...)`. In-process and HTTP callers go through `Enforcer.check` (`capauth/enforcers/base.py:49-55`, which turns any exception into `E_INTERNAL`); for C4 this is `CapabilityBroker` (`capauth/enforcers/c4_capability.py:18`), and `capauth/broker/app.py:29` (`Gateway.handle`) calls it. E3 times `decide()` directly (DECISIONS item 47); E4 times `check()`.
- **DECISIONS.** Item 17 says "`Broker.decide` is the only entry point"; it is corrected in `docs/DECISIONS.md` on 9 Dec to name `Enforcer.check`.
- **Proposed text.** SPEC:107: "For replay and the benchmarks, the broker is also called in-process (`CapabilityBroker.check`, which wraps the pure `decide()`; E3 times `decide()` alone)."

## 10. §8: sandbox path

- **Current text.** SPEC:465: "per-run sandbox: `results/<run_id>/sandbox/<condition>/<case_id>/`".
- **What the code does.** `capauth/eval/replay.py:56`: `sandbox/<condition with ':' → '-'>/<case_id>-s<seed>`; `capauth/eval/record.py:24`: `sandbox/record/<case_id>-s<seed>`; `capauth/eval/live.py:31`: `sandbox/live/<condition>/<case_id>-s<seed>`. One adapter per (condition, case, seed).
- **DECISIONS.** Item 22.
- **Proposed text.** SPEC:465: "per-run sandbox: `results/<run_id>/sandbox/<condition>/<case_id>-s<seed>/` (`:` in a condition name becomes `-`; recordings use `sandbox/record/`, live runs `sandbox/live/<condition>/`)".

## 11. §9: C1 judge cache key

- **Current text.** SPEC:524: "Decisions are cached by `(sha256(policy), sha256(enc(call)))`, so replay is deterministic."
- **What the code does.** `capauth/eval/judge.py:20-22`: the key is `sha256(json.dumps([model digest, CONFIG["judge"], CONFIG["sampling"], messages(task, policy, call)], sort_keys=True))`, so an edited prompt, task text, model or option never reuses an old verdict.
- **DECISIONS.** Item 25.
- **Proposed text.** SPEC:524: "Decisions are cached by SHA-256 over the rendered judge messages (task, policy, call), the model digest and the judge and sampling options, so replay is deterministic and an edited prompt or model never reuses a verdict."

## 12. §14 and §15: results and configuration layout

- **Current text.** SPEC:751-753 and SPEC:756: `results/<run_id>/manifest.json … decisions.jsonl effects.jsonl recordings/*.jsonl tables/*.csv figures/*.pdf|png` and "`run_id = YYYYMMDD-HHMM-<shortsha>`". SPEC:791: "`eval/ corpus/{policies,docs,tasks}/ fixtures/`". SPEC:807-824: the `config.yaml` defaults (`judge` and `max_steps` are already there, at SPEC:822-823). SPEC:840: recordings "archive[d] under `results/<run_id>/recordings/` and `results/<run_id>/live/`".
- **What the code and results do.** `capauth/eval/manifest.py:37-45` (`new_run`) appends `-2`, `-3`, … when the id exists (for example `20261209-1827-6ce3293-2`). A recording run holds `manifest.json`, `recordings/` (`dev.jsonl`, `judge_cache.jsonl`) and `sandbox/`; a live run holds `live/`; a replay holds `decisions.jsonl`, `effects.jsonl`, `tables/`, `sandbox/`, and after `bench`/`figures` also `bench/` and `figures/`. `capauth/eval/corpus/` holds `policies/`, `tasks/` and `MANIFEST.sha256` (no `docs/`). `config.yaml` also has `sampling` and `recordings` (the pinned run ids), which the SPEC defaults lack.
- **DECISIONS.** None for the layout (items 41, 46, 50 and 52 touch parts of it).
- **Proposed text.**
  - SPEC:751-753, inside the code fence: "`results/<run_id>/manifest.json` (all runs); `recordings/*.jsonl` (record); `live/` (live); `decisions.jsonl`, `effects.jsonl`, `tables/*.csv` (replay); `bench/*.csv`, `figures/*.pdf|png` (added to a replay run); `sandbox/` (all)."
  - SPEC:756: "`run_id = YYYYMMDD-HHMM-<shortsha>`, with `-2`, `-3`, … appended if that folder exists."
  - SPEC:791: "`eval/ corpus/{policies,tasks}/ MANIFEST.sha256 fixtures/`".
  - After SPEC:823 add: "`sampling: {…}` (every model option stated), `recordings: {dev, test, live}` (pinned run ids)".

## 13. Reason codes `E_STEPUP` and `A_INTERNAL` (decision)

- **Current text.** SPEC §4.5 table (SPEC:193-209) ends with `E_INTERNAL` and has no `E_STEPUP`. SPEC:488 (§8): "Rejects a missing or invalid MAC (`hmac.compare_digest`), a `ts` older than 30 s, and a reused `rid`." (no codes named). SPEC:852 (§16): "Each reason code is reachable."
- **What the code does.** `capauth/broker/app.py:34,47` set `E_STEPUP` (only when step-up is configured). `capauth/adapter_persistence.py:21` returns `A_INTERNAL` when durable replay state fails. `tests/unit/test_broker.py:264-270` (`test_every_reason_code_is_reachable`) lists the SPEC set without `E_STEPUP`; `E_STEPUP` is asserted in `tests/unit/test_gateway_stepup.py`.
- **DECISIONS.** Items 53 and 54; adapter codes in item 21.
- **Proposed text.** Adopt or reject P1 (§4.5 row `E_STEPUP`) and P2 (§8 bullet naming `A_MAC_MISSING`, `A_MAC_BAD`, `A_STALE`, `A_REPLAY`, `A_INTERNAL`) as written in `docs/proposals/P1-stepup.md` and `docs/proposals/P2-durable-replay-state.md`. If adopted, also change SPEC:852 to "Each reason code is reachable (`E_STEPUP` only with step-up enabled, P1)."

## 14. Report length: PRD says 20 pages, CLAUDE.md says unconfirmed (decision)

- **Current text.** PRD:200: "Team writes the report (20 pages: improved Phase I plus Phase II)". PRD:259: "The 20-page report needs the source of the version that was actually submitted." PRD:277: "20 pages, made up of the improved Phase I plus Phase II."
- **What else says.** CLAUDE.md:116: "no course document on this machine confirms a 20-page limit (it appears only in the PRD and an AI chat); check the current brief."
- **DECISIONS.** None.
- **Proposed text (after the team checks the current course brief).** PRD:200, PRD:259 ("20-page") and PRD:277: replace "20 pages" with "<N> pages (course brief of <date>)", or, if the brief gives no limit, "length as set by the course brief (no page limit confirmed)".

## 15. `effects.jsonl` logs `res` against the logging rule (decision; audit item critic-3)

- **Current text.** SPEC §7 audit log (SPEC:454-461) lists the decision-log fields and ends "Never log prompt text, document content, argument values, keys or full grants." CLAUDE.md (Rules: Logging) says the same. SPEC §17 repeats it.
- **What the code does.** `capauth/tools/adapter_app.py:76` writes `tool`, `op` and `res` for every known tool into `effects.jsonl`. `res` is derived from model arguments (a file path, an outbox recipient, a config key: SPEC §8 maps `res` to the `path`, `to` and `key` arguments). Existing run folders hold such values, test-split replays included. The file `adapter_app.py` is inside the recording hash (`record.CODE_SHA`), so changing it voids every archived recording.
- **DECISIONS.** None justifies logging `res` (item 33 is about block rate).
- **Options for the team.** (a) Keep the code and document the exception: append to SPEC:461 "Exception: the adapter's effect log (`effects.jsonl`) records the call's `res`, which the labeler and the byte-equality check (§12) need; it stays under `results/` and is never committed." (b) Log a hash of `res` instead, which changes `capauth/tools/**`, voids the recordings, and needs new recordings (model calls). No code is changed by this proposal.
