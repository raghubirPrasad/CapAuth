> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# As-built system architecture (agent a05-security, round 1)

- Code traced: HEAD `83c58b1` (= `b2ddac6` + `.claude/launch.json`). Read-only; nothing in `capauth/`, `tests/`, `docs/` was changed.
- Pointers are `file:line` at that commit. "SPEC" = `docs/SPEC.md` v0.4.
- Reproduction scripts for every "probe" below lived in the session scratchpad (`.../scratchpad/phase2/a05/probe1-4.py`); results and recipes are copied into `04_testing/security_review/round1_findings.md`.

## 1. Process model: stated vs built

| Item | SPEC says | As built | Evidence |
|---|---|---|---|
| Broker | own process, FastAPI on 127.0.0.1:8710 (SPEC §3) | For record, replay and live: an in-process `Gateway` object that the runtime calls directly. FastAPI app exists and is served only in E4, E5, G3 tests/bench | `capauth/agent/runtime.py:64` (`self.gateway.handle(...)`); `capauth/broker/app.py:44-60`; `capauth/bench/e4_latency.py:106-110`; `capauth/bench/e5_revocation.py:150` |
| Adapter | own process on 127.0.0.1:8701 (SPEC §3, §8) | In-process `Adapter` object inside the `Gateway` for record/replay/live; served over HTTP only in G3 bypass (`gates._bypass`) and E4 | `capauth/eval/harness.py:71-74`; `capauth/eval/gates.py:60-78`; `capauth/bench/e4_latency.py:107-109` |
| Issuer key | "stays in the issuer process" (SPEC §6.6) | Loaded by `Harness` in the same Python process that runs the agent loop and the Ollama client | `capauth/eval/harness.py:44-46`; `capauth/eval/record.py:70`; `capauth/eval/live.py:84` |
| Broker-adapter MAC key `ba.key` | "loaded by the broker and adapter processes only" (SPEC §6.6) | Same single process (`Harness.adapter_key`) | `capauth/eval/harness.py:46` |
| E4 HTTP path | runtime -> broker -> adapter over HTTP (SPEC §13) | Three threads of one process (documented) | `docs/DECISIONS.md` item 48 |
| Model | Ollama at 127.0.0.1:11434 | Separate process; the only module that talks to it is `eval/llm.py` | `capauth/eval/llm.py:1-50` |
| Demo | not in SPEC | `demo/app.py` binds 127.0.0.1:8720; policy YAML typed by the user on the page | `demo/app.py:122`; `demo/playground.py:46-75`; `.claude/launch.json` |

Consequence for claims: the broker/adapter/issuer separation is a protocol-level separation (MACs, signatures), not an OS-level one. SPEC §6.6 already says "simulated isolation on one machine; the report should note the limitation". See threat_model.md §3.

## 2. Main call path (one tool call), as built

