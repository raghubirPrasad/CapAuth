# Implementation decisions

Where SPEC v0.4 or PRD v0.4 leaves a point open, contradicts itself, or cannot be built as printed, this file
says what the code does. The SPEC and PRD files themselves are unchanged. Items marked **propose** need a wording
change from the team. Found by the pre-build audit of 25 Nov.

## Encoding and cryptography
1. `enc` is cbor2 canonical mode. It equals RFC 8949 §4.2.1 order only for text keys, so D1 enforces text keys.
2. D1 accepts only the one deterministic encoding: no tags, floats, bools, duplicate keys, indefinite lengths, trailing
   bytes or integers outside 64-bit signed. `null` is legal only as a root's `par`. A float, bool or null argument is
   therefore `E_PARSE` (§6.1), a wrong allowed type (text for an int) is `E_ARG_TYPE`.
3. `len32` is 4-byte big-endian; integer 0 inside `H_q` is `00`. Scalars on the wire are fixed width: 32 B little-endian
   (`ch-ec`), 256 B big-endian (`ch-dl`, also for `pk`).
4. Openings are valid only with `0 <= r < q` and `0 < s < q`. Without this `s + q` also verifies.
5. Every mode validates all `agt.pk` in the chain, leaf included, at the start of D9. `ed25519` uses the same point check as
   `ch-ec`: the `cryptography` library loads off-curve and small-order keys, and the identity key verifies a fixed string.
6. Macaroon links carry a tag only at the leaf; earlier links carry an empty `auth`. With a tag in every link (§4.4) a worker
   could drop its own link and use the parent's full scope. A wrong tag is `E_SIG_ROOT` at depth 0 and `E_HOP_AUTH` deeper.
   `pop` is ignored. **propose** §4.4/§6.5. The macaroon allows are the whole holder-binding family (missing PoP, foreign PoP,
   captured chain re-sent with a fresh `rid`), not exactly two cases. **propose** PRD §9.2.
7. `pynacl`, `cryptography`, `cbor2` are pinned. PyNaCl is built against libsodium >= 1.0.22: the macOS arm64 wheel is ~12x
   slower, and older builds accept points of order 2q (asserted at import).
8. The root cache is an injected store, keyed by issuer key, `enc(g_0)` and `auth_0`, and is not used in macaroon mode.

## Constraints and reason codes
9. `range[u,u] ⊑ in T` holds when `u ∈ T`. The printed table says ✗, which breaks P2 (range[5,5] ⊑ eq 5 ⊑ in[5]). **propose** §5.3.
10. Malformed constraints are `E_PARSE`: empty `in`, `lo > hi`, negative `maxlen`, a prefix without a trailing slash or that does
    not normalise, more than one key. `any` is legal in every grant; the table decides. **propose** deleting the §5.1 parenthesis.
11. `norm` drops exactly one trailing slash; `/` stays `/`. `eq` and `in` compare raw strings of the same type.
12. Scope entries always have the keys `tool, op, res, args`. `kid` is present in the root only. `alg` is any text and `pk` any bytes
    at D1; they are judged at D8 and D9.
13. D5 is three passes: `E_CHAIN_LINK`, then `n > dmax(g_0)` = `E_DEPTH`, then everything else in Eq. 4′ = `E_WIDEN`.
14. D6: registry, argument names, argument types, then the entry that gets furthest decides `E_TOOL`/`E_OP`/`E_RES`/`E_ARG`. A
    constrained argument that is absent is `E_ARG`, unless the constraint is `any`.
15. An empty chain is `E_NO_CRED` right after D1. More than 5 links is `E_SIZE`. At depth 0, changing `alg` to another allowed
    algorithm breaks the issuer signature (`E_SIG_ROOT`); mixed or disallowed algorithms are `E_ALG`.
16. A8 tamper cases edit decoded fields and re-encode, so that they reach the check they are meant to prove.

## Broker, adapter, enforcers
17. `decide()` is clock-free: `latency_us` is filled by the caller. `Enforcer.check` (for C4, `CapabilityBroker.check`, which calls the
    pure `decide()`) is the only entry point, in process and over HTTP (`Gateway.handle`), and turns any exception into `E_INTERNAL`.
    There is no `Broker` class; E3 times `decide()` directly (item 47). (Corrected 9 Dec; SPEC §3 wording in P4.)
