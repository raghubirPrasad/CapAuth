> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# CapAuth cryptography as built (agent a03, read-only audit, 4 Dec 2026)

- Code audited: HEAD `83c58b1` (= `b2ddac6` + `.claude/launch.json`); no code was edited.
- Libraries on this machine (checked in session, also in `results/20261129-1310-e6b0d11/manifest.json` → `env`):
  - libsodium 1.0.22 (Homebrew; PyNaCl 1.6.2 built from source against it, `Makefile:8-11`);
  - OpenSSL 4.0.3 inside `cryptography` 50.0.2;
  - `cbor2` 6.3.0;
  - Python 3.12.13.
- Pins: `pyproject.toml:11`.
- Findings with severities are in `research_phase2/04_testing/security_review/crypto_findings.md`. This file describes what the code does, with a pointer for each claim.
- Rule used throughout: **"construction correct"** means the code computes what SPEC §6 writes. That is checked by tests and by independent vectors. **"Composition secure"** means the protocol resists the SPEC §2 attacker. That is argued only informally, and no proofs are claimed.

---

## 1. Encoding and hashing (SPEC §6.1, `docs/SPEC.md:268-280`)

| Item | SPEC | Code | Pointer |
|---|---|---|---|
| Encoder | `cbor2.dumps(obj, canonical=True)` | same | `capauth/encoding.py:18-20` |
| Key order | RFC 8949 §4.2.1 | cbor2 canonical is length-first (RFC 7049). It equals bytewise order for text keys, and D1 accepts only text keys. | `encoding.py:19,35-36`; test `tests/unit/test_encoding.py:17-20`; `docs/DECISIONS.md` #1 |
| Decoder strictness | "ints, bytes, text only; no floats" | Requires `enc(dec(x)) == x`. Rejects tags (including overridden built-in tags), floats, bools, undefined, duplicate keys, indefinite lengths, trailing bytes, depth > 16, ints outside the signed 64-bit range, and non-text map keys. | `encoding.py:23-59`; tests `test_encoding.py:28-45` |
| `H_q` | `int_be(SHAKE256(tag ‖ len32(x1) ‖ x1 ‖ …, L)) mod q`, `L = ceil(bitlen(q)/8)+16` | same; ints are minimal big-endian (0 → `00`); `len32` is 4-byte BE | `encoding.py:62-70`; DECISIONS #3 |
| Bias of `H_q` | n/a | 128 extra bits before `mod q`, so the statistical distance from uniform is ≤ 2^-128 | `encoding.py:70` |
| Int/bytes ambiguity in `H_q` | n/a | `H_q(…, 0) == H_q(…, b"\x00")` on purpose. Every call site has fixed types per position (anchor: bytes, bytes; `e`: 64-byte digest, int `r`; `F`: point bytes). | `encoding.py:62-63`; test `test_encoding.py:51`; call sites `chameleon/base.py:22,26`, `chameleon/ec.py:29` |

### 1.1 Domain-separation tags

All tags are ASCII and concatenated **without** a length prefix. I checked in session that none of the ten tags is a prefix of another (scratch check, output "prefix pairs []").

| Tag | Primitive | Used for | Pointer |
|---|---|---|---|
| `capauth/root/v1` | Ed25519 (issuer key) | root grant `auth_0` (not macaroon) | `encoding.py:6`; `chains/ed25519.py:20-24` |
| `capauth/grant/v1` | Ed25519 (holder key) or SHA-512 input to an opening | hop `i ≥ 1` | `encoding.py:7`; `chains/ed25519.py:37-42`; `chains/chameleon.py:20-25` |
| `capauth/req/v1` | Ed25519 or SHA-512 input to an opening | proof of possession | `encoding.py:8`; `chains/ed25519.py:44-48`; `chains/chameleon.py:27-31` |
| `capauth/anchor/v1` | SHAKE256 → Z_q | `Anchor(g) = H_q(tag, gid, agt.pk)` | `encoding.py:9`; `chameleon/base.py:21-22` |
| `capauth/e/v1` | SHAKE256 → Z_q | challenge `e = H_q(tag, m, r)` | `encoding.py:10`; `chameleon/base.py:25-26` |
| `capauth/F/v1` | SHAKE256 → Z_q | `F(P)` for `ch-ec` only (`ch-dl` uses `z mod q`) | `encoding.py:11`; `chameleon/ec.py:28-29` |
| `capauth/mac/v1` | HMAC-SHA256 (`k_ba`) | broker → adapter MAC | `encoding.py:12`; `tools/adapter_app.py:24-25` |
| `capauth/mac-root/v1`, `capauth/mac-hop/v1` | HMAC-SHA256 | macaroon root and hop tags | `encoding.py:13-14`; `chains/macaroon.py:20-31` |
| `capauth/rev/v1` | Ed25519 (issuer key) | revocation snapshots. **Not in the SPEC §6.1 list**; documented in DECISIONS #18. | `encoding.py:15`; `broker/revocation.py:15-17` |

