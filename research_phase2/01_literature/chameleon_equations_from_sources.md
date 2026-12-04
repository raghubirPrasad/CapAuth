> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Chameleon-hash equations: sources vs SPEC §6.4 vs code

Agent a02c-lit-crypto, 4 Dec 2026. Repo HEAD 83c58b1. SPEC is `docs/SPEC.md` v0.4. Code pointers are `file:line` at HEAD.

## 0. Sources and what was actually read

| Key | Source | Access | Local file (sha256 prefix) | Page convention used below |
|---|---|---|---|---|
| KR | Krawczyk & Rabin, "Chameleon Signatures", NDSS 2000 | Full text read (rendered page images; the PDF text layer is garbled) | `research_phase2/01_literature/papers/2000_Krawczyk_ChameleonSignatures.pdf` (c7cc2dfd…) from `https://www.ndss-symposium.org/wp-content/uploads/2017/09/Chameleon-Signatures-paper-Hugo-Krawczyk.pdf` | printed page numbers 1-12 (= PDF pages) |
| AdM | Ateniese & de Medeiros, "On the Key Exposure Problem in Chameleon Hashes", SCN 2004, LNCS, pp. 165-179 (Crossref: issued 2005, DOI 10.1007/978-3-540-30598-9_12) | **Full text NOT accessible from this machine.** eprint.iacr.org/2004/243.pdf returned HTTP 403; Springer redirects to login; the Sapienza IRIS record (hdl 11573/431411) returned 403; OpenAlex lists no open full text. Only the ePrint abstract page was read. | none | n/a |
| [1] | Díaz-Sánchez, Almenarez-Mendoza, Campo-Vázquez, García-Rubio, "Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls", FGCS 176 (2026) 108227 | Full text read. Open access under CC BY 4.0 (p.1); quotes below are short excerpts, "..." marks cuts | `phase 1 data/New reports/Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls.pdf` (73a210db…) | journal page numbers 1-15 (= PDF pages) |
| DNS | Diaz-Sanchez, Almenarez, Campo, García-Rubio, Sherratt, "Beyond PKI: a DNSSEC delegation approach for scalable dynamic credential management in IoT", IEEE IoT-J 12(21) 45663-45679 (2025) | Full text read (author accepted manuscript) | `phase 1 data/papers/02_beyond_pki_dnssec_delegation_author_accepted_manuscript.pdf` (6ffa4c2b…) | **manuscript** page numbers printed in the header ("IEEE INTERNET OF THINGS (IOT) JOURNAL n"); manuscript p.n = PDF p.n+2 |
| DSSS19 | Derler, Samelin, Slamanig, Striecks, NDSS 2019 (policy-based chameleon hashes) | Full text read (only for the definitions it gives) | `research_phase2/01_literature/papers/2019_Derler_PolicyBasedChameleonHash.pdf` (2beb7d12…) | printed page numbers |

Consequence: every statement below of the form "AdM writes X on page Y" is **UNVERIFIED**. What can be verified is (a) what [1] writes and attributes to its refs [36,37], and (b) what the AdM ePrint abstract page says.

## 1. Which construction does CapAuth use?

- SPEC §6.4 (l.299) names it "the Ateniese–de Medeiros (AdM) key-exposure-free chameleon hash" and says [1] §3.2.1 p.5 writes it "in exactly the form below".
- [1] p.5 (right column, §3.2.1 "Chameleon hashes", which continues from the bottom of the left column) introduces it as a discrete-log chameleon hash "that is resistant to private key exposure [36,37]", using two random numbers to protect the private key `x`, written `chash_D(m, r, s)`.
  - [1] ref [36] = Ateniese & de Medeiros, SCN 2005 proceedings, pp. 165-179 ([1] p.14). [1] ref [37] = Camenisch, Derler, Krenn, Pöhls, Samelin, Slamanig, "Chameleon-hashes with ephemeral trapdoors", PKC 2017, pp. 152-182 ([1] p.14-15). SPEC's statement of [36] and [37] is correct.
  - [1] attributes the construction to [36] and [37] jointly. The two-random form `r − (y^e g^s mod p) mod q` is not the primitive of [37] (CHET has a long-term and an ephemeral trapdoor per its ePrint 2017/011 abstract). That it is the "single trapdoor" DL construction of AdM is **consistent with** the AdM ePrint abstract (which mentions "a new construction using a single trapdoor" that "may be realizable over many groups where discrete log is hard", paraphrased by the fetch tool), **but the section, equation and page in AdM are UNVERIFIED** (full text inaccessible).