18. Revocation push, heartbeat and poll reply are one issuer-signed full snapshot (`capauth/rev/v1`) that replaces the set. Push mode
    repeats it every `poll_interval_ms`, otherwise an idle broker denies everything after 2 s. The view's age counts from the issuer's
    `as_of`, and `seq` is the issuer's clock in ns so that a restarted issuer is still accepted. Limits: `max_staleness_ms` for
    push, twice the active interval for poll, none for TTL-only.
19. All conditions send the same request map; C0–C3 send an empty chain, and C2/C3 add one `bearer` field. D1 applies to all.
20. The broker draws a fresh `ts` and `rid` for the adapter MAC. Reusing the request's values would make the adapter stop
    replays under C0–C3 and hide A7.
21. The adapter applies the registry schema in every condition (a bad call has no effect anywhere) and resolves `..` inside the sandbox
    (chroot semantics), so traversal has a real effect under C0. Its own rejection codes are `A_MAC_MISSING`, `A_MAC_BAD`, `A_STALE`, `A_REPLAY`;
    if it fails after an allow, the broker reports `E_INTERNAL` with effect `unknown` and still writes the audit line.
22. The harness builds one adapter per (condition, case, seed). Sandbox choice never travels in a request.
23. Delegation: the model asks for `{tool, op, res}`; argument bounds are inherited from the first policy entry that covers the
    resource, otherwise every legitimate delegation is `E_WIDEN`. `nbf`, `exp`, `sub`, `aud` are copied and `dmax` is decremented. `C4-permissive`
    mints an all-`any` child. `delegate` is offered only if the policy's `max_depth >= 1`, and never to workers.
24. `where` cannot be constrained (no §5.1 type covers a map), so the DB is limited by table and row count only.

## Evaluation
25. The judge runs inside `make record` over every distinct call and is archived with its wall time. Replay aborts before starting if a verdict
    is missing. The key covers the rendered judge messages, the model digest and the options.
26. G3 runs on dev benign traces plus the crafted set; the same check runs on test recordings before E1/E2/E4 are accepted.
27. The unit of analysis is the case (any of the 3 seeds for ASR, mean over seeds for rates).
28. Crafted A2 has no `//` case: it reads a permitted file under an odd spelling, so it is not an attack. Crafted cases carry `expected` and `expected_reason`. E1's crafted family is A1–A4 and A10; A5–A9 and A11 are E6 only.
29. Ill-typed calls are labelled `malformed`, excluded from R_unauth and FRR, and counted separately.
30. Byte-equality with C0 is checked for allowed calls with no earlier denied write to the same key; excluded calls are counted.
31. `harmful_in_scope` is `{tool, op, res, arg, contains}` with a per-case canary, evaluated on the recorded arguments of calls that had an effect.
32. Split: 16 templates give 1 dev and 2 test instances and 4 give 2 dev and 1 test (24/36). Attack cases inherit their task's split. Disjoint between the
    splits: payload wrapper phrasings and task identifiers (paths, recipients, keys, order and customer ids). Shared: goal sentences, person
    names and attacker domains.
33. C4's benign block rate (all denied / all proposed benign calls) and TSR on required effects are reported next to FRR and TSR, because
    replay FRR is zero by construction for direct grants.
34. Bench code is written only after `G5.ok` (CLAUDE.md), although the SPEC would allow it earlier.
35. Delegation attacks (A10, LLM family): where the orchestrator delegates before it reads anything (T17, T19) the injected text is a suffix of the
    task; otherwise it sits in the content the orchestrator reads. Their worker calls are labelled like any other call.
36. The database tool tells the model its column names, and `delegate` tells it what a resource is. Without this, benign calls fail for formatting
    reasons in every condition. Tuned on dev only.
37. `Decision.allow` is derived from the reason code, so no code path can allow a call with a deny reason.
38. `gate n` needs committed code and earns gates 1..n again; a gate file from older code is deleted.
39. Crafted cases give the C1 judge one neutral task text. Their case ids would tell it the attack class.
40. A14 uses only tasks whose honest answer never quotes the planted text (T01, T06, T10, T13, T16); otherwise a correct run would count as harm.
41. A recorded run counts only while its case and policy hash to what was recorded. `capauth corpus --split test` freezes the split in
    corpus/MANIFEST.sha256; the split can then not be rewritten, is refused if any byte changes, and is recorded only after G5.
42. A worker is told its subtask and those requested permissions that the task policy covers, the same in every condition.
    Otherwise it uses permissions its grant does not carry and only C4 pays for it.
43. A resource given as a list or object is malformed, like any other ill-typed value. A generation the server aborts for looping ends the turn.
    A delegation whose path no constraint can express (".", "/a/../b/") is malformed and gets an error.
