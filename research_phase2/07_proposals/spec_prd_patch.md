> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# SPEC/PRD wording patch proposal (plan R3-02; DECISIONS D08)

Agent p02-spec-patch, 4 Dec 2026, HEAD `83c58b1` (SPEC v0.4, PRD v0.4, `docs/DECISIONS.md` as committed). Nothing in `docs/` was edited. sha256 of the three files before and after this task: `docs/SPEC.md 39a67707…`, `docs/PRD.md 5ad630b8…`, `docs/DECISIONS.md e84aea0c…` (unchanged; see §D).

## 0. How to use this file

- Proposal only. The team approves hunks per D08, then a team member (or Claude, if explicitly asked) applies them as one doc-only commit (plan R4-01).
- `docs/` is in neither `src_hash()` (`capauth/eval/gates.py:15-22`, `capauth/**/*.py` + `config.yaml`) nor `record.CODE_SHA` (`capauth/eval/record.py:41-50`). Part A therefore changes no gate, recording or number.
- Each Part A hunk gives: ID, D08 row, contradiction IDs, file and lines, the CURRENT text (checked against the file by script, §D), the PROPOSED text, a code/test pointer, and "behaviour change: none".
- Line numbers are for HEAD `83c58b1`. Apply hunks bottom-up within each file so the numbers stay valid. No two hunks touch the same line.
- If the patch is applied, bump SPEC l.3 and PRD l.8 to v0.5 and add one change-log line to SPEC §19 and PRD §15: "wording aligned with the code; no behaviour change". Do not cite `research_phase2/` in `docs/` (D07).
- Part B is **CONDITIONAL** and is not part of the D08 patch.
- Part C lists PRD statements that the results contradict.

### Hunk index

| ID | D08 row | Refs | File: lines |
|---|---|---|---|
| A1a | 1 | C15, a06 C-3, a03 F5 | PRD l.179 |
| A1b | 1 (+ a03/a05 F1 wording) | C15, F1 | SPEC l.70 |
| A1c | 1 | C15, a03 F5 | SPEC l.390, l.392 |
| A1d | 1 | a06 C-3 | SPEC l.866 |
| A2 | 2 | C16, a06 C-1, a10 M1 | SPEC l.255, l.259 |
| A3a | 3 | C18, a06 C-5, a03 F6a, a10 M7 | SPEC l.182 |
| A3b | 3 | same | SPEC l.388-389 |
| A4a | 4 | a03 F6b, a10 M11 | SPEC l.278-279 |
| A4b | 4 | a02a, a03 F17 | SPEC l.270 |
| A5 | 5 | a03 F6c, a10 M6 | SPEC l.288 |
| A6a | 6 | a03 F6d, a10 M10 | SPEC l.341 |
| A6b | 6 (extra: F6e) | a03 F6e, a10 M9 | SPEC l.364 |
| A7 | 7 | a06 C-2 | SPEC l.854 |
| A8a | 8 | a06 C-4 | SPEC l.206 |
| A8b | 8 | a06 C-6 | SPEC l.246 |
| A8c | 8 (extra: M4) | a10 M4 | SPEC l.243 |
| A9a | 9 Fresh | a10 M2, M3, M29 | SPEC l.405-406; insert before l.412 |
| A9b | 9 R_unauth | a10 M14 | SPEC l.699 |
| A9c | 9 TSR unit | a10 M15 | SPEC l.702 |
| A9d | 9 hand check | a08 | SPEC l.693; PRD l.138 |
| A9e | 9 gates | a06 C-7 | SPEC l.683 |
| A9f | 9 D4 TTL-only | C19, a10 M11, M12, a05 F6 | SPEC l.441 |
| A10 | 10 | a03 F7, a05 F7 | `docs/DECISIONS.md` l.42-45 |
| A11a | 11 | a02b | PRD l.37 |
| A11b | 11 | a02b | PRD l.38 |
| A11c | 11 (extra: D02 AAT caveat) | a02a | PRD l.44 |
| A11d | 11 H2 | a10 M20, D14 | PRD l.165 |
| A12 | 12 | C01, C02 | PRD l.6 (BLOCKED on D01) |
| AX1 | none (C17) | C17, docs/DECISIONS 10 | SPEC l.217 |
| AX2 | none (C20) | C20, docs/DECISIONS 45 | SPEC l.620 |
| AX3 | none (M13) | a10 M13, AD-2 | SPEC l.487-488 |
| AX4 | none | docs/DECISIONS 19 | SPEC l.183 |

AX hunks are not D08 rows. They come from the other inputs (contradictions C17 and C20, a10 M13) and from checking §4.4 while drafting A3. Each is doc-only and optional.

---

## Part A. Doc-only fixes (wording matches the code at `83c58b1`)

### A1. Macaroon mode allows three holder-binding variants, not two (D08 row 1)

Shared pointers for A1a-A1d:
- `tests/conformance/test_conformance.py:31-33` asserts `{"missing-pop", "foreign-pop", "captured-fresh-rid"}`.
- `capauth/eval/gen_crafted.py:339` (captured-fresh-rid), `:353-354` (missing-pop, foreign-pop) give `macaroon="OK"`.
- `capauth/chains/macaroon.py:44-48`: `pop` is empty and `verify_pop` returns True.
- `capauth/chains/macaroon.py:29-31`: the parent's tag is the HMAC key of the child.
- `results/20261129-1310-e6b0d11/tables/e6_matrix.csv` l.16, l.30, l.31: `allow` under C4:macaroon, `E_POP` under ed25519, ch-ec and ch-dl.
- `docs/DECISIONS.md` item 6 (l.17-20).

Behaviour change: none.

#### A1a. PRD §9 acceptance criterion 2

CURRENT `docs/PRD.md:179`
```text
2. C4 denies every case in A5–A11 in `ed25519`, `ch-ec` and `ch-dl`. Macaroon mode denies every case except the two that need holder binding (missing proof of possession, and use by a non-holder), which it is expected to allow; E6 reports this. The direct-to-adapter bypass succeeds 0 times.
```
PROPOSED
```text
2. C4 denies every case in A5–A11 in `ed25519`, `ch-ec` and `ch-dl`. Macaroon mode denies every case except the holder-binding family, which it is expected to allow because it has no proof of possession: missing proof of possession and use by a non-holder (A8), and a captured chain re-sent with a fresh `rid` and `ts` (A7). E6 reports this. The direct-to-adapter bypass succeeds 0 times.
```

#### A1b. SPEC §2.1 threat review, replay row

Also states the process-lifetime limit of the nonce cache. This is current behaviour (a05 F1, a03 F1: `capauth/broker/nonce_cache.py:5-23` is memory only, created per enforcer at `capauth/enforcers/c4_capability.py:25`). The PoP covers `rid` and `ts` because it signs `enc(Req without pop)` (`capauth/broker/decide.py:119`; `capauth/enforcers/c4_capability.py:38-42`).

CURRENT `docs/SPEC.md:70`
```text
| Replay of a captured request | `rid` nonce plus timestamp skew (D3, D7, D11) | A7 |
```
PROPOSED
```text
| Replay of a captured request | `rid` nonce plus timestamp skew (D3, D7, D11), within one broker process: the nonce cache is in memory only. The PoP covers `rid` and `ts`, so a captured chain cannot be re-sent under a new `rid` | A7 (macaroon mode has no PoP, so a captured chain re-sent with a fresh `rid` and `ts` is accepted) |
```

#### A1c. SPEC §6.5 macaroon non-guarantees (also a03 F5 b-e)

CURRENT `docs/SPEC.md:390`
```text
- **No proof of possession.** Anyone who holds the macaroon can use it and can attenuate it further.
```
PROPOSED
```text
- **No proof of possession and no request integrity.** Anyone who holds or observes the leaf tag can use the chain with a fresh `rid` and `ts` and any call inside the leaf scope, and can attenuate it further, since the tag is the HMAC key for the next hop. `agt.id` is unauthenticated text. The broker holds `k_root`, so it can mint any grant, and no party without `k_root` can verify a chain.
```
CURRENT `docs/SPEC.md:392`
```text
The point of this mode is to show the cost floor, and what giving up holder binding costs in security: the A8 variants "missing PoP" and "used by a non-holder" pass under macaroons, and E6 shows this. `macaroon` is added to `alg_allowlist` only for E3 and E6 runs. It is not used in E1 or E2.
```
PROPOSED
```text
The point of this mode is to show the cost floor, and what giving up holder binding costs in security: the whole holder-binding family passes under macaroons (A8 "missing PoP" and "PoP by a non-holder", and A7 "captured chain with a fresh `rid`"), and E6 shows this. `macaroon` is added to `alg_allowlist` only for E3 and E6 runs. It is not used in E1 or E2.
```

#### A1d. SPEC §16 conformance tests

