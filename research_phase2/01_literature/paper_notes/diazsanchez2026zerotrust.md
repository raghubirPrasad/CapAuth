> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# diazsanchez2026zerotrust: Phase I reference [1] (FGCS 2026)

| Field | Value | Evidence |
|---|---|---|
| Title | Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls | PDF p.1 |
| Authors | Daniel Díaz-Sánchez, Florina Almenarez-Mendoza, Celeste Campo-Vázquez, Carlos García-Rubio (Telematic Engineering, Universidad Carlos III de Madrid) | PDF p.1; Crossref |
| Venue | Future Generation Computer Systems, vol. 176, article 108227 (2026) | PDF p.1 header; Crossref (issued 2026-03) |
| DOI | 10.1016/j.future.2025.108227 | PDF p.1; Crossref |
| Dates | Received 6 Jun 2025; revised 29 Aug 2025; accepted 26 Oct 2025; available online 31 Oct 2025 | PDF p.1 footer |
| Licence | Open access, CC BY 4.0 | PDF p.1 footer |
| File | `phase 1 data/New reports/Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls.pdf`, 15 pp., sha256 73a210db…62a7fc | this agent |
| Code / data | "Data will be made available on request" (no public code) | PDF p.14 |
| Phase I bib | Matches `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` l.311 entry r1 exactly (authors, vol., art. no., year, DOI) | tex l.311; Crossref |
| Classification | **Directly relevant**: CapAuth's chameleon modes are an adaptation of this paper | SPEC §6.4; PRD §2.1 |

Page numbers below are the journal's printed pages (= PDF pages).

## Problem
Per-flow authorization for massive IoT under Zero Trust without distributing large firewall rule tables; tokens verified non-interactively in the first packet of each flow, e.g. in the (D)TLS handshake (abstract p.1; §1 p.1-2).

