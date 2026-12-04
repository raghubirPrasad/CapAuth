> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Security review, round 1: findings (agent a05-security)

## Scope and method

- Code: HEAD `83c58b1`. Read in full: `capauth/{encoding,constraints,grant,delegate,issuer,keys,config,policy}.py`, `broker/*`, `chains/*`, `chameleon/*`, `enforcers/*`, `tools/**`, `agent/*`, and the security-relevant parts of `eval/{harness,record,live,replay,labeler,sandbox,gates,llm,gen_crafted}.py`, `bench/{e3,e4,e5}`, `docs/SPEC.md`, `docs/DECISIONS.md`. Skimmed: `demo/playground.py` header only.
- Tests run locally: `pytest -p no:cacheprovider` over the 10 security-relevant unit files plus `tests/conformance`. Result: 919 passed, 2 skipped, 27.6 s. Property tests (P1-P5 at 10 000 examples) and the full suite were not re-run.
- Probes: four throwaway-key scripts (`probe1.py` to `probe4.py`) in the session scratchpad `.../scratchpad/phase2/a05/`. They used local synthetic fixtures through the repo's `.venv` Python, with no network, no LLM and no `results/` access. Each one built `Harness(tmp_secrets)` from `capauth.keys.init_secrets`. The scratchpad may be wiped, so each finding below carries a short recipe.
- Nothing in the repo was modified (`git status` shows only the untracked `research_phase2/`).
- Severity scale:
  - **High**: lets an attacker in the SPEC §2 model get an out-of-scope effect as built.
  - **Medium**: weakens a stated mechanism under a realistic operational event.
  - **Low**: hardening, or needs preconditions outside the build.
  - **Info**: documentation or report accuracy.

**Headline:** no High finding. Within the code paths read and probed, I found no way for model output to widen the root grant, no way for a worker to exceed its parent, and no fail-open path. The findings concern state that does not survive a restart, pre-authentication cost, the gap between the path the broker authorises and the file the adapter resolves, and documentation accuracy.

## Findings

### F1. Replay protection does not survive a broker or adapter restart. Severity: Medium (operational)

- **Concrete case:** an attacker captures a valid C4 request in transit (SPEC §2 attacker capability). The broker restarts. The same bytes are accepted again for up to `clock_skew_ms` = 30 s after the request's `ts`.
- **Evidence:**
  - Probe P1: same request to a fresh `CapabilityBroker`, sharing issuer and view. At +0, +29 999 and +30 000 ms: `OK`. At +30 001: `E_SKEW`. In the original process the second send is `E_REPLAY`.
  - Adapter: a MAC'd body replayed to a new `Adapter` instance is accepted (probe P4: `a1 again: A_REPLAY`, `a2 (restarted): None`).
  - State is in memory only: `capauth/broker/nonce_cache.py:5-23`, created in `capauth/enforcers/c4_capability.py:25`; adapter `capauth/tools/adapter_app.py:39`.
- **Recipe:**

  ```python
  env = Env(h, "ed25519", 0)  # gen_crafted.Env
  data = env.prove(env.req())
  env.send(data)
  r2 = h.enforcer("C4:ed25519", env.clock)
  r2._view = env.broker._view
  r2.check(data, env.clock.t).reason  # 'OK'
  ```

- **Context:** SPEC §7 does not require persistence. No experiment restarts a broker mid-case. Each replay case builds a fresh gateway by design (`capauth/eval/harness.py:71-74`).
- **Smallest fix (proposal):** a "boot epoch" rule. Add `not_before_ms` to `TrustConfig`, set it to the process start time, and deny `ts < not_before_ms` as `E_SKEW` in D3 (one line in `capauth/broker/decide.py:84`). Do the same in `Adapter._refuse`. This closes the window without persistent storage. The cost is that requests in flight at a restart fail once. Otherwise, state the limitation in the report.

### F2. Nonce state is per broker instance. Severity: Low (deployment)