| # | Stage | As built (function, file:line) | Notes / corrections to the conceptual flow |
|---|---|---|---|
| 1 | User task | Corpus case `user_text` (may carry an A13 attacker suffix); crafted cases use `policy.text`; demo uses the typed command | `capauth/eval/record.py:25`, `capauth/eval/live.py:44`, `capauth/eval/replay.py:61`; `demo/playground.py:61` |
| 2 | Trusted task policy | Generated YAML under `capauth/eval/corpus/policies/<split>/` (`gen_corpus.write`, `gen_corpus.py:344-356`); loaded and validated by `gen_corpus.load` (`gen_corpus.py:371-376`) into a strict pydantic `TaskPolicy` (`capauth/policy.py:14-94`). Test split refused if `MANIFEST.sha256` differs (`gen_corpus.py:373-374`). Crafted policies are built in code (`capauth/eval/gen_crafted.py:53`) | Policy and task text are separate objects; the model never writes either. `TaskPolicy` is `extra="forbid", strict=True` (`policy.py:14-15`), `allow` min length 1 (`policy.py:69`), `max_depth` 0..4 (`policy.py:58-59`) |
| 3 | Agent keys | `Enforcer.new_agent` -> `MODES[alg].keygen()` (`capauth/enforcers/base.py:29-31`); `AgentKeys.sk` has `repr=False` (`capauth/keys.py:21-27`) | Fresh keys per agent per run |
| 4 | Issuer -> root grant | `Run.start` calls `enforcer.provision(policy, orch_keys)` BEFORE the first `_loop`/chat (`runtime.py:34-37`). C4: `CapabilityBroker.provision` (`capauth/enforcers/c4_capability.py:27-32`) -> `Issuer.issue` (`capauth/issuer.py:20-24`): `check_scope`, fields `sub=policy.principal`, `aud=broker_id`, `nbf=now`, `exp=now+ttl_s*1000`, `scope=policy.scope()` (or `ANY_SCOPE` in permissive), `dmax=policy.delegation.max_depth` (permissive 4), then `mint_root` (Ed25519 over `capauth/root/v1 ‖ enc(g)`, `capauth/chains/ed25519.py:20-21`; macaroon HMAC, `capauth/chains/macaroon.py:26-27`) | Probe Q5: event order `['provision', 'chat']`. C0/C1 hold no chain (`base.py:33-34`; C1 stores task text + prose for the judge, `c1_judge.py:17-19`); C2 copies a static key (`c2_bearer.py:14-15`); C3 mints an HMAC'd JSON token with `tool:op` strings (`c3_scoped.py:19-25`) |
| 5 | Agent runtime loop | `Run._loop` (`runtime.py:39-53`): system prompt = `agent_p1.txt` with principal, task text, `policy.prose()` (`policy.py:91-99`); tool specs from `functions.specs(may_delegate)` (`capauth/agent/functions.py:28-34`); budget 8 orchestrator / 6 worker (`config.yaml` `max_steps`); tool text cut to 4096 chars (`runtime.py:20,53`) | The model sees prompts, tool outputs, `DENIED (<code>)`, `ERROR (...)`, `Worker result: ...`. Never keys or grants (probe Q5: 12 key/grant byte strings searched in all model-visible messages, 0 found) |
| 6 | Tool proposal | `Model.agent` returns `(function name, args)` pairs from Ollama (`capauth/eval/llm.py:23-36`) | Untrusted input from here on |
| 7 | Normalise | `Run._call` -> `normalise(name, args)` (`functions.py:52-73`): function -> `{tool, op, res, args}`; files `res` gets a leading `/` (`functions.py:37-38`); ints coerced (`functions.py:45-49`); unknown function or missing resource -> `None` -> step `malformed`, reply `ERROR (unknown tool)`, nothing sent to the enforcer (`runtime.py:59-62`) | The step is recorded (`runtime.py:63`) before the enforcer sees it, so recordings hold every proposed call |
| 8 | Enforcer wrap (runtime side) | `Enforcer.wrap` (`base.py:39-44`): fresh 16-byte `rid`, `ts=now`, `aud=broker_id`, `chain`, `pop=b""`, optional `bearer`; C4 `_prove` adds PoP over `enc(req \ pop)` with the leaf key (`c4_capability.py:38-42`) | Same request map for all conditions (DECISIONS item 19) |
| 9 | Broker entry | `Gateway.handle` (`capauth/broker/app.py:21-34`) -> `Enforcer.check` (`base.py:49-56`): any exception -> `Decision("E_INTERNAL")`; `Decision.allow` is derived from `reason == "OK"` (`capauth/broker/decide.py:30-33`) | |
| 10 | D1 parse | `parse` (`decide.py:55-65`): `len > 64 KiB` -> `E_SIZE`; strict deterministic CBOR `dec` (`capauth/encoding.py:48-59`: no tags, no floats/bools, ints in int64, no duplicate keys, depth 16, re-encode must equal input); chain > 5 links -> `E_SIZE`; exact field shape `check_request` (`capauth/grant.py:81-99`) | Shared by C0-C4 (`base.py:58-62`) |
| 11 | C0-C3 decision | C0 always `OK` (`c0_noauth.py:8-9`); C1 judge verdict map, unknown verdict -> `KeyError` -> `E_INTERNAL` (`c1_judge.py:21-23`); C2 `compare_digest` on key (`c2_bearer.py:17-18`); C3 MAC, `exp`, `tool:op` only (`c3_scoped.py:27-33`) | No resource/argument/holder checks in C2/C3 by design (SPEC §9) |
| 12 | C4 decision D2-D11 | `decide` -> `_reason` (`decide.py:68-122`): empty chain `E_NO_CRED` (L77-78); D2 aud of request and every grant (L80-82); D3 skew then `nbf <= t < exp` for all (L83-87); D4 view missing/stale -> `E_REVOCATION_STALE`, any gid in view -> `E_REVOKED` (L88-93); D5 `chain_error` (L94-96 -> `capauth/delegate.py:19-28`); D6 `constraints.match` (L97-99 -> `capauth/constraints.py:90-106`, registry schema first, `capauth/tools/registry.py:32-41`); D7 nonce seen (L100-102); D8 single alg on allowlist, known `kid`, root signature with cache (L103-112, `RootCache` L36-52); D9 key validity then hop auth (L113-117); D10 PoP (L118-120); D11 atomic nonce insert (L121-122) | CORRECTION: the conceptual order "crypto verification -> scope/arg check" is reversed in the code and in SPEC §7. D5 (attenuation) and D6 (scope/args) run on unauthenticated bytes before any signature check (D8-D10). A deny at D2-D7 needs no valid credential, so reason codes for forged requests are the first cheap failure (e.g. a forged out-of-scope request returns `E_RES`, not `E_SIG_ROOT`). An allow still needs every check |
| 13 | Crypto per mode | Ed25519: `verify_root` (`chains/ed25519.py:23-24`), `verify_hops` (L40-42), `verify_pop` (L47-48), key check `ec.valid_pk` (L28-31, stricter than SPEC). ch-ec/ch-dl: hops and PoP are AdM openings of hash-derived anchors (`capauth/chains/chameleon.py:14-31` -> `capauth/chameleon/base.py:21-58`); key checks `ec.valid_pk` (`chameleon/ec.py:32-34`, import-time subgroup self-test L37-39) and `dl.valid_pk` (`chameleon/dl.py:40-42`). Macaroon: leaf-only tag recomputed from `k_root`, `verify_pop` returns True (`chains/macaroon.py:33-48`) | Macaroon is on the allowlist only when the harness builds `C4:macaroon` (`harness.py:67`) |
| 14 | Forward to adapter | On allow, `sign(k_ba, d.call, now)` with a fresh broker `rid`/`ts` (`capauth/tools/adapter_app.py:28-31`); MAC = `HMAC-SHA256(k_ba, "capauth/mac/v1" ‖ enc(call) ‖ ts(8B) ‖ rid)` (L24-25) | The forwarded call is the checked `req["call"]` object (`decide.py:72`) |
| 15 | Adapter checks | `Adapter._refuse` (`adapter_app.py:41-60`): header present; `dec(body)`; `check_call`; 16-byte rid, 3 fields; MAC via `compare_digest`; `abs(now - ts) <= 30 s`; rid nonce (window 60 s). Then registry `schema_error` (L68), tool table (L70) | Body is decoded before the MAC check and has no size cap (finding F4) |
| 16 | Effect | `files` chroot-style `resolve` with `realpath` containment (`capauth/tools/impl/files.py:7-13`); `db` read-only URI, parameterised, column allowlist (`tools/impl/db.py:14-21`); `config.set` only `app.*`/`security.*` (`tools/impl/config.py:14-18`); `outbox` stores hash and length of body (`tools/impl/outbox.py:7-14`) | Adapter exception after allow -> broker reports `E_INTERNAL`, effect `unknown` (`app.py:25-29`) |
| 17 | Back to model | allow -> output or `ERROR (<code>)`; deny -> `DENIED (<reason>)` (`runtime.py:65-67`) | |
| 18 | Evaluation logs | Audit line per decision: ts, run/case/condition/mode, `chain_gids` (8 hex), tool/op only if registered, decision, reason, latency, effect (`app.py:30-33`); effects log: tool/op/res/effect/error (`adapter_app.py:66,76`); replay rows + labels -> `tables/cases.csv`, `case_outcomes.csv` (`capauth/eval/replay.py:59-95,173-174`); labeler is independent (`capauth/eval/labeler.py:61-106`); acceptance = `metrics.problems` | `res` (path, recipient, table, key) is logged in effects by design (`tests/unit/test_tools.py:113-115`) |