## Entities and trust (§3, §3.2.2, Table 2, p.4-6)
- Attester A (periodically evaluates devices; holds a conventional "hash then sign" key such as RSA or DSA), Issuer I (issues blind tokens; trapdoor key HK_I), Device D (one or more trapdoor keys HK_Dj; blinding keys), Protection elements R (firewalls/gateways; only need the issuer's public key) (p.5-6).
- Attestation evidence `AE_{PI,Iid}` encapsulates the policy `PI = {P1..Pn, C1..Cn}` (privileges and conditions) and the authorized issuer id (§3.3.1 p.6). The policy is "visible", signed and immutable (p.1, p.4).
- **Who sets the scope:** the attester, from attestation results and current access policies (p.4 bullet list; §3.3.1 p.6). Not the device. (Relevant to the professor's question 5.)
- Attester and issuer operation are out of scope; points to IETF RATS RFC 9334 (p.6).

## Mechanism
- Chameleon hash (§3.2.1 p.5): two-random DL hash `chash_D(m, r, s) = (r − (y^e · g^s mod p)) mod q`, `e = H(m, r)`; collision `r' = (chash + (g^{k'} mod p)) mod q`, `e' = H(m', r')`, `s' = k' − e'x mod q`; `p = kq + 1` "typically with k = 2"; attributed to its refs [36,37] (Ateniese–de Medeiros SCN 2004; Camenisch et al. PKC 2017). Full equations and differences from CapAuth: `../chameleon_equations_from_sources.md`.
- Transferable signature (§3.3.1 p.6): `STrH_{A→Dj} = sign_{PrA}(chash_Dj(m_Dj, r_Dj, s_Dj) ∥ r_Dj, s_Dj)` with `m_Dj = H(AE)`; a second one `STrH_{A→I}` for the issuer.
- Issuance (§3.3.2-3.3.4, Fig. 3, p.6-8): D sends `id` (AE, issuerId, algId, assertPar, expectPar), `assert` (outer = signed AE + `(r, s, nonce)`; inner = blinded token set; collision `(r_colDj, s_colDj)`), `expect` (outer = A's signature for I). I checks the collision (Eq. 1 p.7), then the evidence and policy, signs blinded tokens (Blind RSA), and proves itself by a collision on its own evidence (Eq. 2 p.8).
- Redemption (§3.3.5 p.8): D uses a different key HK_Dk, sends a collision over the redemption message plus token and issuer signature; R checks the collision, then the token signature. Nonce in `algPar` against replay.
- Aggregated keys (§4 p.9-10): MuSig-style coefficients `L_i = H(HK_D1..HK_Dn, i)`; local privacy (2^n − 1 key variants) and collaborative keys where all of DSet must cooperate.
- Protocol placement (§5.1 p.10, Table 3 p.11): local issuance via DNS-SD/multicast or inside (D)TLS ClientHello/ServerHello extensions.

## Security analysis (§3.3.6 p.8-9)
Eleven informal cases: no attestation; observer without trapdoor; issuer impersonation; interception of issuer response; expired tokens (policy carries conditions); replay of redemption; reuse across resources (policy names resources); replay of issuer response; partial compromise without trapdoor key; **algorithm downgrade** (algId under attester signature, Case 10); full-message replay (nonce, Case 11). The text says "these ten cases" while listing eleven (p.9). No formal proof, no game-based definitions.

## Evaluation (§5, p.10-13)
- Userspace firewall on netfilter queue; client builds flows with random policies and a collision per flow (§5.2 p.10-11).
- 512-bit RSA keys used only as a laboratory parameter "not proposed for practical use" (§5.3 p.11).
- Table 4 (p.12), Raspberry Pi 4, ≈128-bit level: DL3072 Sign/Coll 2240 µs, Vrfy 51,817 µs; RSA3072 20,453 / 1541; ECDSAP256 2269 / 1647; ED25519 2470 / 1202 µs.
- Table 5 (p.12), virtualized constrained client: collision 663 / 3278 / 17,453 / 50,220 µs for 512 / 1024 / 2048 / 3072-bit keys; ~10,000 flows; 95% CI, error < 2% of mean.
- Server (§5.5 p.12): 16 clients × 1000 flows, 25 ms spacing (~24.98 s). Table 6 (p.13): e.g. 2048-bit, 1 core: collision verify avg 3126 µs, signature verify 19 µs. Table 7 (p.13): 2048-bit throughput 274.64 / 541.45 / 577.09 flows/s on 1 / 2 / 4 cores.
- Claim: per-flow cost is constant in network size and rule count (§5.6 p.13; abstract).
- Observation (this agent): the RSA/ECDSA/Ed25519 numbers of Table 4 are the same digits as the DNSSEC paper's Table VIII Raspberry Pi "1K" sign times, and DL3072 Vrfy equals its Table VII "3072b ver. rpi" (see `diazsanchez2025dnssec.md`). Treat as one data source.

## Limitations
- Stated: verification costlier than rule lookup (abstract; §5.6); no post-quantum primitives yet (§2.4 p.3; §6 p.14); attester/issuer operation out of scope (p.6); TLS needs TCP setup before the verdict (§5.1 p.10).
- Observed: informal security argument only; `x ∈ Z_p*` typo and other notational slips (`../chameleon_equations_from_sources.md` D1, D15); single-hop delegation; no LLM, agent or prompt-injection setting; no revocation list beyond short validity and attestation freshness (Case 5 p.9 relies on the policy's conditions).

## Matrix fields
Mechanism: attester-signed chameleon hash + per-flow collisions + blind tokens. Authority source: attester policy from attestation. Key binding: device trapdoor key named in signed evidence. Granularity: per flow / per resource privileges. Argument constraints: none beyond privileges/conditions (format not specified). Offline attenuation: no (device adapts context, cannot change policy). PoP: yes, collision per message. Revocation: short validity + re-attestation; no list. Enforcement boundary: network protection elements. Prompt injection: not addressed. Benchmark: own testbed.

## Relationship to CapAuth
- Adopted: the two-random DL hash (ch-dl is a direct instance, SPEC §6.4.2); "only the trapdoor holder can adapt"; per-use collision as proof of possession (SPEC §6.4 PoP; `capauth/chains/chameleon.py:27-31`); algorithm pinning as a downgrade defence (PRD F22 cites [1]'s downgrade case; SPEC §7 D8); macaroons as a comparator because [1] lists them (§2.3 p.3, ref [26]; SPEC §6.5).
- Changed: hash-derived anchors instead of attester-chosen `(r, s)`; issuer signs only the root; multi-hop chains with Eq. 4′ attenuation; edwards25519 variant. Details: `../chameleon_equations_from_sources.md` D6-D9.
- Not adopted: blind tokens, aggregated keys, attestation, (D)TLS embedding.
- What not to claim: that [1] does multi-hop delegation, agent authorization, or has a formal security proof; that its timing tables are comparable to CapAuth's E3 (different hardware, key sizes, and challenge length, D3).
