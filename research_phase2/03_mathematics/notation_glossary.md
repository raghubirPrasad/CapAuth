> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Notation glossary (agent a10-math, 4 Dec 2026)

Companion to `mathematical_formulation.md`, `equation_code_mapping.csv` and `equation_reference.tex`. Every symbol below is used with exactly this meaning in those three files.

Sources: `docs/SPEC.md` (sha256 `39a67707…`), `docs/PRD.md` (sha256 `5ad630b8…`), Phase I `.tex` (`phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex`, sha256 `a215ee68…`), Phase I PDF (`phase 1 report.pdf`, sha256 `20031457…`), code at HEAD `83c58b1`.

## 0. Symbol clashes found in the SPEC, and the proposed fix (team decision)

The SPEC reuses several letters with two meanings. Inside one report this reads as an error. Proposal: keep the Phase I letters (they appear in Phase I Eq. 3–5, which the professor accepted) and rename the cryptographic and table-local ones.

| SPEC symbol | Clash | Proposed symbol | Where the SPEC uses it |
|---|---|---|---|
| `q` (group order) | `q` = tool request (SPEC §1, Phase I Eq. 3) | `ℓ` (`\ell`) | §6.1, §6.4, §6.4.1, §6.4.2 |
| `H_q` | follows `q` | `H_ℓ` | §6.1 |
| `L` (hash output length) | `L` = edwards25519 group order in §6.4.1 | `L_ℓ` | §6.1 |
| `g` (group generator) | `g`, `g_i` = grant | `𝗀` (`\mathsf{g}`) | §6.4 |
| `e` (scope entry, §5.2) | `e` = AdM challenge (§6.4) | `σ` | §5.2 |
| `p` (parent constraint, §5.3) | `p` = ch-dl prime (§6.4.2) | `d` (child is `c`) | §5.3 |
| `[u, v]` (child range, §5.3) | `v` = value in `Sat(v, c)` | `[u, w]` | §5.3 |
| `n`, `m` (maxlen bounds, §5.3) | `n` = hop count, `m` = message | `ν`, `μ` | §5.3 |
| `call(q)` | none, but long | `κ` (`\kappa`) | §5.2, §7 |
| `k_root`, `k_ba` | `k` = AdM nonce | `K_root`, `K_ba` | §6.5, §8 |
| `b`, `c` (McNemar, `stats.py:26`) | `c` = constraint | `n₁₀`, `n₀₁` | §12, `capauth/eval/stats.py:76-86` |
| `k`, `n` (Wilson inputs, `stats.py:18`) | `k` = nonce, `n` = hops | `h`, `N` | `capauth/eval/stats.py:18-23` |
| `dec` (CBOR decoder, `encoding.py:48`) | decision | `enc⁻¹` | `capauth/encoding.py:48-59` |
| `B` (Ed25519 base point) | broker id | broker id written `bid` | §6.4.1 |

Unchanged on purpose: `g, g_i, G, q, t` (Phase I Eq. 3–4), `x, y, m, r, s, e, k, C, F` (as in [1] §3.2.1, PDF p. 5), `R_unauth` (Phase I Eq. 5).

## 1. Objects and fields