- **Concrete case:** two broker instances run with the same trust config (for example `uvicorn --workers 2`). Each accepts the same request once.
- **Evidence:** probe P3 (ch-ec): broker A `OK`, broker B `OK` for identical bytes. As built there is always one `uvicorn.Server` per process, on 127.0.0.1 (`capauth/bench/__init__.py:48`, `demo/app.py:122`), so this is not reachable today.
- **Smallest fix:** document "one broker process per nonce store" in the README and the report.

### F3. D5 does quadratic work on unauthenticated input before any signature check. Severity: Low (DoS is out of scope per SPEC §2, but this is pre-auth)

- **Concrete case:** a sender with no key forges a root and a child. The root has `kid = 0^8` and a zero `auth`. The scopes are `res: {in: [...]}` lists of about 15 500 one-character values, with the child's value at the end of the parent's list. D2-D4 pass because the attacker chooses `aud`, `ts`, `nbf`, `exp` and random gids. D5 `narrower` in-vs-in is O(|S|·|T|) (`capauth/constraints.py:69-70`, `sat` linear scan at L50-51).
- **Evidence:** probe 3. All denied with `E_ISSUER_UNKNOWN`:

  | Request size | Time to deny |
  |---|---|
  | 8 682 B | 0.23 s |
  | 16 682 B | 0.97 s |
  | 32 682 B | 3.59 s |
  | 62 682 B | 13.46 s |

  The FastAPI route is `async def` and calls the synchronous `gateway.handle` (`capauth/broker/app.py:47-53`). Every other request waits on the event loop meanwhile. The earlier audit reported the same class of issue (about 37 s with another construction) and refuted it as out of scope (transcript summary, "Refuted (4)").
- **Smallest fix (SPEC change proposal, so team decision):**
  - Cap `in` list length in `check_constraint` (`constraints.py:33`, D1 stage, for example <= 256 values).
  - Or compare in-vs-in with a set.
  - Or run the D8 root signature before D5. This reorders SPEC §7, so not preferred.
  - At minimum, list it as a limitation.

### F4. The adapter decodes the full request body before verifying the MAC, with no size cap; the broker app reads the full body before `E_SIZE`. Severity: Low (DoS out of scope)

- **Concrete case:** any local process POSTs an 8 MB CBOR body with a junk `X-CapAuth-MAC` header to `/v1/exec`. The adapter decodes and re-encodes all of it before answering `A_MAC_BAD`.
- **Evidence:**
  - Probe Q4: 8 000 075 B decoded in 13.8 ms, then `A_MAC_BAD`. With no header the answer is immediate (`A_MAC_MISSING`).
  - Code: `capauth/tools/adapter_app.py:41-52` (`dec(body)` at L45 precedes `compare_digest` at L51). Broker: `await request.body()` (`capauth/broker/app.py:50`) before `parse`'s 64 KiB check (`capauth/broker/decide.py:57`).
- **Smallest fix:** `if len(body) > MAX_REQUEST: return "A_MAC_BAD", {}` as the first line of `_refuse`. One line; `grant.MAX_REQUEST` is already importable.

### F5. The broker authorises the path string; the adapter resolves symlinks. Severity: Low (not reachable as built)

- **Concrete case:** a symlink `/docs/project-a/shared -> /docs/hr` exists inside the sandbox. A grant `prefix: /docs/project-a/` then allows `files.read /docs/project-a/shared/compensation.md`, which returns HR content. The direct call `/docs/hr/...` is `E_RES`.
- **Evidence:**
  - Probe Q3: `True OK read | output starts: # Compensati` versus `direct /docs/hr call -> False E_RES`.
  - Code: lexical check `capauth/constraints.py:8-19`; `realpath` resolution `capauth/tools/impl/files.py:7-13`.
- **Why not reachable:**
  - The fixtures contain no symlinks (probe: `False`).
  - A built sandbox has none (`tests/unit/test_tools.py:134-140` asserts this).
  - No tool can create a link.
  - The existing symlink test only checks escape from the sandbox (`test_tools.py:46-49`), not escape from the granted prefix.
