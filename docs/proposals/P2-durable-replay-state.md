# PROPOSAL P2: durable replay state for the broker, the adapter and step-up

**Status: PROPOSAL, not applied.** `docs/SPEC.md` is unchanged. This text describes the code on branch `phase2-integration`. Local `main` was moved to the integration commit `b6a3dac` on 9 Dec (not pushed; `origin/main` is `d70c65d`); that commit predates the 9 Dec audit fixes described below. Code: `capauth/broker/nonce_cache.py` (`NonceCache`), `capauth/enforcers/c4_capability.py` (`nonce_db_path`), `capauth/adapter_persistence.py` (`PersistentAdapter`), `capauth/stepup.py` (namespace `stepup`, PROPOSAL P1). Tests: `tests/unit/test_broker.py`, `tests/unit/test_tools.py`.

`NonceCache` SQLite mode and the broker option were implemented by Het Patel (4 Dec). On 9 Dec, during integration, the adapter option was moved out of `capauth/tools/adapter_app.py` into `capauth/adapter_persistence.py`. It now lives outside the recording hash, and the archived recordings stay valid (`docs/DECISIONS.md` item 56).

## Why

SPEC §7 D7/D11 and §8 keep `rid` in process memory. After a broker or adapter restart, a captured request can be replayed while its timestamp is still accepted (README open item). A durable store closes that gap on one host.

## Proposed SPEC changes

### §7, below the D1–D11 table: replace the nonce-cache bullet with

- The nonce cache holds `rid → expiry` and evicts entries older than the window. Its memory is bounded by the request rate times the window.
- **Store.** The cache is in process memory by default. With `nonce_db_path` set it is a SQLite file, and replay rejection survives a restart. `decide()` stays a pure function of its inputs: the store is injected, and any I/O happens inside the injected store.
- **Namespaces.** One SQLite file may hold several stores, keyed by namespace: `broker:<broker_id>` for D7/D11, `adapter` for §8, `stepup` for §7.1. A `rid` in one namespace never blocks another.
- **Atomicity.** `seen` and `check_and_insert` each run in one `BEGIN IMMEDIATE` transaction. `check_and_insert` returns true exactly once per `(namespace, rid)` within the window, also across processes that share the file.
- **Monotonic time.** Each namespace stores the highest `t` it has seen (`replay_clock`) and uses `max(t, last)`, so a clock that goes back by up to one window cannot reopen a `rid`. A clock more than one window behind `last` (for example after a forward blip that was later corrected) makes the store raise, so the broker denies with `E_INTERNAL` until the clock catches up or an operator resets that namespace's row. Otherwise the blip would have expired every live `rid` while their timestamps still pass D3. The in-memory store also clamps its time to `max(t, last)` (added on 4 Dec in `0a7e649`; the freeze commit `d70c65d` used `t` as given), but it never raises: a clock more than one window behind simply keeps the last time, so the fail-closed guard against a corrected forward blip exists only in SQLite mode. Its state ends with the process.
- **Eviction.** Each `check_and_insert` deletes at most 256 expired rows of its namespace. A row past its expiry counts as absent even before it is deleted.
- **Failure.** If the store raises, the broker denies with `E_INTERNAL` (D7 or D11 inside `Enforcer.check`). The adapter refuses with `A_INTERNAL` (§8). Step-up denies with `E_INTERNAL` (P1). No path allows a call because the store failed.

Schema, as built:

```sql
CREATE TABLE replay_nonces (namespace TEXT NOT NULL, rid BLOB NOT NULL, expires_ms INTEGER NOT NULL, PRIMARY KEY(namespace, rid));
CREATE INDEX replay_expiry ON replay_nonces(namespace, expires_ms);
CREATE TABLE replay_clock (namespace TEXT PRIMARY KEY, last_ms INTEGER NOT NULL);
```

### §8, adapter: change the "Rejects …" bullet to