- The issuer's single Ed25519 key signs two kinds of message: `root/v1 ‖ enc(g_0)` and `rev/v1 ‖ enc(snapshot)`. The tags separate them.
- An agent key signs or opens two kinds of message: `grant/v1 ‖ enc(child)` and `req/v1 ‖ enc(Req\pop)`. Test `tests/unit/test_chains.py:100-104` checks that a PoP-domain opening does not verify as a hop.

---

## 2. Root grants and the root cache (SPEC §6.2, `docs/SPEC.md:282-288`)

- **Signing.** `auth_0 = Ed25519.Sign(sk_iss, ROOT ‖ enc(g_0))` in every mode except macaroon (`chains/ed25519.py:17-24`). The `ch-*` modes inherit `SignedRoot` (`chains/chameleon.py:7`).
- **What the root binds.** `g_0` includes `agt = {id, alg, pk}`. The issuer's signature therefore binds the holder key `y_0` (ch-*) or the Ed25519 key, and it binds `alg`. A swapped `alg` gives `E_SIG_ROOT`: conformance case `alg-swapped`, `capauth/eval/gen_crafted.py:357`.
- **Root cache.**
  - Key: `SHA-256(issuer.pk ‖ enc({g, auth}))` (`broker/decide.py:42-52`). The SPEC writes `SHA-256(enc(g_0)‖auth_0)`; the code's key additionally includes the issuer key.
  - Only successful verifications are cached. Test `tests/unit/test_broker.py:175-188` covers tampered roots and an issuer-key change.
  - No expiry check on a cache hit, which is safe because D3 rejects an expired `g_0` before D8 (`decide.py:86-87`).
  - Macaroon mode bypasses the cache (`decide.py:43-44`).

## 3. Ed25519 mode (SPEC §6.3)

| Item | Code | Pointer |
|---|---|---|
| Keygen | `Ed25519PrivateKey.generate()` (OpenSSL RNG) | `chains/ed25519.py:33-35` |
| Hop | `sk(g_{i−1}).sign(GRANT ‖ enc(g_i))` | `chains/ed25519.py:37-38` |
| Hop verify | `verify(parent.agt.pk, auth_i, GRANT ‖ enc(g_i))` | `chains/ed25519.py:40-42` |
| PoP | `sk(g_n).sign(REQ ‖ enc(Req\pop))` | `chains/ed25519.py:44-48`; body built in `enforcers/c4_capability.py:38-42` and `broker/decide.py:119` |
| Verify wrapper | maps `InvalidSignature` and `ValueError` to False | `chains/ed25519.py:9-14` |
| Key check | every `agt.pk` must pass `ec.valid_pk` (canonical, on curve, prime-order subgroup, not small order) | `chains/ed25519.py:29-31`; `decide.py:114`; DECISIONS #5 |

Library strictness, checked in session with `cryptography` 50.0.2 / OpenSSL 4.0.3:

- `S + L` (non-reduced S) is **rejected**.
- An order-8 public key **loads**.
- The identity public key together with signature `(R = identity, S = 0)` **verifies an arbitrary message**.
- So the extra point check on every `agt.pk` is load-bearing (see finding F9).
- The issuer key is pinned from configuration and is not point-checked.

## 4. Chameleon modes `ch-ec`, `ch-dl` (SPEC §6.4, `docs/SPEC.md:297-373`)

### 4.1 Equation-by-equation: SPEC vs code