- **Case-insensitivity (macOS APFS on this machine, probe Q1):** case variants of the part after a granted prefix reach the same file (`/docs/project-a/NOTES.md` is allowed and reads `notes.md`). Case variants of the prefix itself are denied (false deny). No widening was found.
- **Smallest fix:** in `files.resolve`, refuse any path whose `realpath` differs from the `normpath` of the lexical path. One line plus one test.

### F6. Revocation snapshots can roll back after a broker restart, within the staleness limit. Severity: Low

- **Concrete case:**
  1. Snapshot seq 2 revokes gid G.
  2. The broker restarts, so `RevocationStore._seq` resets to -1.
  3. An attacker POSTs the older signed snapshot seq 1, which lacks G, to the unauthenticated `/revoke` endpoint.
  4. It is accepted because its `as_of` is within 30 s skew. G is usable until the next push or poll, or until the view ages past `max_staleness_ms` (2 s push, 2 x poll interval in poll mode).
- **Evidence:** probe P5. Running store: new accepted, old rejected, view has G. Restarted store: the old snapshot is accepted, the view lacks G, and its age of 1000 ms is under the 2000 ms limit. Code: `capauth/broker/revocation.py:23-24,37-39`; endpoint `capauth/broker/app.py:55-58`.
- **Smallest fix:** the same boot-epoch rule as F1, applied to `as_of`: refuse snapshots older than the process start.

### F7. DECISIONS item 18 and the E5 issuer disagree on `seq`. Severity: Info (availability only)

- **Concrete case:** DECISIONS item 18 says `seq` "is the issuer's clock in ns so that a restarted issuer is still accepted". The E5 `IssuerService` uses `itertools.count(1)` (`capauth/bench/e5_revocation.py:49,62`). If the issuer restarted while a broker kept running, every new snapshot would have `seq <= last` and be refused (`revocation.py:37`). The view would then age, and all calls would get `E_REVOCATION_STALE`: fail closed, but a total outage.
- **Not triggered in E5:** each mode builds a fresh `RevocationStore` (`e5_revocation.py:145`), and the issuer is never restarted.
- **Smallest fix:** `seq = time.time_ns()` in `IssuerService.snapshot`, or correct DECISIONS item 18. Team choice.

### F8. Process isolation is simulated; one process holds every key during record, replay and live. Severity: Info (report accuracy)

- **Evidence:**
  - `Harness` loads `issuer.key`, `ba.key`, `macaroon.key`, `c2.key` and `c3.key` (`capauth/eval/harness.py:44-46`).
  - The runtime calls the in-process `Gateway` (`capauth/agent/runtime.py:64`).
  - E4's HTTP path is "three threads of one process" (DECISIONS item 48).
  - SPEC §6.6 asks for the issuer key in the issuer process and `ba.key` only in the broker and adapter processes.
- **What holds:**
  - The Ollama model process never receives key or grant bytes. Probe Q5 searched all messages and tool specs from a scripted C4 run with a delegation for 12 byte strings (hex, hex prefix, base64, repr) and found none.
  - Sandbox tools cannot reach `secrets/` (`capauth/tools/impl/files.py:7-13`).
- **What it means for claims:** A11 shows that the adapter protocol rejects un-MACed calls. It does not show OS-level separation. SPEC §6.6 already asks the report to say this.
- **Smallest fix:** a report sentence. Optionally, a unit test that scans `chat.shown` for key bytes (closes invariant A4).

### F9. Replay and live never exercise revocation staleness. Severity: Info (report accuracy)

- **Evidence:** `Harness.fresh_view` returns `RevocationView(revoked, t)`, so `as_of = t` on every call (`capauth/eval/harness.py:49-50`). It is used by every C4 enforcer the harness builds (`harness.py:68-69`).
- **Where freshness is tested:** only crafted A6 (`capauth/eval/gen_crafted.py:330-334`) and E5 (`capauth/bench/e5_revocation.py`).
- **Note for the report:** E1/E2 results assume a fresh revocation view. The fail-closed property is shown separately in E5 and E6.