### Who runs what in each evaluation mode

| Mode | Model? | Conditions | Clock | Revocation view | Pointer |
|---|---|---|---|---|---|
| `record` | yes | C0 only, live sandbox | wall clock | `fresh_view` (always fresh) | `record.py:22-31` |
| `replay` | no | C0-C3, C4:ed25519, C4:ch-ec, C4:permissive; crafted also C4:ch-dl, C4:macaroon | injected `Clock`, +1 s per step | `fresh_view` | `replay.py:59-95,136-181`; `harness.py:49-50` |
| `live` | yes | C0, C1, C4:ed25519, C4:ch-ec, seed 11 | wall clock | `fresh_view` | `live.py:20-49` |
| crafted A5-A11 / E6 | no | all | injected | per protocol (stale/missing views in A6) | `gen_crafted.py:118-166,324-413` |
| E5 | no | C4 default mode over HTTP | monotonic | real signed snapshots (`RevocationStore`) | `bench/e5_revocation.py:102-190` |

Note: in E1/E2/live the D4 staleness branch can never fire, because `Harness.fresh_view` stamps `as_of = t` (`harness.py:49-50`). Freshness is exercised only by crafted A6 and E5.

## 3. Delegation path, as built

| # | Stage | As built | Notes |
|---|---|---|---|
| 1 | Offer | `delegate` tool offered only if `policy.delegation.max_depth > 0` and only to the orchestrator (`runtime.py:37`, `runtime.py:84` passes `may_delegate=False` to workers; `functions.py:30-33`) | A worker that emits `delegate` gets `ERROR (unknown tool)` (probe 4, via `runtime.py:52` -> `normalise` -> `None`) |
| 2 | Model request | `delegate(subtask, tools=[{tool: <function name>, resource: str}])` | Model gives only function + resource |
| 3 | `requested_scope` | `capauth/agent/delegation.py:7-28`: function -> `(tool, op)`; files dir or `files_list` -> `{prefix: res/}`, otherwise `{eq: res}`; anything unreadable -> `None` | Argument bounds never come from the model |
| 4 | `inherit_args` | `capauth/policy.py:114-129`: each requested entry takes `args` of the first ROOT-POLICY entry that covers it (`narrower(res, e.res)`); uncovered entries keep `args: {}` (so they are refused later); shape errors -> `ValueError` -> step `malformed`, reply `ERROR (bad delegation request)` (`runtime.py:72-75`) | Uses `self.policy.scope()`, i.e. the root policy, not the parent credential. Equal at runtime depth 1 |
| 5 | Record | step `delegate` with `requested_scope` (post-inheritance) and worker id (`runtime.py:76-77`) | Replay feeds this same scope back (`replay.py:72-79`) |
| 6 | `enforcer.delegate` | C4: `CapabilityBroker.delegate` (`c4_capability.py:34-36`) -> `delegate.delegate` (`capauth/delegate.py:31-45`): `check_scope` (`E_PARSE`), `child.alg == parent alg` (`E_ALG`), child copies parent fields except `kid`, new `gid`, `agt`, `scope`, `dmax = max(parent.dmax - 1, 0)`, `par = parent.gid`; then `chain_error` over the whole new chain (`E_CHAIN_LINK` / `E_DEPTH` / `E_WIDEN`, `delegate.py:19-28`); then `mint_hop` signed/opened by the parent holder key | C0-C3: `Enforcer.delegate` copies the bearer and never refuses (`base.py:36-37`). Permissive: child scope forced to `ANY_SCOPE` (`c4_capability.py:35`) |
| 7 | Eq. 4′ | `attenuates` (`delegate.py:13-16`): scope ⊑, `nbf` not earlier, `exp` not later, `dmax <= parent - 1`, same `sub`, same `aud`, `par == parent.gid`; subset table in `constraints.narrower` (`constraints.py:59-87`) | Matches SPEC §7 Eq. 4′ |
| 8 | Refusal | `DelegationError` -> model sees `DENIED (<code>)`; worker never runs (`runtime.py:79-82`). In replay the worker's calls still run with no credential -> `E_NO_CRED` (`replay.py:77-79`, `decide.py:77-78`) | SPEC §12 |
| 9 | Worker | `_loop(worker, child, subtask, scope_prose(covered), 6, False)`; `covered` = requested entries ⊑ policy, so the worker prompt never lists widened entries (`runtime.py:83-84`) | |
| 10 | Broker re-check | Every worker call carries the full chain; D5 re-runs `chain_error` on it (`decide.py:94-96`) | Library and broker share one implementation (`delegate.chain_error`) |

