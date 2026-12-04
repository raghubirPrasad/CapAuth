> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# diazsanchez2025dnssec: Beyond PKI, DNSSEC delegation (IoT-J 2025)

| Field | Value | Evidence |
|---|---|---|
| Title | Beyond PKI: A DNSSEC Delegation Approach for Scalable Dynamic Credential Management in IoT | PDF p.3 (manuscript p.1) |
| Authors | Daniel Diaz-Sanchez, Florina Almenarez, Celeste Campo, Carlos García-Rubio, Simon Sherratt | PDF p.1 (CentAUR cover), p.3; Crossref |
| Venue | IEEE Internet of Things Journal, 12(21), pp. 45663-45679, 2025 | CentAUR cover page (PDF p.1). Crossref record (checked 4 Dec 2026) still shows early-access pagination "1-1" and no volume/issue |
| DOI | 10.1109/JIOT.2025.3600371 | PDF p.1, p.3 header; Crossref |
| Version read | Author accepted manuscript from CentAUR (University of Reading repository, https://centaur.reading.ac.uk/124139/), CC BY 4.0 | PDF p.1 |
| File | `phase 1 data/papers/02_beyond_pki_dnssec_delegation_author_accepted_manuscript.pdf`, 19 PDF pp., sha256 6ffa4c2b…ed20a | this agent |
| Same group as [1] | Yes: four of five authors are [1]'s authors | p.1 of both papers |
| Phase I use | Collected in Phase I (`papers/02`) but **not cited** in the Phase I report (not in tex bibliography l.309-326) | tex |
| Classification | **Directly relevant**: chameleon-hash signature delegation with explicit scope limits; SPEC §6.4 cites it | SPEC §6.4 l.299, l.346 |

Page numbers below are **manuscript** pages printed in the header; manuscript p.n = PDF p.n+2.

## Problem
DNSSEC proofs grow with the number of records; DNSSEC delegation lacks flexible, constrained delegation for massive, ephemeral IoT credentials (abstract p.1).

## Mechanism
- §III (p.4-5): chameleon signatures (KR) made transferable by including `r` under the signer's signature. Equations shown are the KR one-random form: Eq. (1) `chash_R(m, r) = g^m y^r mod p`; Eq. (4) collision from `m + x r = m' + x r' mod q`; Eq. (5) `sigtr = SIGN_SKS(hash_sha256(chash_R(m, r) | r))`; Eqs. (6)-(7) the same signature verifies the collision. p.5: illustrated equations suffer from key exposure, so the implementation uses [53] (Ateniese–de Medeiros) / [54] (Camenisch et al.) with two randoms `r, s`, "despite not shown in the equations".
- §IV-A (p.6-7): authoritative DNS-A (signer S) delegates to DNS-D (receiver R, holds trapdoor). DNS-A signs a **pattern record** that limits the delegation: regex over owner names, allowed record types, MAX TTL (Tables II-III p.7). "This record acts as a constraint policy, as DNS-D could forge records to match DNS-A's RRSIG" (p.6). Eqs. (8)-(16) (p.6-7) define the pattern RR, `CH-RRpattern = chash_R(msg, r)`, and the collision for a concrete TLSA record.
- §IV-B (p.7): RRSIG algorithm 253 with an OID naming DNS-A's key, DNS-D's key and the algorithm version; EXP and INC fields limit the delegation in time.
- §VI (p.12): verifier steps "ordered from least to most computational effort": (1) record fits the pattern, (2) collision, (3) DNS-A signature.

## Security analysis (§VI-C, p.12-13)
Informal: rogue DNS-D with trapdoor can only make collisions inside the pattern (pattern check fails first, so no costly-verification DoS); rogue DNS-D without trapdoor or MITM can only cause DoS; rogue clients and amplification (constant-size responses). No formal proof.

## Evaluation (§VII, p.13-15)
- Implementation: chameleon library by Vishwas Patil (footnote 1, p.13), adapted to current OpenSSL.
- Table VI (p.13): experiments with RSA3072, ECDSA P-256, Ed25519 DNSSEC signatures and chameleon key lengths 3072 / 2048 / 4096 for DL, AF, SF schemes. AF and SF are factoring-based (Eqs. (17)-(18) p.13).
- 10 million TLSA records; server and Raspberry Pi 4; results kept if relative margin of error < 5% at 95% CI (p.13).
- Table VII (p.14): e.g. 2048b DL: coll. server 0.000002 s, ver. server 0.001971 s; coll. rpi 0.000035 s, ver. rpi 0.017563 s. 3072b ver. rpi 0.051817 s.
- Table VIII (p.14): DNSSEC sign times grow with record count; rpi 1K: RSA3072 0.020453 s, ECDSAP256 0.002269 s, ED25519 0.002470 s.
- Observations (this agent, UNVERIFIED inferences): DL collision times of 2-3 µs at 2048-4096 bits look like a KR-style collision (arithmetic mod q only) or precomputed `g^k`, not one fresh modular exponentiation; several Table VII/VIII numbers reappear in [1] Table 4 (see `../chameleon_equations_from_sources.md` D17). Do not cite these as AdM cost figures.

## Limitations
- Stated: DNSSEC MITM/DoS issues are endemic, mitigated by DoT (p.12); depends on DNS-A trust.
- Observed: equations in the paper are KR, not the scheme actually implemented; single-hop delegation; no LLM or agent setting.

## Matrix fields
Mechanism: transferable chameleon signature + signed pattern record. Authority source: authoritative zone (DNS-A). Key binding: DNS-D's chameleon key named in the RRSIG OID. Granularity: per record name/type/TTL. Argument constraints: regex on names, type allowlist, TTL cap. Offline attenuation: no further delegation by DNS-D. PoP: n/a (collision proves the trapdoor holder made the record). Revocation: EXP/INC time window. Enforcement boundary: resolver / relying server. Prompt injection: n/a.

## Relationship to CapAuth
- SPEC §6.4 l.346: "scope limits are enforced by the verifier's cheap pattern and subset check, which runs before the expensive crypto. This matches the pattern records of the DNSSEC paper." Confirmed (p.12). CapAuth's D5/D6 before D8-D10 (SPEC §7) is the same idea; CapAuth's subset relation (SPEC §5.3) plays the role of the pattern record.
- Useful for the report's related work as the closest prior use of **constrained** chameleon-hash delegation by the anchor paper's group. PRD l.270 already asks to add it.
- What not to claim: that its equations are AdM; that its timings measure the scheme CapAuth uses.