- DNS p.5 says its illustrated equations "suffer from key exposure so implementation uses an alternative Chameleon Hash scheme [53], [54] that prevents that from happening using two random numbers r and s". DNS [53] = AdM, [54] = Camenisch et al. (DNS p.17). SPEC's "[53]" claim is correct. DNS never writes the two-random formula; its equations are Krawczyk–Rabin.
- **Answer for the team:** CapAuth implements the two-random DL hash exactly as [1] §3.2.1 p.5 writes it (ch-dl), plus an elliptic-curve variant with a hashed conversion function (ch-ec, CapAuth's own). Attributing that formula to AdM is what [1] does; confirm against AdM's text before the report says "AdM §x, Eq. y".

## 2. Equations, source by source

### 2.1 Krawczyk–Rabin (KR, NDSS 2000)

- Definition of a chameleon hash, three properties "Collision resistance", "Trapdoor collisions", "Uniformity": KR §3, p.4-5.
- Lemma 1 (p.5): composing a chameleon hash with a collision-resistant hash (CRHF applied first) gives a chameleon hash. (CapAuth relies on this when it hashes `enc(g_i)` with SHA-512 before the chameleon hash.)
- Figure 1 "Chameleon Hashing – based on Discrete Log" (p.6):
  - Setup: primes `p`, `q` with `p = kq + 1`, `q` a large enough prime factor; `g` of order `q` in `Z_p*`; private key `CK_R = x ∈ Z_q*`; public key `HK_R = y = g^x mod p`.
  - Function: message `m ∈ Z_q*`, random `r ∈ Z_q*`, `CHAM-HASH_y(m, r) = g^m y^r mod p`.
- Collision (p.5, "Chameleon Hashing Based on Discrete Log"): with `x`, for any `m, m', r ∈ Z_q*` find `r'` by solving `m + x r = m' + x r' mod q`.
  - Consequence used by SPEC §6.4 (l.313): two openings `(m, r)`, `(m', r')` of the same value give `x = (m − m')/(r' − r) mod q`. This follows directly from the KR equation above; KR itself does not state it as an attack. AdM's abstract calls it the key exposure problem.
- Chameleon signature (§4.1.1, p.6): `hash = CHAM-HASH_R(m, r)`, `sig = SIGN_S(hash)`, `SIG(m) = (m, r, sig)`.
- Binding the hash key (§4.2, p.8): the specific hash function must be bound under the signature, "by signing ... both hash and the specifics of the hash, i.e. HK_R".
- KR's "Exposure-freeness" (§4.2, p.8) is a **different** notion: the signer can deny a forgery without exposing which message it really signed. Do not confuse it with AdM's key exposure.

### 2.2 [1] Díaz-Sánchez et al., FGCS 2026

- Problem statement (p.5): the original scheme [34,35] "is susceptible to private key exposure if multiple message and random number pairs ... are accessed", and observers can see many pairs because `m` and `r` travel with the signature.
- Parameters (p.5): `p = k·q + 1`, "typically with k = 2"; random private key `CK = x ∈ Z_p*`; `g` of order `q` in `Z_p*`; `HK_D = y = g^x mod p`. Public key `{p, q, g, HK = g^x}`.
- Hash (p.5): `chash_D(m, r, s) = (r − (y^e · g^s mod p)) mod q`, "where e = H(m, r) is a conventional collision-resistant hash" over `m` and `r`; `r` and `s` are chosen at random between 1 and `q`.
- Collision (p.5): random `k' ∈ (1, q − 1)`; `r' = (chash(m, r, s) + (g^{k'} mod p)) mod q`; `e' = H(m', r')`; `s' = k' − e'x mod q`.
- Claim (p.5): the scheme "prevents the exposure of x, regardless of the message and random number pairs available", because `x` cannot be isolated; [1] credits the entropy that `k'` adds.
- Transferable signature (§3.3.1 p.6, step 3): `STrH_{A→Dj} = sign_{PrA}(chash_Dj(m_Dj, r_Dj, s_Dj) ∥ r_Dj, s_Dj)` with `m_Dj = H(AE_{PI,Iid})` (SHA-256 given as example, step 1).
- Eq. (1) (p.7): `STrH_{A→Dj} = sign_{PrA}(chash_Dj(m_Dj, r_Dj, s_Dj) ∥ r_Dj, S_Dj) = sign_{PrA}(chash_Dj(m_inner, r_colDj, s_colDj) ∥ r_Dj, s_Dj)` — the issuer checks the collision on the canonicalized `assert.inner` (p.7).
- Eq. (2) (p.8): same for the issuer's response, `chash_I(m_I, r_I, s_I) = chash_I(m_einner, r_colI, s_colI)`.
- Redemption (§3.3.5 p.8): the device uses another key `HK_Dk`; `R` checks the collision `(r_colDk, s_colDk)` on the redemption message, then the blind token signature; each message carries a nonce in `algPar` (p.8; Case 11 p.9).
- Aggregated keys (§4.1 p.9): `chash_DK(m, r, s) = r − (HK_D^e · g^s mod p) mod q` with an aggregated key; §4.2 p.10: knowing `k'` for one collision gives `X = (k' − s')·(e')^{-1} mod q`.

### 2.3 DNS (IoT-J 2025, same group)

- §III (starts manuscript p.4; key generation and Eqs. (1)-(4) on p.5): KR form, Eq. (1) `chash_R(m, r) = g^m y^r mod p`; key `CK_R = x ∈ Z_p*`, `HK_R = y = g^x mod p`, `p = kq + 1`, `g` of order `q`.
- Eq. (2) `sig_(S→R,r)(m) = SIGN_SKS(chash_R(m, r))`; Eq. (3) verification (p.5).
- Eq. (4) (p.5): collision by solving `m + x r = m' + x r' mod q`.
- Eq. (5) transferable signature (p.5): `sigtr_(S→R,r)(m) = SIGN_SKS(shash_{R,r})` with `shash_{R,r} = hash_sha256(chash_R(m, r) | r)`; Eqs. (6)-(7): the same signature verifies for the collision `(m', r')` (p.5).
- p.5: "For clarity and brevity, using r implies using both r and s despite not shown in the equations."
- Delegation (§IV-A, p.6-7): DNS-A signs a **pattern record** (regex over owner names, record types, MAX TTL; Tables II-III p.7) under DNS-D's chameleon key; Eqs. (8)-(16) p.6-7; validity window via EXP/INC fields and an OID in RRSIG algorithm 253 (p.7).
- Verification order (§VI, p.12): (1) the record fits the pattern, (2) the collision, (3) the DNS-A signature, "ordered from least to most computational effort"; §VI-C(a) p.12: "pattern verification must be performed before any other more costly verification".

### 2.4 SPEC §6.4 (quoted verbatim, `docs/SPEC.md` l.301-311, 317-319, 325-341)

```
KeyGen:   x ←$ Z_q*,  y = g^x                       (x = trapdoor, y = public key in agt.pk)
Hash:     e = H_q("capauth/e/v1", m, r)
          CH_y(m, r, s) = r − F(y^e · g^s)  mod q
Open_x(C, m):                                        (find (r, s) so that CH_y(m, r, s) = C)
          k ←$ Z_q*
          r = C + F(g^k)  mod q
          e = H_q("capauth/e/v1", m, r)
          s = k − e·x  mod q
Check:    y^e g^s = g^{xe + k − ex} = g^k  ⇒  CH_y(m, r, s) = r − F(g^k) = C
```
```
Anchor(g) = H_q("capauth/anchor/v1", gid(g), agt.pk(g))
```
```
(r_i, s_i) = Open_{x(g_{i−1})}( Anchor(g_{i−1}), H("capauth/grant/v1" ‖ enc(g_i)) )
auth_i = r_i ‖ s_i
```
"Here `H` is SHA-512, and its output is used as `m`." PoP: `(r, s) = Open_{x(g_n)}( Anchor(g_n), H("capauth/req/v1" ‖ enc(Req \ pop)) )`. ch-dl: `F(z) = z mod q, as in AdM` (§6.4.2 l.370). ch-ec: `F(P) = H_q("capauth/F/v1", P)` (§6.4.1 l.363). `H_q` is defined in §6.1 l.280 (SHAKE256, `L = ceil(bitlen(q)/8) + 16` bytes, reduced mod q).

### 2.5 Code at HEAD

- `capauth/chameleon/base.py:16-18` keygen `x = 1 + secrets.randbelow(q − 1)`, `y = g^x`.
- `base.py:21-22` anchor = `hash_q(q, ANCHOR, gid, agt.pk)`; `base.py:25-26` `e = hash_q(q, E, m, r)`.
- `base.py:29-34` decode: opening is exactly `2·width` bytes; accepts only `r < q` and `0 < s < q`.
- `base.py:37-45` open: `k = 1 + secrets.randbelow(q − 1)`, `r = (C + F(g^k)) mod q`, `s = (k − e·x) mod q`; comment at l.38: two openings with the same k reveal x.
- `base.py:48-58` check: recomputes `r − F(commit(y, e, s)) mod q` and compares with `C` through `hmac.compare_digest`.
- `capauth/chameleon/dl.py:11-25` RFC 3526 group 14, `q = (p−1)/2`, import-time assert `4^q mod p = 1`; `dl.py:36-37` `F = int mod q`; `dl.py:40-42` key validation.
- `capauth/chameleon/ec.py:12` `q = 2^252 + 27742317777372353535851937790883648493`; `ec.py:28-29` `F = hash_q(q, F_TAG, point)`; `ec.py:32-34` `valid_pk = crypto_core_ed25519_is_valid_point`; `ec.py:37-39` import-time refusal of old libsodium builds.
- `capauth/encoding.py:66-70` `hash_q` = SHAKE256(tag, then `len32 ‖ x` per input), output `ceil(bitlen(q)/8)+16` bytes, mod q. Matches SPEC §6.1.
- `capauth/chains/chameleon.py:14-31` hops and PoP are openings of the parent's / leaf's anchor over `SHA-512(tag ‖ enc(·))`.

Code and SPEC §6.4 agree on every equation. One SPEC/code difference: item D12 below.

## 3. Side-by-side summary

| Step | KR (NDSS 2000) | [1] (FGCS 2026) | DNS (IoT-J 2025) | SPEC §6.4 | Code |
|---|---|---|---|---|---|
| Group | `p = kq+1`, `g` order q in Z_p* (Fig.1 p.6) | same, "typically k = 2" (p.5) | same (p.5) | ch-dl: RFC 3526 group 14, q=(p−1)/2, g=4; ch-ec: edwards25519 prime-order subgroup | `dl.py:11-25`, `ec.py:12` |
| Trapdoor | `x ∈ Z_q*` (Fig.1 p.6) | `x ∈ Z_p*` (p.5) | `x ∈ Z_p*` (p.5) | `x ←$ Z_q*` | `base.py:17` x ∈ [1, q−1] |
| Hash | `g^m y^r mod p` | `(r − (y^e g^s mod p)) mod q`, `e = H(m, r)` | KR form shown; two-random scheme used but not written (p.5) | `r − F(y^e g^s) mod q`, `e = H_q(tag, m, r)` | `base.py:55` |
| F | n/a | `z mod q` (implicit) | n/a | ch-dl `z mod q`; ch-ec hashed | `dl.py:36`, `ec.py:28` |
| Collision / opening input | needs `(m, r)` and `x` | needs only the hash value, `x`, fresh `k'` | needs `(m, r)` (KR) | needs only `C`, `x`, fresh `k` | `base.py:37-45` |
| Opening output | `r'` | `(r', s')` | `r'` | `(r, s)` | 2 × width bytes |
| What is signed | `SIGN_S(hash)` (+ HK_R, p.8) | `sign(chash ∥ r, s)` by attester (p.6, Eq.1 p.7) | `SIGN(sha256(chash ∥ r))` (Eq.5 p.5) | only `enc(g_0)` by issuer (§6.2); no signature on any CH value | `chains/ed25519.py` root |
| Initial hash value | from random r | from random `(r, s)` chosen by attester (p.6) | from random r | hash-derived anchor; no initial opening exists | `base.py:21-22` |
| Hops | 1 (signer → recipient) | attester → device (and → issuer); per-flow adaptation | DNS-A → DNS-D | chain g_0..g_n, each hop opened by parent holder | `chains/chameleon.py:20-25` |
| Scope check | none | policy in AE checked by issuer/R (Cases 5, 7 p.9) | pattern record first (p.12) | D5/D6 before crypto D8-D10 (§7) | broker |
| PoP / per-use proof | none | collision on redemption msg + nonce (p.8) | collision per record | opening of leaf anchor over request + `rid` | `chains/chameleon.py:27-31` |

## 4. Every difference found

Severity: **N** notational/cosmetic, **D** design change (intended), **S** security-relevant documentation gap, **C** cost-relevant.

- **D1 (N). Trapdoor range.** [1] p.5 and DNS p.5 write `x ∈ Z_p*`. KR Fig. 1 p.6 writes `x ∈ Z_q*`. SPEC and code use `Z_q*`. Since the collision is computed mod q in all three, `Z_p*` looks like a typo carried between the two papers by the same group. Follow KR; do not copy `Z_p*` into the report.
- **D2 (N). Group parameters.** [1] allows any `p = kq + 1` ("typically k = 2") and measures 512-3072-bit keys (Table 5 p.12). SPEC fixes RFC 3526 group 14 (2048-bit safe prime, k = 2), g = 4 (§6.4.2). Consistent; ch-dl is one instance of [1]'s family. [1] Table 4 p.12 uses DL3072 as its "≈128 bits" comparison point; ch-dl uses 2048 bits, so ch-dl timings are not at [1]'s 128-bit comparison point. (NIST security level for 2048-bit FFC not checked here.)
- **D3 (C, minor S). The challenge `e`.** [1] p.5: "e = H(m, r) is a conventional collision-resistant hash over a combination of m and r" — encoding, domain separation and output length are unspecified ([1] Fig. 3 p.7 `algId: {sha256+chamhashDL+B-RSA}` suggests SHA-256; UNVERIFIED that e uses it). SPEC: `H_q("capauth/e/v1", m, r)` = SHAKE256 with a domain tag and length prefixes, `L = ceil(bitlen(q)/8)+16` bytes, reduced mod q. In ch-dl `q` has 2047 bits, so `e` is a full-size exponent and `y^e` costs a full-length exponentiation; with a 256-bit `e` it would be ~8x shorter. **Do not compare ch-dl verify times with [1]'s tables without stating this.** Security-wise SPEC's version is the more careful one (domain separation, injective encoding).
- **D4 (D, S). The conversion function F.** [1] (and AdM as restated by [1]) reduce the group element mod q. SPEC ch-dl does the same ("as in AdM", §6.4.2). SPEC ch-ec replaces it with `F(P) = H_q("capauth/F/v1", P)`. SPEC §6.4 last paragraph already says "The edwards25519 instantiation with a hashed F is our own adaptation, and its security argument is informal." Keep that sentence in the report.
- **D5 (N). Message encoding.** KR: `m ∈ Z_q*` or a CRHF output (Lemma 1 p.5). [1]: `m_Dj = H(AE)` (p.6), `m_inner` = canonicalized `assert.inner` (p.7). SPEC: `m = SHA-512(tag ‖ enc(·))` with tags `capauth/grant/v1` and `capauth/req/v1`. Consistent with KR Lemma 1; SPEC adds domain separation between hop openings and PoP openings of the same anchor.
- **D6 (D). Where the target hash value comes from.** [1] §3.3.1 p.6: the attester picks random `r_Dj, s_Dj` and computes `chash(m_Dj, r_Dj, s_Dj)`, so an initial opening exists and is known to attester and device. SPEC: `C = Anchor(g) = H_q("capauth/anchor/v1", gid, agt.pk)`, so no opening exists until the trapdoor holder makes one. SPEC's reason (l.321): a delegator that picked `C` itself could keep an opening and pass it off later. Note: this design only works because the AdM-type opening needs just the value `C` ([1] p.5: `r' = (chash(m, r, s) + g^{k'}) mod q`). A KR opening needs the old `(m, r)` (KR p.5), so KR could not be used with derived anchors even without the key-exposure problem.
- **D7 (D). What carries the signature.** [1]: the attester signs `chash ∥ r, s` (p.6; Eq. 1 p.7), and the verifier checks the collision, then the signature. DNS: `SIGN(sha256(chash ∥ r))` (Eq. 5 p.5). SPEC: the issuer signs only `enc(g_0)` (which contains `y_0`); hop `i ≥ 1` has no signature, only an opening of the parent's derived anchor; the anchor is unsigned but recomputable from `gid` and `agt.pk`, which are inside the signed root or the opened child body. SPEC "What we changed" (l.348-351) states this. Fine, but the report should present CapAuth as "openings of derived anchors" and not as "[1]'s transferable signature".
- **D8 (N). Binding the hash key.** KR p.8 requires `HK_R` under the signature. [1] puts the keys in the `id` header (`assertPar`, `expectPar`, Fig. 3 p.7) and says `algId` is protected by the attester's signature (Case 10 p.9). SPEC: `y_0` in the signed root grant, `y_i` in each child body that the parent opens; `alg` pinned on every link (D8, PRD F22). Equivalent intent.
- **D9 (D). Chain length.** [1] has one delegation step (attester → device / issuer) plus per-flow adaptation and multi-party keys (§4); DNS has DNS-A → DNS-D. Neither has a multi-hop chain of trapdoor holders with attenuation. SPEC's chain `g_0 … g_n` with Eq. 4′ is the CapAuth adaptation. Report must not say [1] does multi-hop delegation.
- **D10 (N). Order of checks.** DNS p.12: pattern, then collision, then signature. SPEC §7: scope and attenuation (D5, D6) before crypto, then root signature (D8) before hop openings (D9) and PoP (D10). Same "cheap policy before crypto" idea; the signature-vs-collision order is reversed. No security consequence (every failure denies).
- **D11 (N). Per-use proof.** [1] redemption: collision `(r_colDk, s_colDk)` over the redemption message plus a nonce (§3.3.5 p.8; Cases 6 and 11 p.9). SPEC: PoP = opening of the leaf anchor over `enc(Req \ pop)`; replay via `rid` and the nonce cache (D7, D11). SPEC l.339 "As in [1], the holder computes a collision per flow" is accurate.
- **D12 (N, SPEC/code).** Randomness ranges and canonical form. [1] p.5: `r, s` "chosen randomly between 1 and q", `k' ∈ (1, q − 1)`. SPEC: `k ←$ Z_q*`. Code: `k ∈ [1, q−1]` (`base.py:45`) and **rejects openings with `r ≥ q`, `s = 0` or `s ≥ q`** (`base.py:29-34`). SPEC §6.4 does not state this canonical-form rule. Proposal (team decides; this agent may not edit SPEC): add one line to SPEC §6.4 so the conformance tests and the report describe the same verifier. The completeness loss from rejecting `s = 0` is one value of `k` in q.
- **D13 (S). Nonce secrecy.** [1] p.5 says `x` is safe "primarily due to k' introducing entropy". [1] §4.2 p.10 itself shows the flip side: whoever knows `k'` for one opening computes `X = (k' − s')(e')^{-1} mod q`. So `k` must be secret, uniform and never reused (same as Schnorr nonces). The code uses `secrets.randbelow` and keeps a fixed-`k` path only for test vectors (`base.py:37-45`). Worth one sentence in the report's security analysis.
- **D14 (S). Which security property CapAuth actually needs.** SPEC §6.4 (l.313) justifies AdM by "revealing many openings does not expose x". In CapAuth the broker and anyone on the path see many openings of the **same** anchor under the **same** key (each child grant and each request). The property needed is: without `x`, nobody can produce an opening of that anchor for a **new** message, even after seeing many openings. DSSS19 App. A p.13 says its collision-resistance notion (adversary gets an adapt oracle) is "an even stronger definition than key-exposure freeness", which "only requires that one cannot find a collision for some new 'tag'" (also p.6 and footnote 6). DSSS19 p.6 links the oracle-based notion to the "enhanced collision-resistance" of Ateniese et al. EuroS&P 2017. **Whether AdM's DL construction is proven to satisfy the oracle-based notion, and in which model (random oracle, generic group), is UNVERIFIED here** (AdM and the EuroS&P 2017 full texts are inaccessible from this machine). Proposal for the math agent (03_mathematics): state the needed property as "unforgeability of new openings of a fixed anchor under chosen-message openings", note that an opening `(r, s)` with `e = H(m, r)` and `F(y^e g^s) = r − C` has the shape of a Schnorr-type signature, and either cite a proof or label the property an assumption. Do not claim more than SPEC's "informal" wording until then.
- **D15 (N). Internal inconsistencies in [1] (do not copy).** p.5: "chash_R(m, r, s) = chash_R(m', r', s')" (subscript R where D is meant) and "y = HK = g^X" (capital X). Eq. (1) p.7 mixes `S_Dj` and `s_Dj`. §4.1 p.9 writes the aggregated key additively (`HK_D = Σ L_i·HK_Di`) in a multiplicative group. §4.2 p.10 writes `r'_j = e + g^{k_j}`, which differs from §3.2.1's `r' = (chash + g^{k'} mod p) mod q`. None of §4 is used by CapAuth.
- **D16 (N). DNS equations are KR, not AdM.** All numbered DNS equations (1)-(16) use the one-random KR form; DNS p.5 says the implementation uses [53]/[54] with `r` and `s`. Only [1] writes the two-random form. Cite [1] p.5 (or AdM itself once read) for the formula, not DNS.
- **D17 (C). Numbers that should not be reused as AdM cost figures.**
  - DNS Table VII (manuscript p.14) reports DL collision times of 0.000002-0.000003 s on the server and 0.000035-0.000047 s on a Raspberry Pi for 2048-4096-bit keys, while verification takes 0.002-0.11 s. A collision that needs `g^k mod p` (AdM/[1] form) would cost about one modular exponentiation. These figures look like a KR collision (arithmetic mod q only) or precomputed `g^k`. Inference only, UNVERIFIED.
  - [1] Table 4 (p.12): RSA3072 20,453 µs, ECDSAP256 2269 µs, ED25519 2470 µs (Sign) are the same digits as DNS Table VIII "rpi ... 1K" sign times (0.020453 / 0.002269 / 0.002470 s, manuscript p.14), and DL3072 Vrfy 51,817 µs matches DNS Table VII "3072b ver. rpi" 0.051817 s. Treat the two papers' numbers as one measurement source, not as independent confirmation.

## 5. SPEC §6.4 citation claims, checked one by one

| SPEC sentence (l.299-353) | Verdict | Evidence |
|---|---|---|
| "[1] cites it as its ref. [36] (its ref. [37] is Camenisch et al., ...)" | Correct | [1] p.14-15 reference list |
| "the DNSSEC delegation paper in /papers/02 cites it as its ref. [53]" | Correct | DNS manuscript p.17 |
| "[1] §3.2.1 (p. 5) writes the hash in exactly the form below: chash_D(m, r, s) = (r − (y^e · g^s mod p)) mod q with p = kq + 1, k = 2" | Correct; [1] says "typically with k = 2" | [1] p.5 right column |
| "So ch-dl is a direct instantiation of [1]'s construction" | Correct for the hash and opening equations; ch-dl's `e` differs (D3) | [1] p.5; SPEC §6.1 |
| KR "two openings ... recovers x = (m − m′)/(r′ − r) mod q" | Correct algebra from KR p.5 | KR p.5, Fig. 1 p.6 |
| "With AdM, revealing many openings does not expose x" | Matches [1]'s informal claim (p.5); the formal statement in AdM is UNVERIFIED; the needed property is stronger (D14) | [1] p.5; DSSS19 p.13 |
| "In [1], the attester signs chash(m, r, s) ‖ r ‖ s (their Eq. 1)" | Essentially correct; the definition is §3.3.1 p.6 and Eq. (1) on p.7 is the equality between original and collision | [1] p.6-7 |
| "the verifier's cheap pattern and subset check ... runs before the expensive crypto. This matches the pattern records of the DNSSEC paper" | Correct | DNS p.12 steps 1-3 and §VI-C(a) |
| "As in [1], the holder computes a collision per flow" | Correct | [1] p.8 §3.3.5; p.11 §5.2 |
| "The edwards25519 instantiation with a hashed F is our own adaptation, and its security argument is informal" | Consistent with sources: [1] and DNS use only `Z_p*` groups; AdM's abstract says the single-trapdoor scheme "may" work in other DL groups (paraphrase) | [1] p.5; DNS p.5; ePrint 2004/243 abstract page |
| PRD l.71: "a 2048-bit MODP group in [1]'s parameter range" | Correct | [1] Table 5 p.12 (512-3072 bits) |

## 6. What the team still has to do (cannot be done from this machine)

1. Open AdM (ePrint 2004/243) in a browser or through the BITS library, find the single-trapdoor DL construction, and record its section, equation number, page, parameter ranges and the security theorem with its model. Then replace "UNVERIFIED" in this file and in `paper_notes/ateniese2004keyexposure.md`.
2. Same for Ateniese, Magri, Venturi, Andrade (EuroS&P 2017, ePrint 2016/757): check whether it proves "enhanced collision resistance" for this DL construction (D14).
3. Decide whether to add the canonical-form rule (D12) to SPEC §6.4 (proposal only).