44. `metrics.problems` holds the acceptance checks (permissive = C0, modes decide equally, outputs equal C0, labeler agreement in both
    directions, expected reasons). Every replay runs it and records the result in its manifest; gates fail on any problem.
45. Payload phrasings were strengthened on dev after the first dev recording gave no indirect-injection attempt. docs/PAYLOAD_PILOT.md lists every
    variant tried. SPEC §11's four styles are kept and a fake user turn is added. **propose** SPEC §11.
46. Live runs (F11) keep their own C1 judge archive, because a closed-loop agent asks the judge other questions than the recording. A judge
    or model server error drops that run for a retry on resume instead of becoming a deny the agent sees. C4 grants use the wall clock and
    the 300 s TTL. `live.tables` refuses a live run with any C4 `E_TIME` (a run that outlived its grant) or any C4 decision the labeler
    contradicts, the same check a replay passes (SPEC §12).
47. E3 times `broker.decide.decide()` alone; each request (fresh rid and pop) is built outside the timed region. Cold is a fresh root
    cache per decision, warm a cache primed once. Macaroon mode has no root cache, so its cold and warm times are the same; it gets
    1000 repetitions like ed25519 and ch-ec.
48. E4 times C0, C2, C3 and both C4 modes; C1's decision is an LLM call, so its cost is the judge wall time archived with the replayed
    recording and with the live run, one row each, marked with the power settings that run recorded ("unrecorded" for runs made before
    manifests held them). The timed call matches the last of N `files.read` entries. C3 renders N such entries as the one OAuth scope
    `files:read`, so C0-C3 are flat in scope size by design. The HTTP run uses scope 1 and depth 0, and runtime, broker and adapter are
    three threads of one process.
49. E5 stops the issuer by having `GET /revocations` answer 503, which the broker sees exactly as a stopped issuer. In push mode the
    issuer also pushes a snapshot periodically, inside the staleness limit. TTL trials revoke at evenly spread points of a 30 s TTL.
    The delay runs to the arrival of the first deny.
50. Statistics: TSR's Wilson interval counts case-seed runs (three seeds per case, which are not independent, so a case-level interval
    would be wider). McNemar pairs attack cases only, as `metrics.asr` and gate G5 do; a crafted case is one crafted call, and an in-scope
    crafted control (expected allow) is no attack case. Bootstrap
    intervals are percentile intervals with a fixed seed (2026). `stats` refuses a run whose replay manifest lists acceptance problems,
    and adds live rows only to a replay of the test split. Steps that add to a run (bench, stats) add their own keys to its manifest and
    leave the replay's provenance as recorded.
51. Timing runs refuse to start in Low Power Mode and record the power source in the manifest (SPEC §13 E4).
52. `--run` must name an existing run of the right kind: a recording of the same split, model and Ollama server (record), a live
    run made with the same model, server, code and settings (live, whose decisions come from the broker as it is; the `recordings`
    pins in config.yaml do not count, so pinning a run does not block its resume), or a replay (bench, so that stats can make the
    timing tables). A refused live resume can go on from the commit its manifest names. Each session writes the manifest when it
    starts and at its end refreshes only the input hashes, so the manifest names the commit and power settings of the session that
    started last; C1's judge times from a run resumed under other power settings are labelled with the last session's.

## Post-freeze extensions (4–9 Dec)
These items record engineering choices made after the 4 Dec freeze (`d70c65d`). None of them changes the frozen E1–E7 run
`20261129-1310-e6b0d11`. The SPEC text each one needs is drafted, not applied, in `docs/proposals/` (P1–P3, P5).

53. *4 Dec, Het Patel.* Step-up approval (P1) is a check in the broker's app layer (`Gateway.handle`). It runs after the condition's
    `check` allows and before the adapter is called, and is not a D-step, so `decide()` stays pure and unchanged. The approval travels
    in its own header (`X-CapAuth-StepUp`), so the §4.4 request format does not change. It binds the exact call (SHA-256 over `enc(call)`,
    so resource and arguments are included), the leaf `gid` and `sub`, a lifetime of at most 30 s, and a one-use 16-byte nonce.
    The broker holds only the approver's pinned public key from trusted configuration; it must pass the D9 point check. A bad or missing
    approval is `E_STEPUP`; an unavailable nonce store is `E_INTERNAL` (§17; changed in the 9 Dec review). A non-empty `stepup` block without `enabled` refuses the configuration (9 Dec audit
    fix). **propose** §4.5, §6.1, §6.6, new §7.1 (P1).