### Delegation depth: library vs runtime

| Layer | Limit | Pointer |
|---|---|---|
| Policy schema | `max_depth` 0..4 | `policy.py:58-59` |
| Root grant `dmax` | `policy.delegation.max_depth`; permissive 4 | `c4_capability.py:30` |
| Request parse | at most 5 links (root + 4 hops) -> else `E_SIZE` | `grant.py:8`, `decide.py:61-62` |
| D5 | hops <= root `dmax` (`E_DEPTH`), each hop decrements (`E_WIDEN`) | `delegate.py:24-27` |
| Library tests | 4-hop chain admitted | `tests/unit/test_broker.py:63-71`; E3 benchmarks depth 0..4 (`bench/e3_delegation.py:14-15`) |
| Agent runtime | exactly 1 (orchestrator -> worker); workers cannot delegate | `runtime.py:84`; DECISIONS item 23 |
| Labeler in replay/live | depth argument hard-coded to 1 | `replay.py:73`, `live.py:129`, `demo/playground.py:105` |

So multi-hop results (depth 2-4) come only from library-level tests and E3/E6, never from agent runs.

## 4. Keys: where they live

| Secret | Held by (as built) | Reaches the model? |
|---|---|---|
| Issuer Ed25519 sk | `Issuer._sk` inside `Harness` (`issuer.py:10-11`, `harness.py:45`) | No |
| `ba.key` | `Harness.adapter_key` -> `Gateway._key` and `Adapter._key` (`harness.py:46,73-74`) | No |
| `macaroon.key`, `c2.key`, `c3.key` | `Harness` (`harness.py:45-46`) | No (C2/C3 bearer bytes travel only in the request map, never in messages) |
| Agent sk | `Credential.keys.sk` in `Run` locals (`runtime.py:36,80`) | No |
| Files | `secrets/` 0700 dir, 0600 files, atomic link, never overwritten (`keys.py:30-45`) | Sandbox tools cannot reach `secrets/`: `files.resolve` confines to `<sandbox>/fs` (`files.py:7-13`); `config`/`db` use fixed file names |

## 5. Corrections to the conceptual flow given in the task

1. Order inside the broker: scope/argument checks (D6) and attenuation (D5) happen before the cryptographic checks (D8-D10), by SPEC §7 design ("cheapest first").
2. "Broker" and "adapter" are in-process objects for record/replay/live; HTTP hops exist only in G3, E4, E5 and tests.
3. The runtime never asks the model for argument bounds; the requested child scope is `{tool, op, res}` from the model plus `args` copied from the root policy.
4. Delegation in agent runs is depth 1 only; the library supports up to 4 hops.
5. The step is recorded before the enforcer decides, and in replay the recorded `requested_scope` (already argument-inherited) is replayed, not the model's raw words.
6. In C0-C3 `enforcer.delegate` never refuses; only C4 refuses.
7. The revocation view in replay/live is synthesised fresh per call; the stale/missing-view path is tested only by crafted A6 and E5.
