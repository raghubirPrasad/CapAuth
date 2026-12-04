> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Crypto audit findings (agent a03, 4 Dec 2026, HEAD 83c58b1, read-only)

- Companion as-built notes: `research_phase2/02_architecture/cryptographic_design.md`.
- **Severity scale.**
  - **must**: blocks a correct submission;
  - **should**: fix or state before the freeze or in the report;
  - **nice**: optional, after the freeze is fine;
  - **info**: verified OK, or context.
- **Fix rule.** Fixes are the smallest change. None were applied: this audit edits no code, SPEC or PRD.

## Summary

- No **must** items. The construction matches SPEC §6 equation by equation, and the broker's crypto checks fail closed.
- Evidence for that:
  - independent test vectors;
  - 622 unit and conformance tests passed, 2 skipped (expected);
  - 71 property tests (P1–P5) passed at N = 10 000.
- The **should** items are:
  - one protocol gap: replay after a restart (F1);
  - report and SPEC wording or framing items: F3, F4, F5, F6, F8, F10.

| # | Sev | Title |
|---|---|---|
| F1 | should | Captured requests (and adapter MACs) replay after a broker or adapter restart |
| F2 | nice | Nonce caches assume a non-decreasing clock; some HTTP paths use the wall clock |
| F3 | should | Framing: the chameleon modes act as per-grant Schnorr-type proofs; security is informal and partly UNVERIFIED |
| F4 | should | ch-* key exposure depends entirely on fresh k per opening (Ed25519 mode does not) |
| F5 | should | Macaroon mode: list exactly what it does not give, for E6 |
| F6 | should | SPEC vs code disagreements to report to the team |
| F7 | nice | Revocation `seq` restarts at 1 in E5's issuer service, contrary to DECISIONS #18 |
| F8 | should | Composition: PoP proves possession, not intent; who sets scope |
| F9 | info | `cryptography` accepts identity-key signatures; the extra point check is load-bearing |
| F10 | should | All keys share one process in replay and live runs ("simulated isolation") |
| F11 | nice | Adapter MAC is not bound to an adapter instance or sandbox |
| F12 | nice | Issuer and `delegate()` do not validate `agt.pk` at mint time |
| F13 | info | libsodium ≥ 1.0.22 dependency is guarded at import (fails closed) |
| F14 | info | Not constant time (Python big-int arithmetic, `pow`) |
| F15 | info | `ch-dl` and `ch-ec` are at different security levels |
| F16 | info | Cost amplification by holders of valid chains in `ch-dl` |
| F17 | info | Encoding, domain separation and canonicality: verified OK |
| F18 | nice | Test gaps |
| F19 | info | Revocation snapshot authentication: verified OK, with notes |
| F20 | info | Chosen-key and rogue-key: no exposure found |

---

### F1 (should): captured requests replay after a broker or adapter restart

- **Case.** An attacker records an allowed request `q` (SPEC §2 allows observing and resending). The broker process restarts within 30 s of `q.ts`. The attacker resends `q` and it is allowed again, so the effect happens twice.
  - The same applies to a broker→adapter MAC captured on localhost and resent to a restarted adapter within 30 s.
  - This fits A11's "replay of a captured MAC", but A11 does not restart the adapter.
- **Evidence.**
  - `broker/nonce_cache.py:5-23` and `tools/adapter_app.py:39` are memory only.
  - `decide.py:100-102,121-122` is the only replay state.
  - Session scratch run, simulating a restart with a new `CapabilityBroker` and the same keys:

    | Mode | first | immediate replay | replay to restarted broker after +29 s |
    |---|---|---|---|
    | ed25519 | `OK` | `E_REPLAY` | `OK` |
    | ch-ec | `OK` | `E_REPLAY` | `OK` |
    | macaroon | `OK` | `E_REPLAY` | `OK` |

  - Adapter: `None` / `A_REPLAY` / `None` (accepted) after +20 s.
  - Script: `…/scratchpad/phase2/a03/checks.py`.