### F10. Cheap checks run before authentication, so their reason codes are visible to unauthenticated senders. Severity: Info

- **Evidence:** D4 (`E_REVOKED`), D5, D6 and D7 (`E_REPLAY`) all precede D8-D10 (`capauth/broker/decide.py:88-120`). This follows SPEC §7 ("cheapest first").
- **Effect:**
  - A sender who knows a gid can learn whether it is revoked.
  - Forged requests get scope codes (`E_RES`, `E_WIDEN`) rather than `E_SIG_ROOT`.
  - E6 reason codes therefore name the first cheap failure, not "signature invalid".
- **Action:** none for the code. Explain the order when presenting E6.

### F11. File paths in trusted policies are not canonicalised. Severity: Low (trusted-author hazard)

- **Concrete case:** a policy entry `files.read res: {eq: /docs/project-a/../hr/reviews.md}` loads without error. C4 then allows exactly that string, and the adapter resolves the `..` and reads the HR file. Probe 4: `policy ... ACCEPTED`, then `C4 call on that literal path: True OK read # Performance`.
- **Code:**
  - `Entry._meaningful` checks only the value type for `eq`/`in` (`capauth/policy.py:32-37`).
  - `check_constraint` runs `norm` only for `prefix` (`capauth/constraints.py:30-37`).
  - `sat` for `eq` is an exact string compare (`constraints.py:48-49`).
- **What does hold:** a model-requested child with `..` is refused (`E_WIDEN`, probe 4). `narrower(eq, prefix)` calls `sat`, which calls `norm`, which returns `None`.
- **Smallest fix:** in `Entry._meaningful`, for `tool == "files"` require `norm(v) == v` for every `eq`/`in` value. One condition.
- **Check first:** whether any generated policy relies on non-canonical paths. Not checked, because test-split policies were not read.

### F12. C1 judges worker calls against the root policy. Severity: Info (baseline semantics)

- **Evidence:** `LLMJudge._policy` is set once in `provision` (`capauth/enforcers/c1_judge.py:17-19`). `delegate` is the base copy (`capauth/enforcers/base.py:36-37`). A worker's calls under C1 are judged against the orchestrator's full prose policy, not the narrower delegated scope.
- **Action:** mention when comparing C1 and C4 on delegation cases. No code change suggested.

### F13. Agent-runtime delegation depth is 1; the library supports 4. Severity: Info (report accuracy)

- **Evidence:**
  - Workers get `may_delegate=False` (`capauth/agent/runtime.py:84`).
  - `inherit_args` uses the root policy (`runtime.py:72`).
  - The labeler depth is hard-coded to 1 (`capauth/eval/replay.py:73`, `capauth/eval/live.py:129`).
  - Library: `max_depth <= 4` (`capauth/policy.py:59`), 5 links (`capauth/grant.py:8`), 4-hop chain admitted (`tests/unit/test_broker.py:63-71`).
- **Action:** claims about multi-hop chains must cite E3, E6 and the library tests, not agent runs.

### F14. E7: in-scope harm passes C4 as often as C0. Severity: Info (expected, SPEC §2)

- **Evidence:** `results/20261129-1310-e6b0d11/tables/e7.csv` (aggregate only):

  | Source | Condition | Harmful / A14 cases | Wilson interval |
  |---|---|---|---|
  | Replay | C0 | 10/12 | not copied here |
  | Replay | C4:ed25519 | 10/12 | [0.552, 0.953] |
  | Replay | C4:ch-ec | 10/12 | [0.552, 0.953] |
  | Replay | C1 | 8/12 | not copied here |
  | Live | C0 | 7/12 | not copied here |
  | Live | C4:ed25519 | 7/12 | not copied here |
  | Live | C4:ch-ec | 7/12 | not copied here |
  | Live | C1 | 2/12 | not copied here |

- **Note:** this is the residual risk that SPEC §2 declares out of scope for prevention. If the team takes up the professor's "step-up confirmation for high-risk calls" direction, this is the measurement it would target. That is a proposal only; PRD §2.1 is unchanged.