| SPEC §6.4 | Code | Pointer | Verdict |
|---|---|---|---|
| `x ←$ Z_q*`, `y = g^x` | `x = 1 + secrets.randbelow(q−1)`, `y = G.gexp(x)` | `chameleon/base.py:16-18` | matches |
| `e = H_q("capauth/e/v1", m, r)` | `hash_q(G.q, E, m, r)` | `chameleon/base.py:25-26` | matches |
| `CH_y(m,r,s) = r − F(y^e·g^s) mod q` | `(r − G.F(G.commit(y, e, s))) % q` | `chameleon/base.py:48-58`; `ec.py:24-25`; `dl.py:32-33` | matches |
| Open: `k ←$ Z_q*`; `r = C + F(g^k)`; `s = k − e·x` | `k = 1 + secrets.randbelow(q−1)`; same formulas | `chameleon/base.py:37-45` | matches |
| `Anchor(g) = H_q("capauth/anchor/v1", gid, agt.pk)` | same | `chameleon/base.py:21-22` | matches |
| Hop: `Open_{x(g_{i−1})}(Anchor(g_{i−1}), SHA-512(GRANT ‖ enc(g_i)))` | `open_(G, sk, anchor(parent), digest(GRANT + enc(child)))` | `chains/chameleon.py:14-21`; `base.py:12-13` | matches |
| PoP: `Open_{x(g_n)}(Anchor(g_n), SHA-512(REQ ‖ enc(Req\pop)))` | same | `chains/chameleon.py:27-28` | matches |
| Verify hop `i` against `y(g_{i−1})` and `Anchor(g_{i−1})` | `_check(parent, …)` | `chains/chameleon.py:17-18,23-25` | matches |
| `auth = r ‖ s` | fixed width: 32 B LE (`ec`), 256 B BE (`dl`) | `base.py:41`; `ec.py:13`; `dl.py:23` | matches; widths in DECISIONS #3 |
| (not in SPEC) canonical opening | accepts only `r < q` and `0 < s < q`; else reject | `base.py:29-34`; DECISIONS #4 | **code stricter than SPEC** |
| (not in SPEC) equality | `hmac.compare_digest` on the fixed-width encoding of `got` and `C` | `base.py:58` | ok (C is public, so this is hygiene only) |

Cross-checks:

- [1] (Díaz-Sánchez et al., FGCS; local PDF `phase 1 data/New reports/Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls.pdf`, sha256 `73a210db…a7fc`), §3.2.1, PDF p.5, has the same algebra:
  - `chash_D(m,r,s) = (r − (y^e·g^s mod p)) mod q`, with `e = H(m,r)`;
  - collision `r′ = (chash + (g^{k′} mod p)) mod q`, `e′ = H(m′,r′)`, `s′ = k′ − e′x mod q`;
  - `p = k·q + 1`, typically `k = 2`.
  - [1]'s reference [36] is Ateniese & de Medeiros (SCN 2004, Springer 2005, pp. 165–179), PDF p.14.
  - Small differences in [1]: it writes `x ∈ Z*_p` and says r, s are "chosen randomly between 1 and q". The code uses `x ∈ [1, q−1]`.
- AdM primary source: IACR ePrint 2004/243. The abstract page confirms the title and authors and a DL-based single-trapdoor scheme. The PDF returned HTTP 403 on 4 Dec 2026, so **the scheme's exact theorem and model (ROM or not) are UNVERIFIED** from the primary source.
- An independent implementation reproduces the committed vectors for one root and two hops in every mode:
  - `tests/vectors/make_vectors.py` is pure Python and imports nothing from capauth, PyNaCl, cryptography or cbor2 (`make_vectors.py:1-5`);
  - it derives the MODP prime from π rather than pasting it (`make_vectors.py:112-128`);
  - tests: `tests/unit/test_vectors.py:18-68`.

### 4.2 Group instantiations