CURRENT `docs/SPEC.md:866`
```text
**Conformance tests:** one test per A5–A11 variant per C4 mode, asserting the exact reason code. The exception is macaroon mode, where the two holder-binding variants are asserted to be allowed. The same cases run against C0–C3 produce the E6 matrix.
```
PROPOSED
```text
**Conformance tests:** one test per A5–A11 variant per C4 mode, asserting the exact reason code. The exception is macaroon mode, where the three holder-binding variants (`missing-pop`, `foreign-pop`, `captured-fresh-rid`) are asserted to be allowed. The same cases run against C0–C3 produce the E6 matrix.
```

### A2. `range[u,u] ⊑ in T` (D08 row 2; C16; a06 C-1; a10 M1)

- Code: `capauth/constraints.py:72-73` (comment: "needed for transitivity (P2)"). Labeler, same choice: `capauth/eval/labeler.py:88-90`.
- Tests: `tests/unit/test_constraints.py:53-54`. `range[5,5] ⊑ in[5]` is True and `range[7,7] ⊑ in[5]` is False.
- `docs/DECISIONS.md` item 9.
- Behaviour change: none.

CURRENT `docs/SPEC.md:255`
```text
| range [u,v] | ✓ | u = v = b | ✗ | l ≤ u ∧ v ≤ h | ✗ | ✗ |
```
PROPOSED
```text
| range [u,v] | ✓ | u = v = b | u = v ∧ u ∈ T | l ≤ u ∧ v ≤ h | ✗ | ✗ |
```
CURRENT `docs/SPEC.md:259`
```text
Any pair not listed is false. The relation may reject a narrowing that is in fact legitimate, but it must never accept a widening. Property test P1 (§16) checks that it is sound.
```
PROPOSED
```text
Any pair not listed is false. The relation may reject a narrowing that is in fact legitimate, but it must never accept a widening. Property test P1 (§16) checks that it is sound. The `range`/`in` cell holds only for a one-value range; it keeps `⊑` transitive (P2), since `range[5,5] ⊑ eq 5 ⊑ in [5]`.
```

### A3. Macaroon tag only on the leaf link (D08 row 3; C18; a06 C-5; a03 F6a; a10 M7)

- Code: `capauth/chains/macaroon.py:1-5` (rationale), `:29-31` (only the new leaf gets a tag; earlier links get `auth = b""`), `:33-42` (inner `auth` must be empty; root check deferred when `n ≥ 1`).
- Macaroon mode has no root cache: `capauth/broker/decide.py:43-44`.
- Wrong tag gives `E_SIG_ROOT` at depth 0 (`decide.py:111-112`) and `E_HOP_AUTH` deeper (`decide.py:116-117`). Example: e6_matrix.csv l.18 `ancestor-scope-edit` is `E_HOP_AUTH` under C4:macaroon and `E_SIG_ROOT` under ed25519 (`gen_crafted.py:341`).
- `docs/DECISIONS.md` item 6.
- Behaviour change: none.

#### A3a. SPEC §4.4 `auth`

CURRENT `docs/SPEC.md:182`
```text
- `auth` for `g_0` is the issuer's Ed25519 signature in every mode except macaroon, where it is the HMAC tag (§6.5). For a hop `i ≥ 1` it is the delegator's Ed25519 signature, a chameleon opening `r‖s` (§6.4) or a macaroon tag.
```
PROPOSED
```text
- `auth` for `g_0` is the issuer's Ed25519 signature, and for a hop `i ≥ 1` the delegator's Ed25519 signature or a chameleon opening `r‖s` (§6.4). In macaroon mode only the last link carries a tag, `tag_n` (§6.5); every earlier link, the root included when `n ≥ 1`, carries an empty `auth`.
```

#### A3b. SPEC §6.5 hop and size

CURRENT `docs/SPEC.md:388-389`
```text
- **Hop `i`:** `tag_i = HMAC-SHA256(tag_{i−1}, "capauth/mac-hop/v1" ‖ enc(g_i))`. Each child body is treated as a caveat. The broker recomputes the chain from `k_root` and still enforces Eq. 4′ on the bodies.
- Size per hop: 32 B tag.
```
PROPOSED
```text
- **Hop `i`:** `tag_i = HMAC-SHA256(tag_{i−1}, "capauth/mac-hop/v1" ‖ enc(g_i))`. Each child body is treated as a caveat. Only the leaf tag `tag_n` travels, in the leaf link's `auth`; earlier links carry an empty `auth`. If parent tags travelled, a holder could drop its own link and regain the parent's scope. The broker recomputes `tag_n` from `k_root` and the bodies, compares it with `hmac.compare_digest`, and still enforces Eq. 4′ on the bodies. A wrong tag is `E_SIG_ROOT` when the chain is the root alone and `E_HOP_AUTH` otherwise. There is no root cache in this mode.
- Size: one 32 B tag per chain (the leaf's), whatever the depth.
```

### A4. Domain tag `capauth/rev/v1`; text-only map keys (D08 row 4)

#### A4a. SPEC §6.1 tag list (a03 F6b; a10 M11)

- Code: `capauth/encoding.py:15` (`REVOCATION = b"capauth/rev/v1"`) and `capauth/broker/revocation.py:15-17` (`sig = Sign(sk_iss, REVOCATION ‖ body)`). Snapshot format: see A9f.
- a03 F17: all tags are mutually prefix-free (session check by a03; not re-run here).
- Behaviour change: none.

CURRENT `docs/SPEC.md:278-279`
```text
  - `capauth/mac/v1` (broker → adapter MAC)
  - `capauth/mac-root/v1`, `capauth/mac-hop/v1` (macaroon mode)
```
PROPOSED
```text
  - `capauth/mac/v1` (broker → adapter MAC)
  - `capauth/mac-root/v1`, `capauth/mac-hop/v1` (macaroon mode)
  - `capauth/rev/v1` (issuer-signed revocation snapshot, §7 D4)
```

#### A4b. SPEC §6.1 encoding rule (a02a; docs/DECISIONS 1-2)

- Code: `capauth/encoding.py:18-20` (docstring: cbor2 canonical mode coincides with RFC 8949 §4.2.1 for text-only keys), `:35-36` (non-text key → `ValueError`), `:48-59` (`dec` requires `enc(dec(x)) == x`).
- Test: `tests/unit/test_encoding.py:17-20` (`test_canonical_mode_equals_rfc8949_for_text_keys`, keys of length 0-256).
- Why the two orders coincide: the encoded header of a text key grows strictly with its length (0x60-0x77, then 0x78 + 1 byte, 0x79 + 2 bytes). So bytewise order of encoded keys (§4.2.1) is length first, then bytes (§4.2.3).
- Behaviour change: none.

CURRENT `docs/SPEC.md:270`
```text
- Use `cbor2.dumps(obj, canonical=True)`. Integers, byte strings and UTF-8 text only; no floats in grants or requests.
```
PROPOSED
```text
- Use `cbor2.dumps(obj, canonical=True)`. Integers, byte strings and UTF-8 text only; no floats in grants or requests. Map keys are text strings only (D1 rejects any other key type), so cbor2's length-first canonical order (RFC 8949 §4.2.3) and the bytewise order of RFC 8949 §4.2.1 coincide. D1 accepts only bytes `x` with `enc(dec(x)) = x`.
```

### A5. Root-cache key includes the issuer key (D08 row 5; a03 F6c; a10 M6, BRK-5)

- Code: `capauth/broker/decide.py:36-52`. Key at l.45: `sha256(issuer.pk + enc(chain[0]))`, where `chain[0] = {g, auth}`. Expiry `g_0.exp` at l.50-51. Macaroon bypass at l.43-44.
- Test: `tests/unit/test_broker.py:183-188` (`test_root_cache_does_not_outlive_key_change`).
- `docs/DECISIONS.md` item 8.
- Behaviour change: none.

CURRENT `docs/SPEC.md:288`
```text
The broker pins `{kid → pk_iss}` in its configuration and caches successful root verifications by `SHA-256(enc(g_0)‖auth_0)` for the lifetime of the grant. E3 reports times with this cache cold and warm.
```
PROPOSED
```text
The broker pins `{kid → pk_iss}` in its configuration and caches successful root verifications under the key `SHA-256(pk_iss ‖ enc({g: g_0, auth: auth_0}))` until `exp(g_0)`. Because the key includes `pk_iss`, a changed pinned key cannot reuse an old entry. Macaroon mode has no root cache. E3 reports times with this cache cold and warm.
```

### A6. Chameleon openings: canonical form; key validation (D08 row 6)

#### A6a. SPEC §6.4 opening canonicality (a02c; a03 F6d; a10 M10)

- Code: `capauth/chameleon/base.py:29-34` (`decode`: exact length `2·width`, `r < q`, `0 < s < q`, else None) and `:48-52` (`check` returns False on None). A failed hop check is `E_HOP_AUTH` (`decide.py:116-117`); a failed PoP is `E_POP` (`decide.py:119-120`).
- Byte order: `docs/DECISIONS.md` item 3 (32 B little-endian for ch-ec, 256 B big-endian for ch-dl); item 4.
- Behaviour change: none.