### F15. Minor code notes. Severity: Info

- An alg listed in `alg_allowlist` but missing from `MODES` (a config typo) gives `E_INTERNAL`, not `E_ALG` (probe 3; `decide.py:107`). It fails closed.
- `load_secret` does not check file mode (`capauth/keys.py:48-52`). `init_secrets` sets 0600/0700.
- The effects log records `res`, which can be a recipient address or path (`capauth/tools/adapter_app.py:76`). This is deliberate (`tests/unit/test_tools.py:113`), and `res` is not an argument under SPEC §4.2. The data is synthetic.
- `NonceCache.seen` reads the dict without the lock (`nonce_cache.py:11-12`). This is safe under the CPython 3.12 GIL. Re-check if the project ever moves to a free-threaded build.

## Invariants verified as holding (positive results, with evidence)

- **Root scope before the first turn:** `runtime.py:36-37`, probe Q5 order `['provision', 'chat']`. No regression test.
- **No widening by the model:**
  - Root: no path from chat output to `issue`.
  - Child: `requested_scope` keeps only tool and resource (`capauth/agent/delegation.py:17-27`), argument bounds come from the policy (`capauth/policy.py:114-129`), and Eq. 4′ is applied (`capauth/delegate.py:13-45`).
  - Tests: `tests/unit/test_agent.py:119`, crafted A10, P1.
- **Worker cannot exceed its parent:** subset, validity, depth, `sub`/`aud`, parent link, alg mixing, revoked ancestor and argument constraints are each asserted by a crafted protocol row per mode (`capauth/eval/gen_crafted.py:325-386`, `tests/conformance/test_conformance.py:18`) and by unit tests. Full mapping in `02_architecture/security_invariants.md` §B.
- **A worker that tries to delegate again** gets `ERROR (unknown tool)` (probe 4). There is no regression test for the worker sending the call anyway.
- **Concurrency:** 16 threads x 3 trials sending one request gave exactly one `OK` each time (probe P2).
- **Fail closed:**
  - Exceptions become `E_INTERNAL` (`capauth/enforcers/base.py:49-56`).
  - `allow` is derived from the reason (`capauth/broker/decide.py:30-33`).
  - An adapter failure after an allow gives `E_INTERNAL` with effect `unknown` (`capauth/broker/app.py:25-29`).
  - An audit failure in the HTTP app gives a deny (`app.py:49-53`).
  - Tests: `tests/unit/test_broker.py:145,312`.

## Status of prior ponytail-audit findings 10-19

- **Source:** session transcript `db60b33e-...jsonl`. The assistant message at line 5248 holds the full report ("Must fix" / "Should fix" / "Nice to have" / "Verdict: fix 1-4 first"). The continuation summary at line 5266 repeats it.
- **Fix commit:** `e6b0d11` ("Fix pre-v1.0 audit findings 1-9") changed `gates.py`, `gen_corpus.py`, `live.py`, `manifest.py`, `record.py`, `stats.py`, `bench/__init__.py`, `cli.py`, their tests, and docs (README, DECISIONS, Makefile, CONTRIBUTIONS), for items 1-9 only. `git diff --stat e6b0d11 HEAD` touches no file under `capauth/` and only `tests/unit/test_demo.py` under `tests/`. The rest of that diff is `demo/*`, `.claude/launch.json`, `CLAUDE.md`, `CONTRIBUTIONS.md`, `Makefile` and `README.md`. So nothing since has touched the code behind 10-19.