| | `ch-ec` | `ch-dl` |
|---|---|---|
| Group | prime-order subgroup of edwards25519, `q = 2^252 + 27742317777372353535851937790883648493`, `g = B` | order-q subgroup of RFC 3526 group 14, `p` 2048-bit safe prime, `q = (p−1)/2`, `g = 4` |
| Pointer | `chameleon/ec.py:12-29` | `chameleon/dl.py:11-37` |
| `g^k` | `crypto_scalarmult_ed25519_base_noclamp` | `pow(4, k, p)` (or `gmpy2.powmod` if `CAPAUTH_GMPY2=1`; the E3 run used `gmpy2: False`) |
| `y^e·g^s` | `crypto_core_ed25519_add(scalarmult_noclamp(e, y), base_noclamp(s))` | `y^e · 4^s mod p` |
| `F` | `H_q("capauth/F/v1", 32-byte point)` | `z mod q` (as in AdM and [1]) |
| Key validation | `len == 32` and `crypto_core_ed25519_is_valid_point` (canonical, on curve, main subgroup, not small order, so not the identity) | `len == 256`, `1 < y < p−1`, `y^q ≡ 1 (mod p)` |
| Import-time guard | refuses a libsodium that accepts `B + T₂` (order 2q) | asserts `4^q ≡ 1 (mod p)` |
| Guard pointer | `ec.py:37-39` | `dl.py:24-25` |
| Zero or identity handling | libsodium refuses a zero scalar or an identity result (`RuntimeError`), mapped to False | n/a |
| Zero handling pointer | `base.py:54-57` | |
| Wire sizes | `pk` 32 B, `auth`/`pop` 64 B | `pk` 256 B, `auth`/`pop` 512 B |
| Constant time | libsodium point ops; Python `int` arithmetic for `s = k − e·x` is not | Python `pow` and `int` arithmetic are not |
| Tests | `test_chameleon.py:78-86` (identity, order-8, 2q-mix, bad lengths) | `test_chameleon.py:89-95` (−y, 0, 1, p−1, p, lengths; Fermat checks on p and q) |

Session check: with libsodium 1.0.22, `ec.valid_pk(5B + T)` is False for T of order 2, 4 and 8, and the non-canonical "negative zero" identity encoding is rejected.

### 4.3 Randomness, nonces and key exposure

- All scalars use `secrets.randbelow` (CSPRNG via `os.urandom`, unbiased):
  - keygen `x`: `base.py:17`;
  - opening nonce `k`: `base.py:45`.
- All ids use `secrets.token_bytes(16)`:
  - `gid`: `grant.py:17-18`;
  - request `rid`: `enforcers/base.py:40`;
  - adapter `rid`: `tools/adapter_app.py:30`.
- `random` is imported only in corpus and identifier generation and spot checks (`eval/gen_corpus.py`, `eval/gen_crafted.py:31`, `eval/spotcheck.py`). It is never used in crypto (session grep).
- **Fixed-k path.**
  - `_open_with_k` (`base.py:37-41`) is called by `open_` with a fresh k (`base.py:45`).
  - Its only other callers are the vector and algebra tests: `tests/unit/test_vectors.py:62` and `tests/unit/test_chameleon.py:68` (session grep).
- **Key exposure.**
  - Many openings of one anchor with fresh uniform k: in AdM's claimed model these do not expose `x`. [1] p.5 states the same informally ("x cannot be isolated … due to k′").
  - For `ch-ec` with a hashed `F`, the argument is our own informal adaptation (SPEC §6.4, `docs/SPEC.md:353`).
  - **Reuse of k** across any two openings under the same `x` (same or different anchor, different `m`) reveals `x = (s₁−s₂)/(e₂−e₁) mod q`. Test `test_chameleon.py:63-70` asserts this algebra.
  - Ed25519 mode does not have this failure mode, because its nonces are deterministic.
  - Session sanity check: 2000 openings of one (anchor, m) gave 2000 distinct `r`.
- **Third-party malleability.**
  - Unreduced `r + q` or `s + q` variants are rejected in both groups (session check; `test_chameleon.py:50-60`).
  - A different valid `s` for the same `r` would need an `F` collision.
  - Re-randomised openings exist only for a party that knows `x`.

### 4.4 What the anchor construction is, structurally (no security claim)

- `C = Anchor(g)` is a public constant fixed by the signed (or opened) grant. Every hop and every PoP is a fresh opening of `C` to a new `m`.
- No party ever opens an original `(m, r, s)` triple. This differs from [1] Eq. 1, where the attester signs `chash‖r‖s` for an initial message (SPEC §6.4 "What we changed", `docs/SPEC.md:348-351`).
- Functionally, an opening is a Schnorr-type proof of knowledge of `x` bound to `m`: `r − C` plays the role of `F(R)`, and `e` is a hash of `(m, r)`. This is an observation about the shape of the scheme only. It is not a proof. See finding F3 for the framing question this raises.
- Anchors are hash-derived, so a delegator cannot pre-compute an opening for its child. The child's anchor depends on the child's `pk`, whose `x` the delegator does not know (SPEC `docs/SPEC.md:315-321`).
- The anchor's binding to `gid` is defence in depth: the opened message already contains `par` (hop) or the whole chain (PoP).