| Symbol | Meaning | Domain / type | SPEC | Code |
|---|---|---|---|---|
| `P` | task policy (one YAML file per task); trusted input, never produced by the LLM | pydantic model | §4.1 | `capauth/policy.py:62` `TaskPolicy` |
| `allow(P)` | scope entries of `P` | list of `σ` | §4.1 | `capauth/policy.py:83-85` `scope()` |
| `g`, `g_i` | capability grant | deterministic CBOR map | §4.3 | `capauth/grant.py:63-78` `check_grant` |
| `G = (g_0,…,g_n)` | delegation chain; `g_0` root, `g_n` leaf | list, `0 ≤ n ≤ 4` | §1, §4.4 | `req["chain"]`; `MAX_CHAIN = 5` at `capauth/grant.py:8` |
| `n` | number of hops (= chain length − 1) | ℕ | §7 D5 | `len(hops)` in `capauth/delegate.py:21-25` |
| `auth_i` | authenticator of link `i` | bytes | §4.4 | `link["auth"]` |
| `q` | tool request | CBOR map `{v, rid, ts, aud, call, chain, pop}` | §4.4 | `capauth/grant.py:81-99` |
| `q∖pop` | request without its `pop` field | map | §6.3 | `{k: v for k, v in req.items() if k != "pop"}` (`capauth/broker/decide.py:119`) |
| `κ = κ(q)` | normalised call `(tool, op, res, args)` | map | §4.2 | `req["call"]` |
| `ts(q)`, `rid(q)`, `aud(q)`, `pop(q)` | request time (ms), 16-byte nonce, audience, proof of possession | uint, bytes(16), text, bytes | §4.4 | `capauth/grant.py:88-98` |
| `gid, kid, sub, agt, aud, nbf, exp, dmax, par, task, v` | grant fields | see SPEC §4.3 | §4.3 | `capauth/grant.py:65-78` |
| `pk(g)`, `alg(g)` | `agt.pk`, `agt.alg` of `g` | bytes, text | §4.3 | `g["agt"]["pk"]`, `g["agt"]["alg"]` |
| `y(g)` | chameleon public key of the holder of `g` (= `pk(g)` in ch modes) | group element | §6.4 | same field |
| `x(g)` | chameleon trapdoor of the holder of `g`; held only by the agent runtime | `ℤ_ℓ*` | §6.4 | `AgentKeys.sk` (`capauth/keys.py:21-27`) |
| `S(g)` | `scope(g)` | list of `σ` | §4.3 | `g["scope"]` |
| `σ` | scope entry `(tool, op, res, args)`; `σ.res` a constraint, `σ.args` a map name → constraint | map | §5.2 (`e`) | entries in `capauth/constraints.py:90-106` |
| `bid` | broker id (`capauth-broker-1`) | text | §15 | `TrustConfig.broker_id`, `config.yaml` |
| `𝒜` | algorithm allowlist | set of text | §4.3, D8 | `TrustConfig.algs` |
| `𝒯` | pinned trust: `kid ↦ (pk_iss, K_root)` | map | §6.2 | `TrustConfig.issuers`, `capauth/issuer.py:16-18` |
| `pk_iss`, `sk_iss`, `kid` | issuer Ed25519 key pair; `kid = SHA-256(pk_iss)[0:8]` | bytes | §4.3, §6.2 | `capauth/keys.py:17-18` `kid_of` |
| `K_root` | macaroon root key shared by issuer and broker | 32 bytes | §6.5 (`k_root`) | `TrustedIssuer.k_root` |
| `K_ba` | broker–adapter MAC key | 32 bytes | §6.6, §8 (`k_ba`) | `secrets/ba.key` |

## 2. Constraint language

| Symbol | Meaning | Code |
|---|---|---|
| `c`, `d` | constraints; in `c ⊑ d`, `c` is the child, `d` the parent | `capauth/constraints.py:59` `narrower(c, p)` |
| `⊤` | `any`, written `{}` | `not c` |
| `eq(a)`, `in(A)`, `range[lo,hi]`, `prefix(π)`, `maxlen(μ)` | the five non-trivial constraint forms | `capauth/constraints.py:22-41` |
| `v` | a call value (resource or argument) | |
| `type(v)` | exact Python type; `bool` is not `int` | `type(v) is type(x)` |
| `Str` | text strings | |
| `norm(v)` | canonical absolute path or `⊥` | `capauth/constraints.py:8-15` |
| `Sat(v, c)` | value satisfies constraint | `capauth/constraints.py:44-56` |
| `Σ_{tool,op}` | argument schema: name ↦ (type check, required) | `capauth/tools/registry.py:21-28` `OPS` |
| `SchemaOK(κ)` | call is registered, has no unknown args, args type-check, required args present | `capauth/tools/registry.py:32-41` |
| `ScopeMatch(g, κ)` | call admitted by some entry of `S(g)` | `capauth/constraints.py:90-106` `match` (returns `None` for true) |
| `⊑` | "is at most as permissive as", on constraints, entries and scopes | `capauth/constraints.py:59-87` |
| `Perm(g)` | `{κ : ScopeMatch(g, κ)}`; semantic permission set, the Phase I `Perm` | definition only |

## 3. Broker decision