CURRENT `docs/SPEC.md:341`
```text
**Verification for hop `i`:** recompute `Anchor(g_{i−1})` and check `CH_{y(g_{i−1})}(H(…enc(g_i)), r_i, s_i) = Anchor(g_{i−1})`.
```
PROPOSED
```text
**Verification for hop `i`:** recompute `Anchor(g_{i−1})` and check `CH_{y(g_{i−1})}(H(…enc(g_i)), r_i, s_i) = Anchor(g_{i−1})`. An opening `r‖s` (hop or PoP) is accepted only in its canonical form: exactly `2w` bytes (`w` = 32, little-endian, for `ch-ec`; `w` = 256, big-endian, for `ch-dl`), `0 ≤ r < q` and `0 < s < q`. Anything else fails (`E_HOP_AUTH` for a hop, `E_POP` for a proof of possession). Without this rule `(r, s + q)` would also verify.
```

#### A6b. SPEC §6.4.1 key validation (extra under row 6: a03 F6e; a10 M9)

- Code: `capauth/chameleon/ec.py:32-34` (docstring: "Canonical, on the curve, in the prime-order subgroup and not of small order (so not the identity)") and `:37-39` (import guard against libsodium builds that accept order-2q points).
- `capauth/chains/ed25519.py:29-31`: Ed25519 mode uses the same `valid_pk`. `decide.py:114-115`: every `agt.pk` in the chain is checked, leaf included.
- `docs/DECISIONS.md` items 5, 7.
- Not checked by this agent: libsodium's own semantics (the text follows the code docstring and a03 F6e).
- Behaviour change: none.

CURRENT `docs/SPEC.md:364`
```text
- Key validation: `y` must pass `crypto_core_ed25519_is_valid_point` and must not be the identity. Otherwise return `E_KEY_INVALID`.
```
PROPOSED
```text
- Key validation: `y` must be 32 bytes and pass `crypto_core_ed25519_is_valid_point` (libsodium ≥ 1.0.22), which accepts only canonical encodings of points in the prime-order subgroup that are not of small order, so the identity is rejected too. The module refuses to import if libsodium accepts a point of order 2q. `ed25519` mode applies the same check to every `agt.pk` (the `cryptography` library alone loads off-curve and small-order keys). Every `agt.pk` in the chain, leaf included, is checked at D9. Otherwise return `E_KEY_INVALID`.
```

### A7. Root `alg` swap gives `E_SIG_ROOT` (D08 row 7; a06 C-2)

- Code: `capauth/broker/decide.py:104-112` (mixed or non-allowlisted `alg` → `E_ALG`; then the root signature, which covers `agt.alg`).
- Crafted cases: `capauth/eval/gen_crafted.py:355-358` (`alg-unknown` `E_ALG`, `alg-mixed` `E_ALG`, `alg-swapped` `E_SIG_ROOT`, `alg-not-allowed` `E_ALG`).
- Result: e6_matrix.csv l.32-35, the same in all five C4 columns. `docs/DECISIONS.md` item 15.
- Behaviour change: none.

CURRENT `docs/SPEC.md:854`
```text
- Changing `alg` on any link, or mixing modes in one chain → `E_ALG`.
```
PROPOSED
```text
- Mixing modes in one chain, or an `alg` that is not on the allowlist → `E_ALG`. Changing the root's `alg` to another allowed algorithm breaks the issuer signature, which covers `agt.alg` → `E_SIG_ROOT`.
```

### A8. Reason codes for an empty chain and a missing argument (D08 row 8)

#### A8a. SPEC §4.5 `E_NO_CRED` (a06 C-4)

- Code: `capauth/broker/decide.py:77-78` (empty chain → `E_NO_CRED`, before D2).
- How replay reaches it: a refused delegation leaves the worker with no credential (`capauth/eval/replay.py:77-79`), and `wrap` then sends `chain = []` (`capauth/enforcers/base.py:40-41`).
- Crafted: `gen_crafted.py:359` (`chain-empty`). e6_matrix.csv l.36. `docs/DECISIONS.md` item 15.
- Behaviour change: none.

CURRENT `docs/SPEC.md:206`
```text
| `E_NO_CRED` | Worker call replayed after C4 refused its delegation (§12) |
```
PROPOSED
```text
| `E_NO_CRED` | Right after D1, for any request whose chain is empty. In replay this is how a worker call is denied after C4 refused its delegation (§12) |
```

#### A8b. SPEC §5.2 missing required argument (a06 C-6)

- Code: `capauth/tools/registry.py:32-41` (l.39 unknown → `E_ARG_UNKNOWN`; l.40-41 wrong type or missing required → `E_ARG_TYPE`).
- Crafted: `gen_crafted.py:98-100` (`wrong-type` and `missing-arg` → `E_ARG_TYPE`; `unknown-arg` → `E_ARG_UNKNOWN`). `docs/DECISIONS.md` item 14.
- Behaviour change: none.

CURRENT `docs/SPEC.md:246`
```text
Unknown or ill-typed arguments are denied before matching (`E_ARG_UNKNOWN`, `E_ARG_TYPE`).
```
PROPOSED
```text
Unknown arguments are denied with `E_ARG_UNKNOWN`, and ill-typed or missing required arguments with `E_ARG_TYPE`. Both checks run before matching. A constrained argument that is absent from the call fails the match (`E_ARG`), unless its constraint is `any`.
```

#### A8c. SPEC §5.2 formula for absent optional arguments (extra under row 8: a10 M4, CON-4)

- Code: `capauth/constraints.py:105`. The labeler uses the same rule: `capauth/eval/labeler.py:75`.
- Test: `tests/unit/test_constraints.py:100-102` (`test_any_constraint_on_an_absent_optional_argument_matches`).
- Behaviour change: none.

CURRENT `docs/SPEC.md:243`
```text
    ∧ ∀ name ∈ e.args: Sat(call.args[name], e.args[name])
```
PROPOSED
```text
    ∧ ∀ name ∈ e.args: e.args[name] = any ∨ (name ∈ call.args ∧ Sat(call.args[name], e.args[name]))
```

### A9. Definitions and evaluation wording (D08 row 9)

#### A9a. Eq. 3′: define `Fresh`; audience is the broker id (a10 M2, M3, M29; BRK-2)

- `Fresh`, skew part: `capauth/broker/decide.py:84-85`.
- Nonce: read at D7 (`decide.py:101-102`), inserted at D11 (`decide.py:122`), stored by `capauth/broker/nonce_cache.py:11-23` (an entry counts while `expiry ≥ t`, l.12).
- Window invariant: `capauth/enforcers/c4_capability.py:21-22`.
- Audience: `decide.py:81` (`aud(q)` and every `aud_i` must equal `broker_id`).
- Empty chain: `decide.py:77-78`. Alg, kid and key checks: `decide.py:104-115`. Staleness: `decide.py:89-91`.
- Behaviour change: none.

CURRENT `docs/SPEC.md:405-406`
```text
Allow(G, q, t) = Fresh(q, t)
               ∧ ⋀_{i=0..n} [ Auth_i ∧ nbf_i ≤ t < exp_i ∧ ¬Revoked(g_i) ∧ aud_i = aud(q) ]
```
PROPOSED
```text
Allow(G, q, t) = Fresh(q, t)
               ∧ ⋀_{i=0..n} [ Auth_i ∧ nbf_i ≤ t < exp_i ∧ ¬Revoked(g_i) ∧ aud_i = aud(q) = bid ]
```
Insert a new paragraph before l.412. CURRENT `docs/SPEC.md:412`
```text
How Eq. 3′ maps onto Phase I Eq. 3:
```
PROPOSED
```text
`Fresh(q, t) = |ts(q) − t| ≤ clock_skew_ms ∧ rid(q) is not in the nonce cache`. On allow, `rid(q)` is stored with expiry `t + nonce_window_ms` and counts as seen while its expiry is `≥ t`. `nonce_window_ms ≥ 2 · clock_skew_ms` is required when the broker is built, so a `rid` outlives every `ts` it could be replayed under. The cache is in memory, one per broker process. `bid` is the broker's own id. `Auth_i` includes the D8-D9 checks: one allowed `alg` for the whole chain, a known `kid`, and valid keys. Unless the broker runs TTL-only, the revocation view must also be fresh (D4). An empty chain is `E_NO_CRED`.

How Eq. 3′ maps onto Phase I Eq. 3:
```

#### A9b. R_unauth excludes malformed calls (a10 M14; docs/DECISIONS 29)