- **Partial mitigation.** In push or poll mode a restarted broker has `view = None`, so it answers `E_REVOCATION_STALE` until the first snapshot arrives (≤ 1 s push repeat, DECISIONS #18). The window shrinks but does not close.
- **Experiments affected?** No. Replay and live runs use one in-process broker per case with an injected clock (`eval/harness.py`). Only the HTTP paths (E4/E5 benches, G3 gate, demo) have a restartable process.
- **Smallest fix (pick one).**
  1. **Report only:** state that replay protection holds within one broker and adapter lifetime (DPoP has the same caveat: RFC 9449 §11.1 notes jti tracking "may not always be feasible").
  2. **Code:** record `t_start` in the app layer and deny requests with `ts ≤ t_start + skew_ms`, as a startup quarantine. `decide()` stays pure if `t_start` goes into `TrustConfig`. Mirror this in `Adapter` with `MAX_AGE_MS`.

### F2 (nice): nonce caches assume a non-decreasing clock

- **Case.**
  1. A `rid` is accepted at `t1` (expiry `t1 + 120 s`).
  2. A later insert at `t > t1 + 120 s` evicts it (`nonce_cache.py:17-18`).
  3. The wall clock then steps back by more than about 90 s.
  4. `q.ts` is again within skew, and the same `rid` is accepted.
- **Evidence.** Session scratch: `NonceCache(120000)`, insert at 1 000, insert another at 121 001, re-insert the first at 21 000 → `True` (accepted).
  - Clocks: E5 uses `time.monotonic_ns` (`bench/e5_revocation.py:39-41`).
  - E4 HTTP (`bench/e4_latency.py:102`), record and live (`eval/record.py:19`) and the G3 gate use `time.time_ns`.
  - Replay uses the injected `Clock` (`eval/harness.py:24-31`).
- **Impact.** Needs an NTP step backwards of more than 90 s during a run. No experiment depends on it.
- **Smallest fix.** Note it in the report, or derive HTTP-path clocks from `time.monotonic_ns()` plus a fixed epoch offset taken once at start (as E5 effectively does).

### F3 (should): framing of the chameleon modes

- **Observation from the code** (not a proof).
  - Every hop and every PoP opens a public, per-grant constant `C = H_q(anchor, gid, pk)` to a fresh `m`. No initial `(m, r, s)` is ever re-opened (`chains/chameleon.py:14-31`; SPEC "What we changed", `docs/SPEC.md:348-351`).
  - An opening `(r, s)` with `r − C = F(y^e g^s)` and `e = H(m, r)` is a Schnorr-type proof of knowledge of `x` bound to `m`. The "chameleon" (collision-adaptation) property is used only in that sense.
- **What this means for claim (1) of PRD §2.1.**
  - Security of `ch-*` hop and PoP authentication is no stronger than Ed25519 here. P3 shows the two give equal decisions (`tests/property/test_decisions.py:106-120`).
  - The measurable differences are cost and size: `ch-ec` is on a par with Ed25519; `ch-dl` is roughly 400× slower per `decide` (E3: 78 ms vs 0.19 ms warm at depth 0, `results/20261129-1310-e6b0d11/tables/e3.csv`).
  - Fragility also differs (F4).
- **Security basis.**
  - AdM primary paper: IACR ePrint 2004/243. The abstract page confirms the title, the authors and a DL-based scheme. The PDF returned **HTTP 403** on 4 Dec 2026, so the exact theorem, model and assumptions are **UNVERIFIED**.
  - [1] §3.2.1 (PDF p.5) argues key-exposure freeness informally ("x cannot be isolated").
  - For `ch-dl`, `F(z) = z mod q` is not injective on the subgroup (`z` and `z + q` can both be residues). Whether AdM's argument handles this is UNVERIFIED.
  - For `ch-ec` the SPEC replaces `F` with a hash and calls the argument informal (`docs/SPEC.md:353`).
- **Proposal for the team** (not a claim change by this agent):
  - keep the claim as "adaptation of [1]'s mechanism";
  - describe ch-* as "implemented exactly as SPEC §6.4 and cross-checked by independent vectors, security argued informally";
  - avoid any wording that implies an extra security property over Ed25519 chains;
  - prepare a Q&A answer for "what does the chameleon hash add?". Factually: [1]'s structure carried into delegation (the issuer authenticates `y` and, through `gid`, the anchor; holders produce collisions), plus a cost comparison.

### F4 (should): ch-* key exposure depends on fresh k per opening

- **Case.** Any two openings under the same `x` that share `k` (same or different anchor, different `m`) give `x = (s1 − s2)/(e2 − e1) mod q`. That `x` can then open every anchor of that agent's grants: forge children and PoPs until the grant expires.
- **Evidence.**
  - Algebra test `tests/unit/test_chameleon.py:63-70`.
  - `k = 1 + secrets.randbelow(q−1)` per opening (`chameleon/base.py:44-45`). The fixed-k helper `_open_with_k` (`base.py:37-41`) is reached only from `open_` and from two tests (session grep).
  - Session: 2000 openings of one (anchor, m) → 2000 distinct `r`.
  - Ed25519 nonces are deterministic (RFC 8032), so Ed25519 mode does not have this failure mode.
- **Current status.** The code is correct. `secrets` uses the OS CSPRNG with no userspace state, so it is safe across `fork`.
  - Residual risks: a VM snapshot restore or cloned process that replays RNG output, or a broken OS RNG.
- **Smallest fix.**
  - Before the freeze: none needed. State the dependency in the report.
  - After the freeze (needs a SPEC §6.4 change; the SPEC says "implemented exactly as written"): a hedged nonce, `k = H_q("capauth/k/v1", x, C, m, 32 random bytes)`, or zero.

### F5 (should): macaroon mode, exact non-guarantees (for E6)

- **Verified in code and session.**
  - **(a) Bearer.**
    - `verify_pop` always returns True (`chains/macaroon.py:44-48`).
    - Captured chains are re-usable with a fresh `rid`, `ts`, `aud` and call: conformance `captured-fresh-rid`, `missing-pop` and `foreign-pop` expect `OK` (`eval/gen_crafted.py:339,353-354`).
  - **(b) Anyone holding the leaf tag can mint further children.**
    - The parent's tag is the HMAC key (`macaroon.py:29-31`).
    - Session: a child minted with `sk=None` and a chosen `agt.id` verifies.
  - **(c)** `agt.id` is unauthenticated free text, so per-agent audit attribution is not cryptographic.
  - **(d)** The broker holds `k_root` (`issuer.py:16-18`; `grant.py:11-14`), can mint any grant, and nobody else can verify.
  - **(e)** No request integrity against in-transit tampering (SPEC §2 attacker) within the leaf's scope.
- **What it does keep.**
  - Append-only attenuation: only the leaf tag travels, so links cannot be dropped (`macaroon.py:1-5`; DECISIONS #6).
  - Eq. 4′ is still enforced at D5.
  - An empty `k_root` is refused (`macaroon.py:34`; `test_chains.py:150-152`).
- **Smallest fix.** Wording only. E6 rows for macaroon should read as "expected by design (bearer)", consistent with SPEC §6.5 (`docs/SPEC.md:390-392`) and DECISIONS #6 ("the whole holder-binding family, not exactly two cases").

### F6 (should): SPEC vs code disagreements (report to the team, per CLAUDE.md)

| # | SPEC says | Code does | Pointer | Safer side |
|---|---|---|---|---|
| a | §4.4 / §6.5: every macaroon link carries its tag | only the leaf tag travels | `chains/macaroon.py:1-5,31`; DECISIONS #6 (marked **propose**) | code. Per-link tags would let a worker drop its link and regain the parent's scope. |
| b | §6.1 domain-tag list | adds `capauth/rev/v1` for revocation snapshots | `encoding.py:15`; `broker/revocation.py:15-17`; DECISIONS #18 | code. The SPEC list is incomplete. |
| c | §6.2 cache key `SHA-256(enc(g_0) ‖ auth_0)` | `SHA-256(issuer.pk ‖ enc({g, auth}))` | `broker/decide.py:45`; DECISIONS #8 | code (survives a key change; `test_broker.py:183-188`) |
| d | §6.4: no canonicality rule for `(r, s)` | `r < q`, `0 < s < q`; otherwise reject | `chameleon/base.py:29-34`; DECISIONS #4 | code (blocks `s + q` malleability) |
| e | §6.4.1: "not the identity" | `is_valid_point` also rejects every small-order and mixed-order point | `chameleon/ec.py:32-34` | code (stricter) |

- **Smallest fix.** Propose SPEC wording changes to the team for a–d. Do not edit the SPEC without being asked (CLAUDE.md).

### F7 (nice): revocation `seq` restarts at 1 in E5's issuer service

- **Case.** DECISIONS #18 says "`seq` is the issuer's clock in ns so that a restarted issuer is still accepted". The E5 `IssuerService` uses `itertools.count(1)` (`bench/e5_revocation.py:49`).
  - A restarted issuer service would have every snapshot rejected (`seq <= self._seq`, `broker/revocation.py:37`).
  - The broker would then fail closed with `E_REVOCATION_STALE`. That is availability, not safety.
- **Evidence.** Session: `seq 10` accepted, then `seq 1` from a "restarted issuer" → `False`.
- **Impact.** None on E5. E5 stops the issuer by answering 503, not by restarting it (DECISIONS #49).
- **Smallest fix.** `itertools.count(time.time_ns())`, or reword DECISIONS #18.

### F8 (should): composition, what the crypto does not cover

- **PoP proves that the holder of the leaf key produced this exact request.**
  - SPEC §2 makes the runtime trusted and has it sign whatever the model proposes (`docs/SPEC.md:37`; `agent/runtime.py:58-67`).
  - So an injected call that is inside the grant's scope carries perfectly valid crypto. This is E7 residual risk, the analogue of RFC 9449 §11.4 (untrusted code in the client context can create valid proofs).
  - It is not a broken primitive.
- **Who sets scope (professor's question 5).**
  - Root scope comes from the task policy YAML (`enforcers/c4_capability.py:29`, `policy.scope()`), never from the model.
  - Child scopes are *requested* by the model (`agent/delegation.py:7-28`; `agent/runtime.py:69-84`).
  - Argument bounds are inherited from policy (`policy.inherit_args`), and D5 / Eq. 4′ enforces that the child is a subset of the parent at mint time (`delegate.py:31-45`) and at the broker (`decide.py:94-96`).
  - The crypto authenticates who minted a child, not why.
- **Smallest fix.** Report wording: separate "unforgeable and holder-bound" (crypto) from "intended by the principal" (not covered).

### F9 (info): Ed25519 library strictness

- **Session results** (`cryptography` 50.0.2, OpenSSL 4.0.3):
  - S ≥ L: rejected;
  - order-8 public key: **loads**;
  - identity public key with signature `(R = identity, S = 0)`: **verifies an arbitrary message**.
- **Why that is safe here.** Every `agt.pk` passes `ec.valid_pk` before any hop or PoP check (`chains/ed25519.py:29-31`; `decide.py:113-115`). The conformance case `invalid-key` gives `E_KEY_INVALID` (`gen_crafted.py:351-352`). The issuer key is pinned from config.
- **Action.** Keep the check. Do not "simplify" it away; it is load-bearing.

### F10 (should): key co-location ("simulated isolation", SPEC §6.6)

- **Case.** In replay, live runs, tests and the demo, the issuer key, `k_root`, `k_ba`, the C2/C3 keys and all agent keys sit in one Python process:
  - `eval/harness.py:44-46`;
  - the C4 enforcer holds the `Issuer` (`enforcers/c4_capability.py:18-25`).
- **What still holds.**
  - The model (Ollama, a separate process) never receives keys or grants (`agent/runtime.py:39-53`).
  - No tool can read `secrets/` (`tools/impl/files.py:7-13`; `test_tools.py:40-49`).
  - `secrets/` is 0700 with 0600 files and gitignored (session `ls`; `.gitignore:8`).
- **What it means for results.** The A11 and G3 bypass results (`eval/gates.py:60-78`) show the adapter rejects callers without `k_ba`. They do not show isolation from compromised runtime code (out of scope, SPEC §2).
- **Smallest fix.** One sentence in the report. SPEC `docs/SPEC.md:398` already asks for it.

### F11 (nice): adapter MAC is not bound to an adapter instance

- **Case.** One adapter is built per (condition, case, seed), and all share `k_ba` (`eval/harness.py:71-74`; DECISIONS #22). Each has its own `rid` cache (`adapter_app.py:39`), so a MAC accepted by one instance would be accepted by a sibling instance within 30 s.
- **Impact.** In-process only, with no network attacker. The single HTTP adapter is unaffected.
- **Smallest fix.** None needed. If wanted, append an adapter id to the MAC input (`adapter_app.py:24-25`).

### F12 (nice): `agt.pk` is not validated at mint time

- **Case.** `Issuer.issue` (`issuer.py:20-24`) and `delegate()` (`delegate.py:31-45`) accept any `pk`. A weak key is caught only at the broker's D9 (`decide.py:114-115`), so the failure surfaces late, as `E_KEY_INVALID`.
- **Impact.** Fails closed. Runtime keys always come from `keygen`.
- **Smallest fix.** Optional `MODES[alg].valid_pk(agent.pk)` check in `Issuer.issue` and `delegate`.

### F13 (info): libsodium version guard

- The guard is `chameleon/ec.py:37-39`: it raises `ImportError` if libsodium accepts an order-2q point.
- On this machine: libsodium 1.0.22 (Homebrew), PyNaCl built from source (`Makefile:8-11`). Session check: `B + T` rejected for T of order 2, 4 and 8.
- Teammates must use `make setup`. Otherwise the import fails, which is closed.
- The run manifest records `libsodium` (`results/20261129-1310-e6b0d11/manifest.json` → `env.libsodium`).

### F14 (info): not constant time

- `ch-dl` uses Python `pow`; both ch modes compute `s = k − e·x` with Python ints (`chameleon/base.py:37-41`, `dl.py:28-33`).
- Timing side channels are out of scope (`docs/SPEC.md:58`).
- The report should not claim constant-time behaviour.

### F15 (info): `ch-dl` and `ch-ec` are at different security levels

- MODP-2048 is commonly rated at about 112-bit security and edwards25519 at about 128-bit.
- The 112/128 figures are recalled from NIST SP 800-57 Part 1 and were **not re-checked in this session (UNVERIFIED pointer)**. The literature agent should confirm before any use.
- E3 comparisons of `ch-dl` vs `ch-ec` are therefore not at equal security.
- Group parameters: `dl.py:11-25`; `ec.py:12`.

### F16 (info): cost amplification by valid-chain holders in `ch-dl`

- Anyone holding a valid `ch-dl` chain can make the broker spend about 78 ms (depth 0) to 385 ms (depth 4) per request by sending bad PoPs. D10 runs after D9 (`decide.py:116-120`).
- E3 medians: `results/20261129-1310-e6b0d11/tables/e3.csv`.
- Callers without a valid chain stop at D8 (Ed25519 root, under 0.3 ms).
- DoS is out of scope (`docs/SPEC.md:59`).

### F17 (info): encoding, domain separation and canonicality, verified OK

- **Strict decoder.**
  - Requires `enc(dec(x)) == x`.
  - Rejects tags (built-ins overridden before decode), floats, bools, undefined, duplicate keys, indefinite lengths, trailing bytes, depth > 16, ints beyond 63 bits and non-text keys.
  - Pointers: `encoding.py:23-59`; `test_encoding.py:28-45`.
- **Tags.** The ten tags are mutually prefix-free (session check). `H_q` length-prefixes every input. The deliberate int/bytes equivalence is safe because every position has a fixed type (`encoding.py:62-70`; `test_encoding.py:48-52`).
- **Canonical key encodings** are required for unique anchors:
  - `ec.valid_pk` requires the canonical 32-byte encoding;
  - `dl.valid_pk` requires exactly 256 bytes.

### F18 (nice): test gaps

1. No test for replay across a broker or adapter restart (F1). It would fail today. Add it only together with the F1 fix.
2. No regression test documenting the library behaviour in F9, i.e. that the identity-key universal signature verifies in `cryptography` and is stopped only by `valid_pk`. Optional; it explains why the check exists.
3. No test for clock step-back (F2). Optional.
4. Existing coverage is good:
   - AdM correctness and tamper: `test_chameleon.py`;
   - chain tamper, non-holder, swap and truncation: `test_chains.py`;
   - independent vectors: `test_vectors.py`;
   - D1–D11 order: `test_broker.py:98-117`;
   - conformance A5–A11 × modes;
   - P1–P5.

### F19 (info): revocation snapshot authentication

- **Verified.**
  - Ed25519 under the pinned issuer key with its own tag.
  - Strictly increasing `seq`; `|as_of − t| ≤ skew`.
  - Age measured from `as_of`.
  - A missing or stale view is a deny.
  - Pointers: `broker/revocation.py:15-42`; `decide.py:88-93`; `test_broker.py:120-131,312-335`.
- **Notes.**
  - The snapshot is not bound to a broker id. That is fine for global revocation.
  - The full set only grows within a run.
  - Replay uses `fresh_view` (`eval/harness.py:49-50`), so snapshot transport is exercised only by E5 and tests.

### F20 (info): chosen-key and rogue-key

- There is no key aggregation, so classic rogue-key attacks do not apply.
- Invalid and small-order keys are rejected in all three asymmetric modes (`test_chains.py:107-111`).
- Anchors are hash-derived, so a minter cannot pre-open a child's anchor (`docs/SPEC.md:315-321`).
- There is no proof of possession at issuance. A grant can name a key whose holder never asked for it, which gives authority to nobody else.
- `alg` is fixed inside the signed root, so ed25519 and ch-ec (same curve, both 64-byte auth) cannot be confused (`gen_crafted.py:355-358`: `alg-swapped` gives `E_SIG_ROOT`).