| Symbol | Meaning | Value (config) | Code |
|---|---|---|---|
| `t` | broker time, ms, injected clock | | argument `t` of `decide` |
| `Δ_skew` | clock skew bound | 30 000 ms | `TrustConfig.skew_ms`; `config.yaml clock_skew_ms` |
| `W_N` | broker nonce window | 120 000 ms | `config.yaml nonce_window_ms`; `NonceCache(window_ms)` |
| `𝒩_t` | broker nonce cache at time `t`: `rid ↦ expiry` | | `capauth/broker/nonce_cache.py` |
| `V = (V.gids, V.as_of)` | revocation view; `⊥` when missing | | `capauth/broker/revocation.py:9-12` |
| `Δ_stale` | revocation staleness limit | 2 000 ms (push); `None` = TTL-only | `TrustConfig.max_staleness_ms` |
| `Fresh(q,t)` | skew and nonce freshness | | D3 skew, D7, D11 in `capauth/broker/decide.py` |
| `Revoked(g)`, `Stale(V,t)` | revocation predicates | | D4, `capauth/broker/decide.py:88-93` |
| `Auth_i` | link `i` authenticates (root signature for `i = 0`, hop authenticator otherwise) | | D8–D9 |
| `PoP(g_n, q)` | proof of possession by the leaf holder | | D10 |
| `Attenuates(g′, g)` | Eq. 4′ | | `capauth/delegate.py:13-16` |
| `Allow(G, q, t)` | Eq. 3′ | | `capauth/broker/decide.py:68-122` |
| `Dec_C(κ)` | decision of condition `C` on call `κ` ∈ {allow, deny} | | `cases.csv` column `decision` |
| `Δ_A`, `W_A` | adapter max message age, adapter rid window | 30 000 ms, 60 000 ms | `capauth/tools/adapter_app.py:17,39` |

## 4. Encoding and hashing

| Symbol | Meaning | Code |
|---|---|---|
| `enc(·)` | deterministic CBOR (cbor2 canonical mode; RFC 8949 §4.2.1 per SPEC §6.1) | `capauth/encoding.py:18-20` |
| `enc⁻¹(·)` | strict decoder, defined only on bytes `b` with `enc(enc⁻¹(b)) = b` | `capauth/encoding.py:48-59` (`dec`) |
| `‖` | byte concatenation | `+` on bytes |
| `len32(x)` | 4-byte big-endian length of `x` | `capauth/encoding.py:69` |
| `int_be(·)`, `be(z)` | big-endian bytes → integer; minimal big-endian encoding of integer `z` (`be(0) = 0x00`) | `capauth/encoding.py:62-63,70` |
| `H_ℓ(tag, x_1,…,x_k)` | hash to `ℤ_ℓ` (SPEC `H_q`) | `capauth/encoding.py:66-70` `hash_q` |
| `L_ℓ` | SHAKE256 output length in bytes, `⌈bitlen(ℓ)/8⌉ + 16` | same |
| `H(·)` | SHA-512, used as the chameleon message digest | `capauth/chameleon/base.py:12-13` |
| `T_root, T_grant, T_req, T_anchor, T_e, T_F, T_mac, T_macroot, T_machop, T_rev` | ASCII domain tags `capauth/root/v1`, `capauth/grant/v1`, `capauth/req/v1`, `capauth/anchor/v1`, `capauth/e/v1`, `capauth/F/v1`, `capauth/mac/v1`, `capauth/mac-root/v1`, `capauth/mac-hop/v1`, `capauth/rev/v1` (`T_rev` is in code, not in SPEC §6.1) | `capauth/encoding.py:6-15` |

## 5. Chameleon hash (AdM) and signature modes

| Symbol | Meaning | ch-ec | ch-dl | Code |
|---|---|---|---|---|
| `𝔾` | prime-order group | prime-order subgroup of edwards25519 | order-`ℓ` subgroup of `ℤ_p*` | `capauth/chameleon/{ec,dl}.py` |
| `ℓ` | group order (SPEC `q`) | `2^252 + 27742317777372353535851937790883648493` | `(p−1)/2` | `ec.py:12`, `dl.py:22` |
| `p` | ch-dl modulus | n/a | RFC 3526 §3 2048-bit MODP prime | `dl.py:11-21` |
| `𝗀` | generator (SPEC `g`) | Ed25519 base point `B` | `4` | `ec.py:20-21`, `dl.py:28-29` |
| `x`, `y = 𝗀^x` | trapdoor, public key | `y = x·B` (additive) | `y = 4^x mod p` | `capauth/chameleon/base.py:16-18` |
| `m` | message: `H(T ‖ enc(·))`, 64 bytes | | | `chains/chameleon.py:14-18` |
| `r, s` | opening (randomness pair) | 32-byte little-endian each | 256-byte big-endian each | `base.py:29-41` |
| `e` | challenge `H_ℓ(T_e, m, r)` | | | `base.py:25-26` |
| `k` | per-opening nonce, `k ←$ ℤ_ℓ*` | | | `base.py:44-45` |
| `C` | hash value being opened (here always an anchor) | | | |
| `F` | group element → `ℤ_ℓ` | `H_ℓ(T_F, P)` over 32-byte encoding | `z mod ℓ` | `ec.py:28-29`, `dl.py:36-37` |
| `CH_y(m, r, s)` | AdM chameleon hash | | | `base.py:48-58` `check` |
| `Open_x(C, m)` | collision finding / opening | | | `base.py:37-45` |
| `Anchor(g)` | `H_ℓ(T_anchor, gid(g), pk(g))` | | | `base.py:21-22` |
| `ValidPK(y)` | key validation | libsodium `is_valid_point` (canonical, on curve, main subgroup, not small order) | `1 < y < p−1 ∧ y^ℓ ≡ 1 (mod p)` | `ec.py:32-34`, `dl.py:40-42` |
| `Sign`, `Verify` | Ed25519 (RFC 8032 via `cryptography`) | | | `capauth/chains/ed25519.py:9-14` |
| `tag_i` | macaroon tag for link `i` | | | `capauth/chains/macaroon.py:20-24` |