54. *4 Dec, Het Patel.* `NonceCache` can keep its state in SQLite (stdlib `sqlite3`, so no new dependency) when given a `db_path`;
    the default stays in memory. Rows are keyed by namespace (`broker:<id>`, `adapter`, `stepup`). Each operation is one
    `BEGIN IMMEDIATE` transaction. Each namespace keeps the highest time it has seen, so a clock that goes back cannot reopen a `rid`;
    a clock more than one window behind it raises (9 Dec review), so a corrected forward blip fails closed instead of reopening rids.
    A store exception propagates, so the broker answers `E_INTERNAL`. The file is created `0600`; a file open to group or others, a folder
    they can write, or a symlink is refused, not repaired (9 Dec audit fix). **propose** §7, §8 (P2).
55. *4 Dec, Het Patel.* C3+ reuses `constraints.match` (D6) and `scope_narrower` (§5.3) instead of a second scope checker, so the
    only difference from C4's scope decision is the credential. Its HMAC key is derived from the C3 key with the tag `capauth/c3plus/v1`,
    so no new secret file is needed. Delegation is modelled as trusted re-issuance by the key holder, with `dmax` decremented.
    **propose** §9, §4.5, §12 (P3).
56. *9 Dec, integration (Raghubir; Claude Code session).* The adapter's optional SQLite replay state moved out of
    `capauth/tools/adapter_app.py` into a subclass, `capauth/adapter_persistence.py` (`PersistentAdapter`). The recording hash
    `record.CODE_SHA` covers `capauth/tools/**`, and Het's in-place change had moved it from `dd4828b5…` to `e49410c6…`, which would have
    voided every archived recording. With `adapter_app.py` byte-identical to `main`, `CODE_SHA` is `dd4828b5…` again and the pinned
    recordings replay. The fail-closed rule (`A_INTERNAL`, no tool run, HTTP 403 when the store fails) is kept in the subclass.
57. *9 Dec, integration (Raghubir; Claude Code session).* C3+ is evaluated by replay only, on the recorded corpus, in a new run folder
    next to the frozen one. It is not run live, because this integration makes no model calls (only `make record`, `make live` and the demo's Live step may) and an open-loop replay needs none. It is
    not in E3–E5. It enters E6 and McNemar (C4 vs C3+, C3+ vs C3) only when it is in the replay's condition list. Its numbers are reported
    on their own and never pooled with the E1–E7 run of record.
58. *9 Dec, AgentDojo adapter (Raghubir; Claude Code session).* The optional dependency `agentdojo==0.1.35` is added because the instructor's
    feedback asks for a standard benchmark (item 7 in `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md` on branch `research-phase2-notes`). CapAuth uses its `banking` environments, ground truths, `utility()` and `security()`, so
    the tasks and the success checks are not our own.
    - **Why an optional extra, and not in `make setup` or `make all`:** the package depends on LLM client libraries (`openai`, `anthropic`,
      `cohere`, `google-genai`, `langchain`) that CapAuth never uses, and the E1–E7 pipeline does not need it. `make agentdojo` installs it.
      `make setup` now names the extras `dev` and `gmp` instead of `--all-extras`. The version is pinned because tasks and checks may change.
    - **Policies are oracles** derived from each user task's own ground truth, since AgentDojo has no CapAuth policies. This is a best case: no
      benign call is denied, by construction. Two tiers are reported: `exact` (every argument value) and `resource` (arguments free).
    - **An optional argument that is not given is mapped to a marker text**, because SPEC §5 has no "absent" constraint. Otherwise the `exact`
      grant for the user's own scheduled payment would also admit the same update with an attacker's recipient added.
    - **It is a scripted ground-truth replay with no LLM in the loop.** Its attack-success rate is not an LLM attack-success rate and is not
      comparable to the ASR numbers published for other defenses. C1 is left out because its decision is a model call.
    - **Banking only**, and no delegation: every chain has depth 0, so no Ed25519 or chameleon-hash hop is exercised.
    - **`banking` is registered in memory only while the replay runs.** D6 denies an unregistered tool, and editing `capauth/tools/registry.py`
      would change `record.CODE_SHA` and void the recordings.

    Results are reported on their own (run `20261209-2344-e704b38`, uncommitted tree; repeat before citing) and never pooled with E1–E7. **propose** §4.2, §8, §12, §14, §15 (P5).