## 5. Macaroon mode (SPEC §6.5, `docs/SPEC.md:382-392`)

| Item | Code | Pointer |
|---|---|---|
| Root tag | `HMAC(k_root, MAC_ROOT ‖ enc(g_0))` | `chains/macaroon.py:20-21,26-27` |
| Hop tag | `HMAC(tag_{i−1}, MAC_HOP ‖ enc(g_i))`. The minter uses the parent's leaf tag as the HMAC key. | `macaroon.py:22-23,29-31` |
| What travels | **only the leaf tag**; earlier links carry `auth = b""` | `macaroon.py:1-5,31,34`; DECISIONS #6 (SPEC §4.4 says every link carries a tag; **SPEC/code disagreement, marked "propose" by the team**) |
| Verify | `bool(k_root)`, all non-leaf auths empty, `compare_digest(leaf, recomputed)` | `macaroon.py:33-35`; empty-key test `test_chains.py:150-152` |
| Root vs hop error | a length-1 chain gives `E_SIG_ROOT`; deeper chains give `E_HOP_AUTH` (`verify_root` returns True when `len > 1`) | `macaroon.py:37-42`; DECISIONS #6 |
| Holder key / PoP | `agt.pk` must be `b""`; `verify_pop` always returns True | `macaroon.py:14-18,44-48` |
| Allowlist | added only for macaroon conditions | `eval/harness.py:67` |

What the mode does **not** give:

- **No holder binding.** Anyone holding the leaf tag can use it and can extend it. Session check: a child minted with `sk=None` and an arbitrary `agt.id` verifies.
- **No request integrity.** `call`, `rid`, `ts` and `aud` are unbound: conformance cases `captured-fresh-rid`, `missing-pop` and `foreign-pop` expect `OK` (`gen_crafted.py:339,353-354`).
- **`agt.id` is unauthenticated free text**, so per-agent attribution in the audit log is not cryptographic.
- **The broker holds `k_root`** and can mint any grant. There is no third-party verifiability.

## 6. Proof of possession vs RFC 9449 DPoP

Source: local copy `research_phase2/01_literature/papers/2023_Fett_DPoP_RFC9449.txt` (sha256 `3842c58e…4e13`), section numbers as printed there.

| Bound element | DPoP (RFC 9449) | CapAuth PoP (ed25519, ch-ec, ch-dl) | CapAuth pointer |
|---|---|---|---|
| Holder key | `jwk` in the JOSE header (§4.2); the token is bound via `cnf.jkt` = SHA-256 JWK thumbprint (§6, §6.1); check 12 (§4.3) | leaf `agt.pk`, carried in the issuer- or delegator-authenticated grant; PoP verified under `grants[-1].agt.pk` | `decide.py:119`; `chains/*.py` `verify_pop` |
| Token or credential | `ath` = SHA-256 of the access token (§4.2) | whole chain: every grant and every `auth` byte string, inside `enc(Req\pop)` | `enforcers/c4_capability.py:41-42`; grant shape `grant.py:81-99` |
| Request target or method | `htm`, `htu` without query or fragment (§4.2; checks 8–9 in §4.3) | normalised `call = {tool, op, res, args}` | `grant.py:47-50`; SPEC §4.2 |
| Request body or arguments | **not covered** (§4.2 last paragraph; §11.7) | **covered**: `args` are inside `call` | same |
| Audience | implicit in `htu` | `aud` is signed; D2 requires `req.aud` and every `g.aud` to equal `broker_id` | `decide.py:80-82` |
| Freshness | `iat` within a window (§4.3 item 11, §11.1); optional server `nonce` (§8, §9, §11.3) | `ts` is signed; `|ts − t| ≤ 30 s`; **no server-provided nonce** | `decide.py:84-85`; `config.yaml:4` (`clock_skew_ms: 30000`) |
| Unique id or replay | `jti` (≥ 96 bits); the server "can store" it (§11.1) | `rid` (128 bits), **mandatory**: seen-check at D7, atomic insert at D11, window 120 s ≥ 2 × skew enforced at construction. The cache is in memory only (finding F1). | `decide.py:100-102,121-122`; `broker/nonce_cache.py:11-23`; `c4_capability.py:21-22` |
| Type or domain separation | `typ = dpop+jwt` (§4.2, §11.5) | `capauth/req/v1` prefix | `encoding.py:8` |
| Algorithm | asymmetric only, not `none` (§4.2, §11.6) | `alg` inside every signed grant; allowlist; one `alg` per chain; macaroon has no PoP | `decide.py:103-106` |
| Pre-generation | possible without a server nonce (§11.2) | a key holder can choose `ts`. The proof is usable only within ±30 s of that `ts` and before the grant's `exp` (policy `ttl_s`, default `grant_ttl_s: 300`). | `decide.py:84-87`; `capauth/policy.py:67`; `config.yaml:3`; `enforcers/c4_capability.py:30` |
| Untrusted code in the client | §11.4: it can create valid proofs while the client is online | **analogous**: the runtime signs whatever the model proposes (SPEC §2, `docs/SPEC.md:37`), so an injected in-scope call carries a valid PoP. This is E7 residual risk. | `agent/runtime.py:58-67` |
| Key confirmation format | JWK thumbprint | the raw key sits in the grant (32 B or 256 B), so no thumbprint indirection is needed | `grant.py:69-71` |