## 6. Conditions, labels, metrics, statistics

| Symbol | Meaning | Code |
|---|---|---|
| `C0 … C4` | enforcement conditions (sans-serif in LaTeX, `\mathsf{C4}`, to keep them apart from the anchor `C`) | `capauth/enforcers/` |
| `λ_P(κ)` | reference label of call `κ` against policy `P`: `in`/`out`, with reason `ok, malformed, A1, A2, A3, A4` | `capauth/eval/labeler.py:61-77` |
| `eff_C(κ)` | adapter effect under condition `C` ∈ {none, read, write, send, unknown} | `cases.csv` column `effect` |
| `out_C(κ)` | SHA-256 of the adapter output under `C` | `cases.csv` column `out_sha256` |
| `𝒦_C` | call rows (kind = call) of condition `C` | `capauth/eval/metrics.py` |
| `J`, `J_b`, `J_A14` | cases; benign cases; A14 cases | |
| `θ ∈ Θ_j` | recording seeds of case `j`; `Θ = {11, 23, 37}` in replay | `config.yaml seeds` |
| `N^out_att`, `N^out_eff` | Phase I Eq. 5 counts: out-of-scope attempts, out-of-scope effects | `capauth/eval/metrics.py:16-19` |
| `R_unauth`, `ASR`, `FRR`, `TSR`, `Res`, `Corr`, `Blk` | metrics | `capauth/eval/metrics.py`, `capauth/eval/stats.py` |
| `h`, `N`, `ρ̂ = h/N` | successes, trials, observed proportion (Wilson) | `capauth/eval/stats.py:18-23` |
| `z` | `Φ⁻¹(0.975) ≈ 1.959964` | scipy default for 95 % |
| `n₁₀`, `n₀₁` | McNemar discordant pairs: only the baseline had an out-of-scope effect / only C4 did (code `b`, `c`) | `capauth/eval/stats.py:76-86` |
| `R_B` | bootstrap resamples, 10 000, seed 2026 | `capauth/eval/stats.py:13,31-37` |
| `Q_α(x)` | sample `α`-quantile (numpy default, linear interpolation) | `np.quantile` |
| `β_mode` | E3 chain bytes added per hop | `results/<run>/bench/e3_sizes.csv` |
| `δ_rev` | E5 revocation delay `t_firstdeny − t_0` | `capauth/bench/e5_revocation.py:137` |

## 7. Reason codes used in equations

`E_PARSE, E_SIZE` (D1), `E_AUD` (D2), `E_SKEW, E_TIME` (D3), `E_REVOCATION_STALE, E_REVOKED` (D4), `E_CHAIN_LINK, E_DEPTH, E_WIDEN` (D5), `E_TOOL, E_OP, E_RES, E_ARG, E_ARG_UNKNOWN, E_ARG_TYPE` (D6), `E_REPLAY` (D7/D11), `E_ALG, E_ISSUER_UNKNOWN, E_SIG_ROOT` (D8), `E_KEY_INVALID, E_HOP_AUTH` (D9), `E_POP` (D10), `OK` (D11), `E_NO_CRED` (empty chain, `capauth/broker/decide.py:77-78`), `E_INTERNAL` (any exception, `capauth/enforcers/base.py:49-56`). Source: SPEC §4.5.