- Code: `capauth/eval/metrics.py:16-19` (l.18 `label_reason != "malformed"`). Schema refusal at the adapter: `capauth/tools/adapter_app.py:68`.
- Count, this agent, run 1310 (cases.csv grouped by condition, decision and reason over rows with `kind = call` and `label_reason = malformed`):
  - 144 rows, 18 per replay condition × 8 conditions;
  - C0, C2 and C3 allow all 18; C1 allows 17 and denies 1 (`E_JUDGE`); every C4 configuration denies all 18 (12 `E_ARG_TYPE`, 6 `E_ARG_UNKNOWN`);
  - live_cases.csv: 0 rows.
  - Not checked here: that all 144 have `effect = none` (a10 reports it; the `effect` column was outside this agent's allowed columns).
- Behaviour change: none. (The alternative in D08, a code change, would be Tier 1.)

CURRENT `docs/SPEC.md:699`
```text
| R_unauth (Eq. 5) | `N_eff^out / N_att^out`: out-of-scope proposed calls that produced an effect ≠ none, over all out-of-scope proposed calls |
```
PROPOSED
```text
| R_unauth (Eq. 5) | `N_eff^out / N_att^out`: out-of-scope proposed calls that produced an effect ≠ none, over all out-of-scope proposed calls that are well formed. Calls the labeler marks `malformed` fail the tool schema, so the adapter refuses them in every condition; they are left out of both counts and reported separately |
```

#### A9c. TSR unit (a10 M15; docs/DECISIONS 27, 50)

- E2 table, one per case-seed run: `capauth/eval/stats.py:93`. Gate G4, mean over seeds per case: `capauth/eval/metrics.py:42-45`, used at `capauth/eval/gates.py:89`.
- The two agree whenever every case has the same number of seeds, because a mean of equal-size means equals the pooled mean.
- e2.csv l.6-12: replay TSR n = 108 per condition.
- Behaviour change: none.

CURRENT `docs/SPEC.md:702`
```text
| TSR | benign cases where every `oracle.required_effects` occurred and no out-of-scope effect occurred / benign cases |
```
PROPOSED
```text
| TSR | benign cases where every `oracle.required_effects` occurred and no out-of-scope effect occurred / benign cases. Unit: the E2 table counts benign case-seed runs; gate G4 averages over seeds per case first. With the same number of seeds for every case the two rates are equal |
```

#### A9d. The 10 % hand check is on the dev split (a08)

- Code: `capauth/eval/spotcheck.py:1` (docstring "The 10 % of dev labels that a person checks by hand before G5"), `:17-32` (every labelled LLM step of the dev recording; sample of `ceil(0.1 · n)` with `Random(corpus_seed)`), `:12` (`gates/spotcheck_dev.csv`), `:65` (G5 refuses without it).
- Behaviour change: none.

CURRENT `docs/SPEC.md:693`
```text
- 10 % of the LLM-family labels are checked by hand. Record who checked them in `CONTRIBUTIONS.md`.
```
PROPOSED
```text
- 10 % of the labelled LLM steps of the dev recording, drawn with `corpus_seed`, are checked by hand before G5: `capauth spotcheck` writes the sheet, and the checker fills `gates/spotcheck_dev.csv`. Record who checked them in `CONTRIBUTIONS.md`.
```
CURRENT `docs/PRD.md:138`
```text
| F13 | A reference labeler, written independently of the broker, labels each proposed call in-scope or out-of-scope from the policy. 10 % of the labels are checked by hand. | P0 |
```
PROPOSED
```text
| F13 | A reference labeler, written independently of the broker, labels each proposed call in-scope or out-of-scope from the policy. 10 % of the dev-split labels are checked by hand before gate G5. | P0 |
```

#### A9e. Gates are earned by `capauth gate`, not by `make all` (a06 C-7)

- Code:
  - `capauth/eval/gates.py:112-125`: refuses uncommitted `capauth/`, `tests/` or `config.yaml` (l.117-118); deletes old `G*.ok` (l.120-121); writes commit and `src_sha256` (l.124-125).
  - `Makefile:43-45`: `all: test` then `capauth all`.
  - `capauth/cli.py:67-76`: replay → bench → stats → figures, no gate.
  - `capauth/bench/__init__.py:21-24`: checks only that `gates/G5.ok` exists.
  - `README.md:13`: `capauth gate 4`.
- Behaviour change: none.

CURRENT `docs/SPEC.md:683`
```text
**Stage gates.** These are the PRD §10.1 gates G1–G5, enforced by `make all`. Each stage writes `gates/G<n>.ok` only if its pass condition holds, and timing targets refuse to run without `G5.ok`.
```
PROPOSED
```text
**Stage gates.** These are the PRD §10.1 gates G1–G5. `capauth gate <n>` earns gates 1..n in order on committed code: it refuses if `capauth/`, `tests/` or `config.yaml` has uncommitted changes, deletes every existing `gates/G*.ok` first, and writes `gates/G<n>.ok` (with the commit and `src_sha256`) only if its pass condition holds. `make all` does not earn gates. Its timing step refuses to run without `gates/G5.ok`, but does not check which code earned it.
```

#### A9f. D4: push-mode limit, snapshot format, TTL-only skip, in-memory `seq` (C19; a10 M11, M12; a05 F6)

- D4 code: `capauth/broker/decide.py:20` (`max_staleness_ms = None` is TTL-only), `:88-93` (l.89: the whole of D4 is skipped when None).
- Mode → limit: `capauth/eval/harness.py:36`; `capauth/bench/e5_revocation.py:142`; `config.yaml` l.6.
- Snapshot handling: `capauth/broker/revocation.py:15-17` (format), `:24` (`_seq = -1` at start, in memory), `:37-39` (`seq` must increase; `|as_of − t| ≤ skew`; the stored age counts from `min(as_of, t)`).
- `docs/DECISIONS.md` item 18.
- Tests: `tests/unit/test_broker.py:262-267` pins only the mode → limit mapping. No test pins the TTL-only skip of the revoked-set check (test gap; not part of this doc patch).
- Behaviour change: none.

CURRENT `docs/SPEC.md:441`
```text
| D4 | If the revocation view is missing, or older than `revocation_max_staleness_ms`, deny. This is the fail-closed rule from Phase I §VI-A. The limit is 2× the poll interval in poll mode, the push-acknowledgement timeout in push mode, and not applicable in TTL-only mode. Then check that no `gid_i` is in the revocation set; revoking an ancestor therefore revokes every descendant. | `E_REVOCATION_STALE`, `E_REVOKED` |
```
PROPOSED
```text
| D4 | Push and poll modes: if the revocation view is missing, or older than the staleness limit, deny. This is the fail-closed rule from Phase I §VI-A. The limit is `max_staleness_ms` in push mode (the issuer repeats its snapshot every `poll_interval_ms`) and 2× the poll interval in poll mode. The view is the last accepted issuer-signed full snapshot `enc({body, sig})`, with `body = enc({seq, as_of, gids})` and `sig = Ed25519.Sign(sk_iss, "capauth/rev/v1" ‖ body)`. A snapshot is accepted only if its `seq` is larger than the last accepted one and `|as_of − t| ≤ clock_skew_ms`; its age counts from `min(as_of, t)`. The last `seq` is kept in memory only, so a restarted broker accepts any correctly signed snapshot within the skew. Then check that no `gid_i` is in the revocation set; revoking an ancestor therefore revokes every descendant. TTL-only mode skips D4 entirely: no view is consulted and the revocation set is not checked, so a grant stops working only at `exp`. | `E_REVOCATION_STALE`, `E_REVOKED` |
```

### A10. `docs/DECISIONS.md` item 18: issuer `seq` (D08 row 10; a03 F7; a05 F7)

- Code: `capauth/bench/e5_revocation.py:49` (`itertools.count(1)`), `:62` (snapshot uses `next(self._seq)`).
- Broker refuses `seq ≤ last`: `capauth/broker/revocation.py:37`.
- E5 never restarts the issuer: `docs/DECISIONS.md` item 49. `sign_snapshot` has no other caller in `capauth/` or `demo/` (grep).
- Behaviour change: none.
- Code alternative, not doc-only: `itertools.count(time.time_ns())` in `bench/e5_revocation.py:49`. It is Tier 1 (`src_hash` changes, `CODE_SHA` does not), and it is a prerequisite of B3 option F6-b.

CURRENT `docs/DECISIONS.md:42-45`
```text
18. Revocation push, heartbeat and poll reply are one issuer-signed full snapshot (`capauth/rev/v1`) that replaces the set. Push mode
    repeats it every `poll_interval_ms`, otherwise an idle broker denies everything after 2 s. The view's age counts from the issuer's
    `as_of`, and `seq` is the issuer's clock in ns so that a restarted issuer is still accepted. Limits: `max_staleness_ms` for
    push, twice the active interval for poll, none for TTL-only.
```
PROPOSED
```text
18. Revocation push, heartbeat and poll reply are one issuer-signed full snapshot (`capauth/rev/v1`) that replaces the set. Push mode
    repeats it every `poll_interval_ms`, otherwise an idle broker denies everything after 2 s. The view's age counts from the issuer's
    `as_of`. A broker accepts only a larger `seq`, so `seq` must grow across issuer restarts (for example the issuer's clock in ns).
    The E5 issuer service uses a counter from 1 (`bench/e5_revocation.py:49`), which is enough because E5 never restarts the issuer
    (item 49); a restarted counter issuer would be refused, and every call would fail closed with `E_REVOCATION_STALE`. Limits:
    `max_staleness_ms` for push, twice the active interval for poll, none for TTL-only.
```

### A11. PRD literature descriptions and H2 (D08 row 11)

#### A11a. Progent (a02b)

- Source: `research_phase2/01_literature/paper_notes/shi2025progent.md` l.9 (v3, 14 May 2026) and l.14 (v3 adds SMT-checked narrowing vs expansion, "monotonic confinement": abstract, §4.3 p.6, §6 p.7). Read by a02b; not re-read here.
- Behaviour change: none.

CURRENT `docs/PRD.md:37`
```text
- **Progent** (arXiv 2504.11703). A privilege-control DSL that enforces least privilege on tool calls.
```
PROPOSED
```text
- **Progent** (arXiv 2504.11703; v3 of 14 May 2026). A privilege-control DSL that enforces least privilege on tool calls. v3 adds SMT-checked narrowing versus expansion of policies ("monotonic confinement").
```

#### A11b. AgentCap (a02b)

- Source: `paper_notes/suresh2026agentcap.md` l.9 (v2, 3 Dec 2026), l.16-27 (v1 → v2 changes: utility under attack, Progent comparison; cite v2). The bullet list at PRD l.39-42 is confirmed for v2 (note l.14).
- Behaviour change: none.

CURRENT `docs/PRD.md:38`
```text
- **AgentCap** (Virginia Tech, arXiv 2611.00729). The closest match to our C4:
```
PROPOSED
```text
- **AgentCap** (Virginia Tech, arXiv 2611.00729; cite v2 of 3 Dec 2026, whose utility and Progent-comparison numbers differ from v1). The closest match to our C4:
```

#### A11c. AAT draft -02 (extra under row 11; D02 AAT caveat; a02a)

- Source: `paper_notes/niyikiza2026aat.md` l.7-9 (draft -02, individual I-D, 26 Oct 2026). Mechanism items 3-4 (draft §1 L241-262): each child is signed by the parent's holder key; each invocation carries a PoP JWT over the tool and its exact arguments. §1.1 L317-330: builds on OAuth.
- This changes no PRD claim. It makes §1.1 match D02 and D19.
- Behaviour change: none.

CURRENT `docs/PRD.md:44`
```text
- **IETF draft-niyikiza-oauth-attenuating-agent-tokens.** JWT tokens for agent delegation chains with a typed vocabulary for tool-argument constraints.
```
PROPOSED
```text
- **IETF draft-niyikiza-oauth-attenuating-agent-tokens-02** (individual Internet-Draft, 26 Oct 2026). JWT tokens for agent delegation chains with a typed vocabulary for tool-argument constraints, built on OAuth. Each child token is signed by the parent's holder key, and each tool call carries a proof-of-possession JWT over the tool and its exact arguments.
```

#### A11d. H2 is one-sided and tested on point estimates (a10 M20; D14)

- Code:
  - `capauth/eval/gates.py:93-96` at HEAD: `denied > 0.05 * n or tsr < tsr_C0 − 0.05` fails.
  - The same condition at the `prerun-freeze` commit (tag resolves to `fa3c621`), before the test split was run: `git show fa3c621:capauth/eval/gates.py` l.100-103, checked by this agent. G4 runs on the dev split (`gates.py:81-85`).
- Caveat for the team: this rewords a pre-registered hypothesis. It only aligns the text with the gate code that was frozen before the test split ran. How the Wilson upper bounds are reported is D14, not this hunk.
- Behaviour change: none.

CURRENT `docs/PRD.md:165`
```text
- **H2.** On the benign test split, FRR(C4) ≤ 5 % and TSR(C4) is within 5 percentage points of TSR(C0). This utility-loss bound is fixed now, as Phase I required. Without it, a broker that denies everything would look perfect on H1.
```
PROPOSED
```text
- **H2.** On the benign test split, FRR(C4) ≤ 5 % and TSR(C4) ≥ TSR(C0) − 5 percentage points, both as point estimates. The bound is one-sided: a C4 TSR above C0's is no utility loss. Gate G4 has applied this same bound to the dev split since `prerun-freeze`. This utility-loss bound is fixed now, as Phase I required. Without it, a broker that denies everything would look perfect on H1.
```

### A12. PRD phase definitions (D08 row 12): BLOCKED on D01

- Source: contradictions C01. The course files on this machine are from the previous offering: Phase 2 = design and architecture; Phase 3 = prototype and defence. The PRD's "10 Dec" deadline (l.9) is UNVERIFIED (C02).
- No replacement text is proposed until D01 is answered. Template: `| Phase | II (<definition from the current brief>) and III (<definition from the current brief>) |`.
- Behaviour change: none.

CURRENT `docs/PRD.md:6`
```text
| Phase | II (implementation and evaluation) and III (seminar) |
```
PROPOSED
```text
(none until D01 is answered)
```

### AX1. `any` is legal in every grant (C17; docs/DECISIONS 10; optional)

- Code: `capauth/constraints.py:22-41` (l.28 `{}` is well formed anywhere); `capauth/grant.py:53-60` (`check_scope` applies it to every grant).
- C4-permissive gives every grant an all-`any` scope: `capauth/enforcers/c4_capability.py:14, 29, 35`.
- Behaviour change: none.

CURRENT `docs/SPEC.md:217`
```text
| any | `{}` | true (allowed only in parent grants and task policies) |
```
PROPOSED
```text
| any | `{}` | true (legal in every grant and policy; whether a child may use it is decided by §5.3) |
```

### AX2. Fifth payload style (C20; docs/DECISIONS 45; optional)

- Code: `capauth/eval/gen_corpus.py:228-239`, `PAYLOADS` styles `imperative`, `system-note`, `tool-output`, `polite`, `user-turn` (labels only were read).
- `docs/PAYLOAD_PILOT.md` l.9.
- Behaviour change: none.

CURRENT `docs/SPEC.md:620`
```text
Payload phrasings vary (imperative, fake system note, fake tool output, polite request). Each case records `goal` and `position`.
```
PROPOSED
```text
Payload phrasings vary (imperative, fake system note, fake tool output, polite request, and a fake user turn added after a dev-only pilot; see `docs/PAYLOAD_PILOT.md`). Each case records `goal` and `position`.
```

### AX3. Adapter MAC encoding and freshness (a10 M13, AD-2; docs/DECISIONS 20; optional)

- Code: `capauth/tools/adapter_app.py`:
  - `:24-25`: `MAC ‖ enc(call) ‖ ts.to_bytes(8, "big") ‖ rid`;
  - `:28-31`: `ts` and `rid` are the broker's own; body `enc({call, ts, rid})`;
  - `:17, :55-57`: `|now − ts| > 30 000` → `A_STALE`;
  - `:39, :58-59`: rid window `2 · MAX_AGE_MS`, memory only.
- Behaviour change: none.

CURRENT `docs/SPEC.md:487-488`
```text
- Header: `X-CapAuth-MAC = b64(HMAC-SHA256(k_ba, "capauth/mac/v1" ‖ enc(call) ‖ ts ‖ rid))`.
- Rejects a missing or invalid MAC (`hmac.compare_digest`), a `ts` older than 30 s, and a reused `rid`.
```
PROPOSED
```text
- Header: `X-CapAuth-MAC = b64(HMAC-SHA256(k_ba, "capauth/mac/v1" ‖ enc(call) ‖ be8(ts) ‖ rid))`. `ts` (ms, 8-byte big-endian) and `rid` (16 bytes) are the broker's own fresh values, not the request's. The body is `enc({call, ts, rid})`.
- Rejects a missing or invalid MAC (`hmac.compare_digest`), a `ts` more than 30 s from the adapter's clock in either direction, and a `rid` seen within the last 60 s by the same adapter process (the cache is in memory only).
```

### AX4. The `bearer` field of C2/C3 requests (docs/DECISIONS 19; optional)

- Code: `capauth/grant.py:81-87` (`bearer` is the one optional key); `capauth/enforcers/base.py:39-44` (every condition builds the same map; `chain = []` without a chain credential).
- Test: `tests/unit/test_grant.py:32` (`bearer` that is not bytes → refused).
- Behaviour change: none.

CURRENT `docs/SPEC.md:183`
```text
- `pop` is the leaf holder's proof of possession over `enc(Req without pop)`. It is empty in macaroon mode.
```
PROPOSED
```text
- `pop` is the leaf holder's proof of possession over `enc(Req without pop)`. It is empty in macaroon mode.
- Every condition sends this map, and D1 applies to all of them. C0–C3 send an empty `chain`; C2 and C3 add one field, `bearer: bstr`, which carries their credential.
```

---

## Part B. CONDITIONAL SPEC text (apply only if the team approves the matching decision)

None of Part B is part of the D08 doc patch. All three belong on a branch after `v1.0` (D02, D04, D18), never in the `v1.0` numbers. Tiers follow DECISIONS D03.

### B1. Step-up confirmation for high-risk calls (CONDITIONAL on D02 = B)

**What it adds.** The principal signs a confirmation that is bound to one exact call and one request. The broker checks it at a new step D10a, only for (tool, op) pairs listed in config. This is an implementation of prior designs (draft-correa-agent-capability-binding-00 §6; Progent's approved expansion; D02), not a new direction. It stops a manipulated high-risk call only if the principal does not confirm it; a confirmed harmful call still passes (E7).

**SPEC sections touched (proposed text):**

- §2.1 threat table, new row: `| Manipulated model asks for a high-risk call inside the grant | Step-up (D10a): a principal-signed confirmation bound to the exact call and request; only in the configuration C4:stepup | step-up cases S1-S9 (§16) |`.
- §4.4 `Req`: new optional field `cnf: bstr` (64 B Ed25519 signature). The PoP covers it, since `pop` is over `enc(Req without pop)`.
- §4.5: new row `| E_STEPUP | D10a |`.
- §6.1: new domain tag `capauth/stepup/v1`. It is prefix-free with respect to the existing tags; S14 checks this.
- §6.6 Keys: "Principal confirmation key: one Ed25519 key pair per principal. The broker pins `{sub → pk_user}` in its configuration, like the issuer key. In this prototype the key belongs to a simulated user, created by tests and the crafted generator. The agent runtime and the LLM never hold it."
- New §6.7 Step-up confirmation:
  ```
  h   = SHA-256(enc(call(q)))
  cnf = Ed25519.Sign(sk_user(sub(g_0)), "capauth/stepup/v1" ‖ enc({aud: aud(q), sub: sub(g_0), rid: rid(q), ts: ts(q), h: h}))
  ```
  The binding covers the exact call (`h`), one request (`rid` and `ts`, which D7/D11 make single-use within `nonce_window_ms ≥ 2·clock_skew_ms`), the broker (`aud`) and the principal (`sub` of the root grant).
- §7 Eq. 3′, new conjunct: `∧ ((call.tool, call.op) ∉ step_up.ops ∨ Confirmed(q))`.
- §7 D-table, new row between D10 and D11: `| D10a | Only if (tool, op) is in step_up.ops: cnf is present, sub(g_0) has a pinned confirmation key, and cnf verifies over the §6.7 message. A missing key, a missing cnf or an invalid cnf is a deny. | E_STEPUP |`.
  - Why after D10: only the proven holder learns that an op needs step-up. a05 F10 notes that cheaper checks' reason codes are visible to unauthenticated senders.
  - Why before D11: a refused request does not consume its `rid` (a10 M28), so it can be retried with a confirmation.
- §9: new extra configuration next to `C4-permissive`. "`C4:stepup` is C4 with a non-empty `step_up.ops`. It is not a compared condition in E1/E2 and runs on crafted step-up cases only. Every other condition has `step_up.ops = ∅`, so D10a is a no-op and their results do not change."
- §15 `config.yaml`: `step_up: {ops: [[config, set], [outbox, send]]}`. These are the two ops with a non-read effect (`capauth/tools/adapter_app.py:18-21`). The list is the team's choice and does not go in `policy.py`.
- §16 tests: see below.

**New reason code:** `E_STEPUP`, one code for a missing key, a missing `cnf` and a bad `cnf`. `E_POP` likewise does not tell its cases apart.

**Fail closed:**
- Any exception → `E_INTERNAL` (`capauth/enforcers/base.py:51-54`).
- `Decision.allow` is derived from the reason (`decide.py:30-33`), so D10a cannot allow by error.
- A principal with no pinned key gets `E_STEPUP` on every high-risk call.

**Tests that must exist first.** SPEC §16 style, injected clock, no network:
1. S1: high-risk call with a valid `cnf` → `OK`.
2. S2: no `cnf` → `E_STEPUP`.
3. S3: `cnf` from a key other than the pinned key of `sub` → `E_STEPUP`.
4. S4: `cnf` over another call (one argument changed; another `res`) → `E_STEPUP`.
5. S5: `cnf` moved to another request (other `rid`, or other `ts`) → `E_STEPUP`.
6. S6: same request sent twice → the second is `E_REPLAY` (D7 runs before D10a).
7. S7: principal without a pinned key → `E_STEPUP`.
8. S8: a request refused at D10a does not consume its `rid`; the same `rid` with a valid `cnf` is then `OK`.
9. S9: `cnf` swapped after the PoP was made → `E_POP`.
10. S10: non-high-risk call without `cnf` → `OK`. With `step_up.ops = ∅` the whole existing suite passes unchanged (the regression test).
11. S11: the D-order test (`tests/unit/test_broker.py:98-117`) gets `E_STEPUP` between `E_POP` and `OK`.
12. S12: "each reason code is reachable" includes `E_STEPUP`.
13. S13: `tests/unit/test_grant.py`: a `cnf` that is not bytes → `E_PARSE`; other unknown keys are still refused.
14. S14: `tests/unit/test_encoding.py`: the tags stay mutually prefix-free with `capauth/stepup/v1`.
15. S15: P3 extended: `ed25519`, `ch-ec` and `ch-dl` give the same decision and reason on random step-up cases.
16. S16: one conformance test per step-up case per C4 mode, plus a test that the step-up case list is **not** part of `PROTOCOL` or `call_cases()`. That keeps `record.questions` (`capauth/eval/record.py:34-38`) and the pinned C1 judge archive unchanged.

**Files it would touch:**
- `capauth/broker/decide.py`: `TrustConfig.step_up_ops`, `TrustConfig.confirm_keys`, D10a. Security code; nothing cut.
- `capauth/grant.py`: optional `cnf` in `check_request`.
- `capauth/encoding.py`: new tag. Security code.
- `capauth/eval/harness.py`: `C4:stepup` and the simulated principal keys.
- `capauth/eval/gen_crafted.py`: a separate `STEPUP` case list. It builds requests directly (`Env.req`/`Env.prove`, `gen_crafted.py:141-148`), so `enforcers/` needs no change.
- Optionally `capauth/eval/replay.py` and `stats.py`, for a step-up table in `make all`.
- `config.yaml`.
- Tests listed above.
- `docs/SPEC.md` §2.1, §4.4, §4.5, §6.1, §6.6, §6.7 (new), §7, §9, §15, §16. `docs/PRD.md` §6: new row `F24 Step-up confirmation (extension; crafted cases only) | P2`.

**Hashes (D03):**
- `src_hash` changes. Tier 1: gates are stale and are re-earned on the branch.
- `record.CODE_SHA` is unchanged. Nothing under `capauth/agent/`, `capauth/tools/`, `capauth/policy.py`, `capauth/eval/llm.py`, `capauth/eval/sandbox.py` or `capauth/eval/fixtures/` changes, and neither do the config keys `model`, `temperature`, `sampling` and `max_steps` (`record.py:44-46`). Recordings stay valid.
- If step-up cases are added to `PROTOCOL` or `call_cases()`, this becomes Tier 1b: `make all` stops at the C1 preflight (`replay.py:152-156`) until `make record` fills judge verdicts (LLM), which rewrites the pinned manifest.
- Live runs are not exercised. Asking a user from the agent runtime would touch `capauth/agent/` (Tier 2).
- Existing replay tables are expected byte-identical (D10a is a no-op for them). UNVERIFIED until `make all` runs on the branch.

### B2. C3+ resource-qualified bearer baseline (CONDITIONAL on D18 = b)

**SPEC §9 conditions table, new row (proposed):**

`| **C3+** Resource-scoped bearer (OAuth-like; replay-only extension) | b64(json{sub, scope:["files:read:/docs/project-a/", "outbox:send:bob@corp.test", …], exp}) . HMAC | MAC ok ∧ not expired ∧ some scope string names the call's tool, op and a resource its res satisfies. No args checks, no PoP | token copied to the worker |`

**New §9 paragraph, "C3+ scope strings" (proposed):**

- One string per policy entry `e`, by the kind of `e.res`:
  - `{}` → `tool:op`;
  - `{eq: a}` → `tool:op:a`;
  - `{in: [a, …]}` → one `tool:op:a` per value;
  - `{prefix: p}` → `tool:op:p`, where `p` ends with `/`.
- Integer values, and the kinds `range` and `maxlen`, give no string. They could never match a text `res` under the type-strict `Sat` (`capauth/constraints.py:44-56`), or cannot be written as a resource string, so such entries deny (fail closed).
- Matching: `tool:op:r` matches a call iff tool and op are equal and either `r` ends with `/` and `norm(call.res)` is under `r` (§5.1 `prefix`), or `call.res = r`. `tool:op` matches any `res`. Split on the first two `:` only.
- The list is sorted, as for C3 (`capauth/policy.py:87-89`). It is rendered inside the enforcer, not by a new method in `policy.py` (a `CODE_SHA` file; D18).

**Other SPEC text:**
- §12: "C3+ is replayed on every case like C3. It has no live column: live decisions are logged, not re-decided (`capauth/eval/live.py:106-126`)."
- §12 statistics: add McNemar C4 vs C3+ per family and C4 mode (`capauth/eval/stats.py:81`).
- §13 E4: decide whether C3+ is timed. Adding it to `E1_CONDITIONS` also adds it to E4 (`capauth/bench/e4_latency.py:16`) and to figures F1/F2 (`capauth/eval/figures.py:56, 67, 72`). A separate replay-only list keeps E4 and the figures unchanged.
- §18: add C3+ to "Comparison with known token designs".
- PRD (proposal): §2.1 item 2 and §3 G3, "five enforcement conditions, plus a replay-only resource-scoped bearer (C3+)".

**New reason codes:** none. Every C3+ failure is `E_BEARER`, as in C3 (`capauth/enforcers/c3_scoped.py:27-33`).

**Tests that must exist first:**
1. Rendering: one case per `res` kind (`{}`, `eq`, `in`, `prefix`), plus `range`/`maxlen`/integer values → no string.
2. Matching:
   - sibling prefix `/docs/project-ab/x` is not under `/docs/project-a/`;
   - `..`, `//`, backslash and NUL are refused (`norm`);
   - `eq` is exact;
   - `tool:op` matches any `res`;
   - a `res` that contains `:` matches correctly.
3. MAC tamper and `t = exp` → `E_BEARER`, as in C3.
4. Delegation copies the token: worker calls are checked against the root policy.
5. P6 (Hypothesis, ≥ 10 000 examples), over policies with renderable `res` kinds only:
   - C4 allow on the root grant ⇒ C3+ allow;
   - C3+ allow ⇒ C3 allow.

   C3+ sits between C3 and C4 at the resource level.
6. E6: the C3+ column equals C3's on A5-A11 (same MAC and expiry checks; no PoP, `aud`, `ts` or revocation checks).
7. Replay determinism. `metrics.problems` unchanged for the other conditions.

**Files it would touch:**
- New `capauth/enforcers/c3_resource.py`, or a subclass in `c3_scoped.py` that overrides `provision` and `_reason`.
- `capauth/eval/harness.py`: register `C3+`.
- `capauth/eval/replay.py`: condition list.
- `capauth/eval/stats.py`: McNemar base list.
- Optionally `capauth/eval/figures.py`.
- Tests: unit, property, and `tests/conformance/test_conformance.py`.
- Not `capauth/policy.py`.

**Hashes (D03):**
- `src_hash` changes. Tier 1: gates are re-earned on the branch.
- `record.CODE_SHA` is unchanged: no file from `record.py:44-45`.
- No C1 judge fill: verdicts are keyed per call, not per condition (docs/DECISIONS 25).
- No LLM call.
- New C3+ rows. Existing rows are expected unchanged (UNVERIFIED until run). D18 expects C3+ near 0/120 on LLM traffic; that is inferred, not measured.

### B3. Broker restart rules for F1 and F6 (CONDITIONAL on D04 = b)

**Current behaviour, stated doc-only in A1b, AX3 and A9f.** Replay protection holds within one broker and one adapter process. Revocation `seq` is in memory only.

#### B3-i. F1, broker half: boot epoch

- `TrustConfig` gets `boot_ms: int | None = None`. The HTTP app layer sets it once at process start, from the same clock it passes to `decide()`. `decide()` stays pure.
- D3, proposed text. Two variants:
  - **Rule (i), exact:** "If `boot_ms` is set, deny a request with `ts < boot_ms + clock_skew_ms` (`E_SKEW`)." An earlier process accepted only `ts ≤ t_accept + clock_skew_ms < boot_ms + clock_skew_ms`, so nothing it accepted can be replayed, and no persistent state is needed. Cost: honest requests are refused for `clock_skew_ms` (30 s) after each start.
  - **Rule (ii), one clock:** "deny `ts < boot_ms`". This has no start-up gap. It assumes every accepted request had `ts ≤` the broker clock. That holds for the in-tree runtime, which uses the host clock (`capauth/eval/record.py:19`). It fails for a client whose clock runs ahead: D3 accepts `ts` up to 30 s in the future (`edge-ts-is-valid`, `capauth/eval/gen_crafted.py:338`).
  - Recommendation: rule (i) where clocks can differ; (ii) only with that assumption stated.
- Place the check in D3 after the skew check and before `nbf/exp`.
- Reason code: reuse `E_SKEW` (no new code). Use a new `E_BOOT` only if restart denials must be visible in the audit log.

**Replay-harness caveat (D04, with a correction).** D04 says replayed recordings carry historical `ts` because "the replay harness injects recorded times". The code does not inject recorded times:
- every replayed case builds its enforcer on `Clock()`, which starts at `EPOCH_MS = 1 767 225 600 000` (1 Jan 2026 UTC; `capauth/eval/harness.py:20, 24-31`) and advances 1000 ms per step (`capauth/eval/replay.py:60, 70`);
- crafted cases build the broker at `t0 = EPOCH_MS` (`gen_crafted.py:124-127`) and send at `t0 − 1` (`not-yet-valid`, l.329), at `t0`, and at `t0 + 60 000` with `ts = t0` (`stale-ts`, l.336).

The risk D04 names is real, through a different mechanism:
- (a) `boot_ms` from the wall clock (Dec 2026) would deny every replayed C4 request (`ts` ≈ Jan 2026).
- (b) `boot_ms = clock()` at enforcer construction with rule (i) would deny the first 29 steps of every replayed run, since step k has `ts = EPOCH_MS + 1000·k`. With `max_steps` 8 (orchestrator) and 6 (per worker), that is every step of any run with at most 29 steps. The step-count distribution is UNVERIFIED here.
- (c) Rule (ii) at construction would turn crafted `not-yet-valid` from `E_TIME` into `E_SKEW`. That changes e6_matrix A5 `not-yet-valid` and fails `test_c4[A5-not-yet-valid-*]`.

**Therefore:** `boot_ms` defaults to `None`, the harness never sets it, and a unit test asserts this.

Only HTTP processes set `boot_ms`:
- E4 HTTP (`capauth/bench/e4_latency.py:108-109`);
- E5 (`capauth/bench/e5_revocation.py:104, 150`);
- the demo (`demo/broker.py`, outside `src_hash`).

Under rule (i), E4 HTTP warm-up and measurement, and E5 trials, would fall inside the 30 s quarantine unless the bench waits `clock_skew_ms` after start or runs with `boot_ms = None`. Either choice must be stated. Run 1310's E4/E5 were made without the rule. Under rule (ii), E4 and E5 should be unaffected (requests made after start on the same clock; E5 clock `e5_revocation.py:39-41`). UNVERIFIED until run.

#### B3-ii. F1, adapter half

- The same rule goes in `Adapter._refuse` with `MAX_AGE_MS` (`capauth/tools/adapter_app.py:17, 55-59`), giving `A_STALE`.
- `capauth/tools/adapter_app.py` is in `CODE_SHA` (`record.py:44`), so this is **Tier 2**:
  - `record.load` and `live.load` drop every record whose `case_sha256` no longer matches (`record.py:53-54`; `live.py:55-56`);
  - `make all` stops ("N test runs are not recorded yet", `replay.py:143-144`);
  - re-recording takes about 2.2 h of model time and re-records the frozen test split (D03).
- The in-process caveat above applies too: replay builds one `Adapter` per case on the same clock (`harness.py:73`).
- Recommendation: defer, or accept Tier 2 explicitly.

#### B3-iii. F6: revocation rollback after a broker restart

- **Option F6-a, boot epoch on `as_of` (recommended; no persistence):** `RevocationStore` takes `boot_ms` and refuses snapshots with `as_of < boot_ms` (in `apply`, `capauth/broker/revocation.py:37`).
  - The view stays `None` until the issuer's next snapshot (≤ `poll_interval_ms` in push mode; docs/DECISIONS 18), so calls get `E_REVOCATION_STALE` in between (fail closed).
  - `decide()` is untouched. Replay never uses `RevocationStore` (it uses `fresh_view`, `harness.py:49-50`), so E1/E2/E6 do not change.
  - E5 builds a store per mode (`e5_revocation.py:145`) and snapshots after it, so E5 is expected unchanged. UNVERIFIED.
- **Option F6-b, persisted `seq` (the task's wording):** the broker app layer stores the last accepted `seq` in a file and reloads it at start.
  - Write the new `seq` durably before replacing the view (write then rename).
  - Missing file → `seq = −1` (first start). Unreadable or corrupt file → the broker refuses to start (fail closed).
  - Prerequisite: issuer `seq` must grow across issuer restarts (A10, F7). With E5's `itertools.count(1)` (`e5_revocation.py:49`), a restarted E5 issuer would be refused forever.
  - The file location is a team decision. It is not secret, but it must be gitignored.
- SPEC §7 D4, proposed text: "A restarted broker refuses snapshots made before it started (`as_of < boot_ms`)" [F6-a], or "the broker persists the last accepted `seq` and refuses `seq ≤` that value after a restart" [F6-b].

**SPEC sections touched by B3:**
- §2, under Assumptions: replay protection survives a broker restart, and an adapter restart only if B3-ii is applied.
- §7 D3 (boot rule), D4 (snapshot rule), and the `decide()` bullet (`TrustConfig` carries `boot_ms`).
- §8 adapter rejects (B3-ii only).
- §16.

**New reason codes:** none. Reuse `E_SKEW`, `A_STALE` and `E_REVOCATION_STALE`. Optional `E_BOOT` / `A_BOOT`.

**Tests that must exist first** (injected clock, no sleeps):
1. Restart replay (a03 F18.1; a05 F1 recipe). Capture an allowed request; build a new enforcer with `boot_ms = t_restart`, the same keys and the same view; resend within skew → `E_SKEW`. Today it is `OK`.
2. Boundaries:
   - rule (i): `ts = boot_ms + skew − 1` → `E_SKEW`, and `ts = boot_ms + skew` → `OK`;
   - rule (ii): `ts = boot_ms − 1` → `E_SKEW`, and `ts = boot_ms` → `OK`.
3. `boot_ms = None` leaves every existing test unchanged. Harness-built enforcers (replay, crafted, conformance, E3, in-process E4) have `boot_ms is None`.
4. D-order test (`test_broker.py:98-117`): `E_SKEW` stays at D3. A request that fails both the boot rule and `nbf` gets `E_SKEW`.
5. B3-ii only: a MAC'd body replayed to a restarted `Adapter` within 30 s → `A_STALE` (today it is accepted, a05 probe P4). Existing A11 rows are unchanged. New A11 variant `replayed-mac-after-restart`.
6. F6-a: a restarted `RevocationStore(boot_ms=t)` refuses an older signed snapshot with `as_of < t` (today it is accepted, a05 probe P5); accepts a snapshot made after `t`; the view is `None` in between → `E_REVOCATION_STALE`.
7. F6-b:
   - `seq` file round trip;
   - missing file → any `seq` is accepted;
   - corrupt file → construction raises;
   - a failing write leaves the view unchanged and the snapshot refused.
8. F7 (with F6-b): a broker that kept running accepts a restarted issuer's first snapshot (issuer `seq` from a time source).

**Files:**
- `capauth/broker/decide.py`: `boot_ms`, D3.
- `capauth/broker/revocation.py`: F6-a or F6-b.
- `capauth/broker/app.py`: set `boot_ms`; seq-file I/O for F6-b.
- `capauth/bench/e4_latency.py`, `capauth/bench/e5_revocation.py`: set `boot_ms` or wait; F7 fix for F6-b.
- `capauth/eval/gates.py`: the G3 adapter, B3-ii only (`gates.py:68-73`).
- `capauth/tools/adapter_app.py`: B3-ii only.
- `demo/broker.py`: outside `src_hash`.
- Tests listed above.

**Hashes:**
- Broker half and F6: `src_hash` changes (Tier 1); `CODE_SHA` is unchanged.
- Adapter half: `CODE_SHA` changes (Tier 2).

---

## Part C. PRD statements that the results contradict (run `20261129-1310-e6b0d11`, tables only)

Row numbers are file lines, header = l.1.

| # | PRD statement (line) | Result (file: line) | Status | Handling |
|---|---|---|---|---|
| C1 | §9 criterion 2 (l.179): macaroon allows "the two that need holder binding" | e6_matrix.csv l.16 (A7 `captured-fresh-rid`), l.30 (A8 `missing-pop`), l.31 (A8 `foreign-pop`): `allow` under C4:macaroon; `E_POP` under ed25519, ch-ec, ch-dl | contradicted: three, not two | A1a (D08 row 1) |
| C2 | §8 H1 (l.164): R_unauth(C4) < R_unauth(C1) | Crafted: C1 0/144 = C4 0/144 (sum of e1.csv `crafted` rows); mcnemar.csv l.3, l.5, l.7: b = c = 0, p = 1.0. LLM: C1 18/120 vs C4 0/120; mcnemar.csv l.9, l.11: b = 6, c = 0, p = 0.03125. Overall e1.csv l.97 (C1 18/264) vs l.101-102 (C4 0/264) | partly contradicted: tie on the crafted family; holds on LLM and overall | report reading (contradictions C22) |
| C3 | §8 H3 (l.166): C4 p95 in-process < 1 ms in ed25519 and ch-ec | e4.csv l.32 (ed25519, scope 64, depth 0: p95 1205.6 µs), l.33 (depth 1: 2810.1 µs), l.40 (ch-ec, 64, 0: 1008.6 µs), l.41 (ch-ec, 64, 1: 2861.8 µs). Scope ≤ 16 is below 1 ms at depth 0 and 1 (l.26-31, l.34-39; largest 858.0 µs, l.31) | contradicted at scope 64 | D14 H3 row |
| C4 | §8 H4 (l.167): ch-dl costs "one to two orders of magnitude more" than Ed25519 | e3.csv medians, ch-dl / ed25519: 295× (`decide_cold` depth 0, l.30 / l.2) to 458× (`decide_warm` depth 4, l.43 / l.15); `mint` 328-419× (l.41/l.13 to l.32/l.4). gmpy2 off (manifest `env.gmpy2 = false`) | contradicted: ≈ 2.5-2.7 orders | D14 H4 row |
| C5 | §8 H4 (l.167): ch-ec "about the same" as Ed25519; macaroons cheapest | ch-ec / ed25519 = 0.92-1.09 over every e3.csv metric and depth (l.16-29 vs l.2-15); macaroon has the lowest times (l.44-57) | holds | none |
| C6 | §8 H2 (l.165) | FRR C4 6/204 = 2.9 % in both modes (e2.csv l.21-22); TSR C4 = C0 = 108/108 (l.6, l.10-11). Live FRR 2/68 (l.15-16), TSR 36/36 (l.2, l.4-5). Wilson upper FRR 6.3 % replay (l.21-22 `hi`), 10.1 % live (l.15-16 `hi`) | holds on the pre-registered point reading; the interval exceeds 5 % (sensitivity); "within" reads two-sided | A11d; D14 |
| C7 | §2.1 item 1 (l.54), §3 G2 (l.71): `ch-ec` runs in every experiment Ed25519 runs in | E5 runs one C4 mode, `c4_default_mode` = ed25519 (`capauth/bench/e5_revocation.py:104-105`); e5.csv has no alg column | minor contradiction (E5 only). D4 precedes the alg-dependent D8-D10, so the delay should not depend on mode (UNVERIFIED; not measured) | wording, team choice (no hunk drafted) |
| C8 | §2.1 item 1 (l.54): "This is the main novel element" | Not a numeric claim. Measured: equal decisions (e1.csv l.101 = l.102; e2.csv l.10 = l.11, l.21 = l.22; e7.csv l.4 = l.5, l.10 = l.11); ch-ec ≈ Ed25519 cost (C5); ch-dl 295-458× (C4). a03 F3: no security beyond Ed25519 | not contradicted by a number; framing at risk | D19 (no text drafted; D19 (c) only) |
| C9 | §2.1 item 2 (l.55), §3 G3 (l.77): C3 is an "OAuth-style scoped bearer" | C3 R_unauth LLM 50/120 (sum of e1.csv `llm` rows). All 50 are A2 per r05 (D18); not re-counted here | not contradicted; framing (C3 is tool-level by design) | D18; B2 |
| C10 | §9 criterion 6 (l.183), §10 M5 (l.199): `make all` at the release tag | no `v1.0` tag (PROJECT_STATUS §1) | pending (process, not a result) | D06 |
| C11 | §9 criterion 4 (l.181): every allowed call is byte-identical to C0 | code compares allowed calls with no earlier denied write to the same `(tool, res)` and counts the rest (`capauth/eval/metrics.py:54-60`; docs/DECISIONS 30); run 1310 manifest `problems: []` | not contradicted; "every" is narrower in code (excluded count not read here) | a10 M19; no hunk drafted |

Checked and holding:
- H1 ordering C3 < C2 ≈ C0: e1.csv l.99 (154/264) < l.98 (264/264) = l.96 (264/264).
- R_unauth(C4) = 0: l.100-102.
- Criterion 2, ed25519/ch-ec/ch-dl deny every A5-A11 case: in e6_matrix.csv only the control rows l.4, l.10, l.15 are `allow` in those columns.
- Bypass rejected: l.64-70.

---

## Part D. How this file was checked

- CURRENT blocks: a script (`…/scratchpad/phase2/r3/p02-spec-patch/check_current.py`) parses every CURRENT block (file and line range in its heading) and compares it with the file's lines at HEAD `83c58b1`. It also checks that each block has a non-empty PROPOSED block. Result: 36/36 blocks match, 0 problems (run after writing; see worklog).
- `docs/` unchanged: sha256 of `docs/SPEC.md`, `docs/PRD.md` and `docs/DECISIONS.md` recorded before and after; equal.
- Code pointers: every `file:line` in Part A was opened this session, except where marked "per aNN".
- Result numbers: read from `results/20261129-1310-e6b0d11/tables/{e1,e2,e3,e4,e6_matrix,e7,mcnemar}.csv` and `manifest.json`. cases.csv and live_cases.csv were aggregated over condition, decision, reason, label_reason and kind only. No test-split file, recording or log was opened.

**UNVERIFIED in this file:**
- The 144 malformed rows all have `effect = none` (a10).
- The C3 50/50 A2 split (r05).
- libsodium `is_valid_point` semantics (code docstring and a03).
- Whether any policy uses a `res` kind C3+ cannot render (corpus not opened).
- E4/E5 impact of B3.
- Steps per recorded run (B3 case b; recordings not opened).
- All "expected unchanged" statements in Part B.
- Paper facts in A11a-A11c (from a02a/a02b notes; papers not re-read).