## 7. Revocation snapshots (D4)

- **Format.** `enc({body: enc({seq, as_of, gids}), sig: Ed25519(sk_iss, "capauth/rev/v1" ‖ body)})` (`broker/revocation.py:15-17`).
- **Accept rule.**
  - The signature verifies under the pinned issuer key.
  - `seq` is strictly increasing.
  - `|as_of − t| ≤ skew`.
  - The view age counts from `min(as_of, t)`.
  - Pointer: `revocation.py:28-42`; tests `test_broker.py:120-131`.
- **D4.** A view that is `None`, or older than `max_staleness_ms` (push 2000 ms; poll 2 × interval; ttl: none), gives `E_REVOCATION_STALE` (`decide.py:88-93`; `eval/harness.py:34-38`).
- **Endpoint.** HTTP `/revoke` accepts any body, but only a correctly signed, newer snapshot is applied (`broker/app.py:55-58`). The fail-closed path is tested over HTTP (`test_broker.py:312-335`).
- **Replay harness.** It uses `fresh_view` (a view rebuilt from the issuer's set at every `t`, `eval/harness.py:49-50`), so replay never exercises snapshot transport. E5 does (`bench/e5_revocation.py`).

## 8. Broker → adapter MAC (SPEC §8, `docs/SPEC.md:485-491`)

- **Header.** `b64(HMAC-SHA256(k_ba, "capauth/mac/v1" ‖ enc(call) ‖ ts_u64be ‖ rid16))` (`tools/adapter_app.py:24-25`). `enc(call)` is self-delimiting canonical CBOR, and `ts` and `rid` are fixed width, so the concatenation is unambiguous.
- **Broker side.** Draws its own fresh `ts` and `rid`, not the agent's (`adapter_app.py:28-31`; `broker/app.py:27`; DECISIONS #20).
- **Adapter order of checks** (`adapter_app.py:41-60`):
  1. header present;
  2. body decodes and has exactly 3 keys; `check_call`;
  3. 16-byte `rid`;
  4. `b64decode(validate=True)`;
  5. `hmac.compare_digest`;
  6. `|now − ts| ≤ 30 s`;
  7. `rid` cache (60 s).
  - All parse errors map to `A_MAC_BAD`.
- **A11 cases** (`gen_crafted.py:424-440`; G3 gate over a real port `eval/gates.py:60-78`): no MAC, random-key MAC, garbage header, replayed MAC, and the MAC moved to another call, `ts` or `rid`.

## 9. Order of crypto checks in `decide()` (SPEC §7)

| Step | Check | Pointer |
|---|---|---|
| D1 | size ≤ 64 KiB, chain ≤ 5 links, canonical CBOR, exact shape | `decide.py:55-65`; `grant.py:7-8,63-99` |
| D2 | audience | `decide.py:80-82` |
| D3 | skew and time window | `decide.py:83-87` |
| D4 | revocation view freshness and set | `decide.py:88-93` |
| D5 | Eq. 4′ chain link, depth, attenuation (on unauthenticated fields; cheapest first by design) | `decide.py:94-96`; `delegate.py:13-28` |
| D6 | scope | `decide.py:97-99` |
| D7 | nonce seen | `decide.py:100-102` |
| D8 | single allowed `alg`, known `kid`, root `auth` | `decide.py:103-112` |
| D9 | every `agt.pk` valid, then hops | `decide.py:113-117` |
| D10 | PoP | `decide.py:118-120` |
| D11 | atomic `rid` insert (only allowed requests consume a `rid`) | `decide.py:121-122` |

- Any exception gives `E_INTERNAL` (`enforcers/base.py:49-56`; HTTP wrapper `broker/app.py:49-53`).
- `Decision.allow` is derived from `reason == "OK"` (`decide.py:30-33`).

## 10. Keys, custody and who can reach them

| Secret | Generated | Stored | Used by | Can the model reach it? | Pointer |
|---|---|---|---|---|---|
| Issuer Ed25519 seed | `init_secrets` (`secrets.token_bytes(32)`) | `secrets/issuer.key`, mode 0600, dir 0700, gitignored | `Issuer._sk` (roots, snapshots) | no | `keys.py:30-56`; `issuer.py:10-13`; `.gitignore:8` |
| `k_root` (macaroon) | same | `secrets/macaroon.key` | issuer **and** broker (`TrustedIssuer.k_root`) | no | `issuer.py:16-18`; `grant.py:11-14` |
| `k_ba` | same | `secrets/ba.key` | broker `Gateway`, `Adapter` | no | `broker/app.py:16-18`; `adapter_app.py:37-38` |
| `c2.key`, `c3.key` | same | `secrets/` | C2/C3 bearer conditions (`compare_digest`) | no | `eval/harness.py:46`; `enforcers/c2_bearer.py:18`; `enforcers/c3_scoped.py:29` |
| Agent key (ed25519 `sk`; ch-* trapdoor `x`) | per agent instance, `MODES[alg].keygen()` | `AgentKeys.sk` in runtime memory; `repr` hides it | the holder only: it opens its own anchor or signs | no (prompts carry only policy prose, the task and tool outputs) | `enforcers/base.py:29-31`; `keys.py:21-27`; `agent/runtime.py:39-53` |

Who holds the trapdoor for each anchor (ch-*):

- `Anchor(g_0)`: the orchestrator's `x_0`. It opens this anchor for the worker's child grant and for its own PoPs.
- `Anchor(g_1)`: the worker's `x_1`, used for PoPs only. Workers are never offered `delegate` (`agent/runtime.py:84`).
- The issuer and the broker never hold any `x`. The broker sees `y` only.
- The macaroon "secret" held by an agent is the leaf tag itself (bearer).

Process reality:

- In replay, live runs, tests and the demo, the issuer object, broker, adapters and all agent keys live in **one Python process**:
  - `Harness` loads every secret (`eval/harness.py:44-46`);
  - the C4 enforcer holds the `Issuer` (`enforcers/c4_capability.py:18-25`).
- Separate HTTP processes or ports exist only in the E4/E5 benches, the G3 bypass gate and the demo.
- The LLM runs in Ollama, a separate process, and receives no keys or grants.
- The files tool is confined to `sandbox/fs` with realpath checks (`tools/impl/files.py:7-13`; test `test_tools.py:40-49`), so no tool can read `secrets/`.
- SPEC §6.6 calls this "simulated isolation" (`docs/SPEC.md:398`).

## 11. The four C4 credential modes compared

Sizes are measured from the committed vectors: three grants (root + 2 hops), same scopes, `tests/vectors/*.json`, computed in session. Times are E3 medians from `results/20261129-1310-e6b0d11/tables/e3.csv`: commit `e6b0d11`, M3 Max, `gmpy2: False`, n = 1000 (n = 100 for `ch-dl`).

| | ed25519 | ch-ec | ch-dl | macaroon |
|---|---|---|---|---|
| Root authenticated by | issuer Ed25519 | issuer Ed25519 | issuer Ed25519 | `HMAC(k_root)` (tag travels only if the root is the leaf) |
| Hop authenticated by | parent holder's Ed25519 signature | parent holder's opening of `Anchor(parent)` | same as ch-ec | HMAC chained on the parent's tag (anyone holding the parent tag) |
| Holder binding (PoP) | Ed25519 over `REQ‖enc(Req\pop)` | opening of `Anchor(leaf)` | same as ch-ec | **none** |
| What PoP binds | holder, call + args, chain, aud, ts, rid | same | same | nothing |
| Who can mint a child | holder of the parent `sk` | holder of the parent `x` | holder of the parent `x` | anyone with the parent's leaf tag; also the broker (holds `k_root`) |
| Verifier needs | issuer `pk` | issuer `pk` | issuer `pk` | `k_root` (symmetric, broker only) |
| `pk` per grant | 32 B | 32 B | 256 B | 0 B |
| `auth` per hop | 64 B | 64 B | 512 B | 0 B, except 32 B at the leaf |
| `pop` | 64 B | 64 B | 512 B | 0 B |
| Request size, 3 grants | 1413 B | 1407 B (shorter `alg` string) | 3429 B | 1090 B |
| Mint one hop, depth 1 / 4 (µs) | 54.2 / 68.8 | 51.9 / 63.4 | 22 719 / 22 531 | 30.8 / 46.0 |
| `decide` warm, depth 0 / 4 (µs) | 189.8 / 841.5 | 196.6 / 906.8 | 78 348 / 385 284 | 82.2 / 288.6 |
| Nonce for signing | deterministic (RFC 8032) | random k per opening (`secrets`) | random k per opening | n/a |
| Assumptions | Ed25519 EUF-CMA via OpenSSL; agent keys in the prime-order subgroup (point check) | DL in the edwards25519 prime-order subgroup; SHAKE256 / SHA-512 behaving as random oracles (hashed `F`, **informal**, SPEC `:353`); fresh uniform k | DL in the MODP-2048 order-q subgroup (security level: see finding F15, UNVERIFIED); `F(z) = z mod q` as in AdM; fresh uniform k | HMAC-SHA256 is a PRF; `k_root` secret at issuer and broker; **no bearer protection** |
| Decision equivalence | P3: the three asymmetric modes give equal `(allow, reason)` (`tests/property/test_decisions.py:106-120`) | same | same (200 examples) | differs by design on the holder-binding family (`gen_crafted.py:339,353-354`) |

Footnote: C2 and C3 are not C4 modes. C2 compares the raw bearer key, and C3 compares an HMAC tag over its scope body. Both use `compare_digest` (`enforcers/c2_bearer.py:18`; `enforcers/c3_scoped.py:17,29`).

## 12. Construction correct vs composition secure

Checked by tests or session runs (construction):

- the SPEC §6.4 equations (vector reproduction by an independent implementation);
- AdM correctness: 3 openings of one anchor; tampered message, anchor, key or auth bits fail; random `(r, s)` fails; non-canonical openings are rejected; invalid keys are rejected;
- Ed25519 chain tamper, non-holder and swap cases;
- the macaroon empty key;
- MAC formula and whole-tag comparison;
- strict CBOR;
- reason codes in SPEC order;
- conformance A5–A11 per mode;
- P1–P5.

Session runs:

- `pytest -q` on `test_chameleon, test_chains, test_vectors, test_encoding, test_grant, test_broker, test_tools` and `tests/conformance`: **622 passed, 2 skipped**. The two skips are the macaroon "replace empty auth with empty auth" cases (`test_chains.py:60`).
- `tests/property/test_decisions.py` and `tests/property/test_subset.py` at the default N = 10 000: **71 passed in 294 s**.

Assumed or argued only (composition):

- the unforgeability of ch-* openings (AdM theorem UNVERIFIED from the primary source; ch-ec informal);
- that keys never leave the runtime (process co-location, §10);
- the nonce caches surviving the attack window (they do not survive a restart: finding F1);
- monotonic clocks (finding F2).

Out of scope by SPEC §2:

- timing side channels (the ch-dl and scalar arithmetic are not constant time);
- DoS (ch-dl costs ~385 ms per decide at depth 4 for any holder of a valid chain);
- runtime compromise.

What the crypto never gives: whether a call is what the principal intended. PoP proves only that the runtime holding the key sent it (§6, last rows).