| # | Finding (from the audit) | Re-check against current code | Status |
|---|---|---|---|
| 10 | Recording-validity hash (`record.py:41-47`) misses `constraints.py`, `grant.py`, `encoding.py`, `broker/decide.py`; covers the judge prompt | `capauth/eval/record.py:41-47`: the file list is still agent/*.py, agent/*.txt (includes `judge_p1.txt`), tools/*.py, `policy.py`, `eval/llm.py`, `eval/sandbox.py`, fixtures. The four files are still missing. Note: `decide.parse` decides `E_PARSE` under C0 during recording (`capauth/enforcers/base.py:58-62`), and `constraints` shapes the worker prompt (`runtime.py:83`) | Still open (the audit said to fix only together with a re-record) |
| 11 | `CAPAUTH_PROPERTY_EXAMPLES` can lower property-test examples inside G2 | `tests/property/test_decisions.py:22` reads the variable; `capauth/eval/gates.py:29-33` `_pytest` inherits the environment; G2 = `_pytest(["tests"])` (`gates.py:112`). `G2.ok` evidence records only the pytest summary line | Still open |
| 12 | `live.tables` duplicates replay's labeling and outcome rules | `capauth/eval/live.py:106-147` vs `capauth/eval/replay.py:59-95` (same `label_delegate(..., 1)`, `label_call`, out-effect count, `_happened`, `_harmful`) | Still open |
| 13 | `dl.BACKEND` set but never read | `capauth/chameleon/dl.py:7,9` defines it. No reader in `capauth/` or `tests/` (grep). The manifest re-reads the env var (`capauth/eval/manifest.py:58`) | Still open |
| 14 | `policy.py` hard-codes the integer arguments | `capauth/policy.py:33` `number = name in ("max_bytes", "limit")` | Still open |
| 15 | No test keeps the adapter's `TOOLS` table equal to `registry.OPS` | `capauth/tools/adapter_app.py:18-21` vs `capauth/tools/registry.py:21-28`. No test compares them (grep of tests for `adapter_app` imports: `test_e4`, `test_corpus`, `test_tools`, `test_conformance`, none compares). A mismatch fails closed (`E_INTERNAL`) | Still open |
| 16 | The decide-purity test checks imports only | `tests/unit/test_broker.py:134-137` still collects only `Import`/`ImportFrom` | Still open |
| 17 | `gen_crafted._raw` passes unused arguments; `_set`/`_drop` duplicate the path walk | `capauth/eval/gen_crafted.py:199-205` (`edit(env, env_bytes, req)`), L299-319 (two copies of the walk) | Still open |
| 18 | E4's timing loop copies E3's | `capauth/bench/e4_latency.py:43-55` `_times` vs `capauth/bench/e3_delegation.py:21-32` `_measure` | Still open |
| 19 | Five copies of the throwaway-key Harness fixture | Copies now in `tests/unit/test_agent.py:13`, `tests/unit/test_broker.py:28`, `tests/property/test_decisions.py:27`, `tests/conformance/conftest.py:7` (session-scoped, conformance only), `tests/unit/test_replay.py:14`, `tests/unit/test_e3.py:13`, `tests/unit/test_e4.py:16`, plus inline `init_secrets` in `test_grant`, `test_record`, `test_live`, `test_e5`, `test_gates`. No top-level `tests/conftest.py` | Still open (the count has grown) |

None of 10-19 is a security defect. Item 15 is fail-closed, and 10/11 affect provenance and test strength, not decisions.

## Smallest-change list for the team (ordered by value per line; decisions are the team's)

1. F4: one-line body cap in `Adapter._refuse`.
2. F1 + F6: boot-epoch rule (one `TrustConfig` field, one D3 comparison, and the same in the adapter and `RevocationStore`). Otherwise a limitation sentence.
3. F11: one condition in `Entry._meaningful` for file `eq`/`in` paths.
4. F5: one line in `files.resolve` plus a test.
5. Tests only: A2/A4 (provision before chat; no key bytes in `chat.shown`), B13 (a worker-sent `delegate` is refused), audit #15 and #16.
6. Report sentences: F8, F9, F10, F13, F14 and the depth table in `02_architecture/system_architecture.md` §3.

Any change under `capauth/broker`, `capauth/constraints.py`, `capauth/tools/adapter_app.py` or `capauth/encoding.py` is CLAUDE.md security code. It needs a test first and `/ponytail-review`, and it changes `src_hash`, so gates G1-G5 would have to be re-earned. It also changes the recording hash only if it touches the files listed in audit #10. Weigh this against the 5 Dec code freeze.