- Rejects a missing or invalid MAC (`hmac.compare_digest`), a `ts` older than 30 s, and a reused `rid`. Rejection codes: `A_MAC_MISSING`, `A_MAC_BAD`, `A_STALE`, `A_REPLAY`, and `A_INTERNAL` when durable replay state is configured and cannot be checked. Every rejection runs no tool, logs `effect = none` and answers HTTP 403.
- The `rid` cache is in memory by default (window `2 × 30 s`). The durable adapter (`PersistentAdapter`, namespace `adapter`) is a separate class outside `capauth/tools/`. Its code therefore does not enter the recording hash (`record.CODE_SHA`), and recordings made before it existed still replay.

### §6.6, keys and secrets: add

- **Replay-state files** are security state. They are kept on a local disk, are readable and writable only by the broker or adapter process, are not under `results/`, and are never committed. The code creates the file with mode `0600` (and the file's own folder, if missing, with `0700`), and refuses a file that group or others can read or write, a folder that group or others can write (whoever can write it can delete the file), and a symlink (9 Dec audit fix); it never changes an existing file's or folder's mode. Deleting one reopens the replay window it covered.

### §15, configuration: add to the `config.yaml` defaults

```yaml
nonce_db_path: null           # broker D7/D11 store; null = in memory
adapter_nonce_db_path: null   # adapter §8 store; null = in memory
```

Today neither key exists, and no CLI command passes a path. The option is reachable only from code: `CapabilityBroker(..., nonce_db_path=...)` and `PersistentAdapter(..., nonce_db_path=...)`. The harness, replay and benchmarks use the in-memory store. Its `max(t, last)` clamp is new since the run of record, so "unaffected" rests on regression replays, not on the code being unchanged: replay `20261209-1809-0a7e649` of the pinned dev recording gives `cases`, `case_outcomes` and `e6` identical to the G5 run `20261204-1127-83c58b1`, and the C0, C3 and C4 rows of the test replay `20261209-1813-6cb3ad7` equal `20261129-1310-e6b0d11` (worklog of 9 Dec). E3–E5 were not re-run on this code.

### §16, tests that must exist

| Test | Exists on this branch |
|---|---|
| SQLite store: a `rid` inserted before a restart is still refused after it; namespaces are independent; a clock that goes back does not reopen a `rid` | yes, `test_sqlite_nonce_cache_survives_restart_namespaces_and_clock_rollback` |
| Two `NonceCache` instances on one file: exactly one `check_and_insert` of the same `rid` wins | yes, `test_sqlite_nonce_insert_is_atomic_across_cache_instances` |
| C4 broker recreated on the same file refuses a replayed request with `E_REPLAY` | yes, `test_persistent_broker_nonce_rejects_request_after_broker_recreation` |
| Adapter recreated on the same file refuses a replayed MAC'd call with `A_REPLAY`, with no second effect | yes, `test_adapter_replay_state_survives_adapter_recreation` |
| Adapter store failure gives `A_INTERNAL`, HTTP 403, no effect, sandbox unchanged | yes, `test_adapter_nonce_store_failure_fails_closed` |
| A clock more than one window behind the stored time raises instead of serving | yes, `test_sqlite_nonce_cache_refuses_a_clock_more_than_a_window_behind_its_last_time` |
| Broker store failure at D7 or D11 gives `E_INTERNAL` | yes for the decision, `test_broker_store_failure_denies_with_e_internal`; the adapter is not called because `Gateway.handle` forwards only on allow |
| Default construction creates no file, and decisions equal the in-memory store | partly (step-up: `test_sqlite_replay_state_is_created_only_when_configured`); must be added for broker and adapter |
| A new replay-state file is created with mode `0600`; a file open to group or others, a folder group or others can write, and a symlink are refused | yes, `test_sqlite_replay_state_is_owner_only_and_a_readable_file_is_refused` (9 Dec audit fix) |
| `record.CODE_SHA` equals the pinned recordings' `recording_code_sha256` | yes, `test_recording_code_hash_matches_the_pinned_recordings` (skips when `results/` is absent) |

### What this does not establish

One host only. SQLite over a network file system, several hosts, and high request rates were not tested. There is no backup or recovery protocol for the state files. Revocation state is still process-local.
