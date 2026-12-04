> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 06: System Design (main.tex `sec:design`; outline section_plan[5])

Writer: Member A (broker subsection may go to Member B). Budget: 3.75 pages including 5 figures.

## (a) What it must do

- Course Phase 2 content (G17, `Instruction 1.pdf` p.1-2): primitives; key generation and key management; data flow and security mechanisms; protocol interactions; sequence diagrams.
- Feedback item 2: Eq. 3′ as checks D1-D11, Eq. 4′ as the delegation rule (matrix l.65).
- Item 10 (matrix l.211-226): offline holder delegation, macaroon mode as a bearer comparator; pre-existing, not a new direction.
- Item 11 (matrix l.228-243): DPoP-style PoP extended to tool arguments (RFC 9449 §11.7); pre-existing.
- Rubric "Problem with proposed solution (3)": UNVERIFIED (G20).
- Subsections in main.tex: architecture and trust zones; grant/request/encoding; key management; broker decision procedure; delegation and attenuation; call path and adapter.

## (b) Facts

- Components and ports: issuer 8700, adapter 8701, broker 8710, bound to 127.0.0.1 (`docs/SPEC.md:91-108`; CLAUDE.md "Environment").
- As built: record, replay and live run every component and key in one Python process (simulated isolation) (`capauth/eval/harness.py:44-46`; LIMITATIONS S3, `LIMITATIONS.md:13`).
- Grant = deterministic CBOR map with short keys (`docs/SPEC.md:157-172`); request fields (`:173-186`); encoding and domain separation (`:268-281`); `capauth/encoding.py`, `capauth/grant.py`.
- Key management (`docs/SPEC.md:394-398`): issuer key from `capauth init`, private key stays in issuer; agent keys per agent instance per run, memory only, never shown to the LLM; broker-adapter MAC key 32 bytes in `secrets/ba.key`, mode 0600; no rotation (`docs/PRD.md` non-goals l.89).
- D1-D11 order and reason codes: `docs/SPEC.md:434-448`; `decide()` pure (`:450`); `capauth/broker/decide.py:68` (`decide`), `:75` (`_reason`).
- Fail closed: any exception -> `E_INTERNAL` (`capauth/enforcers/base.py:49-56`); missing/stale revocation view -> `E_REVOCATION_STALE` (D4); unknown alg -> `E_ALG` (D8).
- Freshness: `ts` within 30 s (`decide.py:84-85`); `rid` cache 120 s >= 2 x skew, enforced at construction (`c4_capability.py:21-22`; `capauth/broker/nonce_cache.py`).
- Eq. 4′ (`docs/SPEC.md:425-432`): scope subset, nbf/exp, dmax decrement, same sub and aud, parent link; conservative subset relation `docs/SPEC.md:248-262`, `capauth/constraints.py`; one subset cell differs from SPEC (`range[u,u] ⊑ in T`, `constraints.py:72-73`; matrix l.73).
- Modes: Ed25519 (`docs/SPEC.md:290-296`); ch-ec / ch-dl AdM chameleon openings with hash-derived anchors, adaptation of [1] (`:297-381`); macaroon HMAC chain, E3/E6 only (`:382-393`).
- Delegation: holder mints a child locally, no issuer round trip (`capauth/delegate.py:31-45`); library depth up to 4 (`capauth/grant.py:8`); runtime depth 1 (orchestrator -> worker) (LIMITATIONS S13, `LIMITATIONS.md:23`).
- Macaroon: only the leaf tag travels; earlier links carry empty auth (`docs/DECISIONS.md:17-19`; 2 skipped tests: `04_testing/test_results/2026-12-04_full_suite_83c58b1.txt:67-68`).
- PoP: holder signature or AdM opening over `enc(Req \ pop)`, covering args, rid, ts, aud and the whole chain (`capauth/enforcers/c4_capability.py:38-42`; verified at D10, `decide.py:119`); not RFC 9449 wire format (no JWT/JWK, htm/htu, server nonce) (matrix l.234).
- Adapter accepts only broker-MACed calls (`docs/SPEC.md:463-491`; `capauth/tools/adapter_app.py`); bypass test results in `gates/G3.ok:10-17`.
- Sizes (no claim_id; from `bench/e3_sizes.csv` via matrix): PoP bytes 64 ed25519/ch-ec, 512 ch-dl, 0 macaroon (matrix l.239); chain bytes at depth 4: 2628 / 2618 / 5539 / 2176 (matrix l.222). Add claim_ids before quoting (main.tex l.377).

## (c) Citation keys

- `rfc8032` [V], `bernstein2012ed25519` [V] (cite one of it and `bernstein2011ed25519ches`), `rfc8949` [V] (CBOR), `krawczyk2000chameleon` [V], `diazsanchez2026zerotrust` [V], `birgisson2014macaroons` [V], `rfc9449` [V], `saltzer1975protection` [V-partial] (fail-safe defaults).
- `ateniese2004keyexposure` UNVERIFIED content (full text inaccessible): cite only as the source of the AdM construction name; no theorem, section or equation number (LIMITATIONS S8; `novelty_analysis.md:95`).

## (d) Do not claim

- ch-* adds security over Ed25519 (D19; S7 `LIMITATIONS.md:17`; a03 F3 `04_testing/security_review/crypto_findings.md:87`).
- A proven property for repeated openings of one anchor (no cited theorem; S8 `LIMITATIONS.md:18`); if used, state it as an assumption (D19 option b).
- A new cryptographic primitive (`docs/PRD.md:88`).
- Separate processes or real isolation (S3).
- Constant-time code (S10, `LIMITATIONS.md:20`).
- Runtime multi-hop delegation (runtime depth is 1).
- Macaroon PoP or holder binding (S6, `LIMITATIONS.md:16`); "two" macaroon exceptions: E6 shows three (`E6.allowed.C4:macaroon` = 3).
- PoP over args or offline attenuation as new (AAT -02, `novelty_analysis.md:83-85`).
- decide_flow figure = code order without checking p05 differences (`11_agent_worklogs/agent_outputs/p05-figures.md`).

## (e) Figures/tables

- `figures/system_architecture_v02.pdf` (figure*), `figures/key_management_v01.pdf` (figure*), `figures/decide_flow_v01.pdf` (column), `figures/seq_delegation_v01.pdf` (figure*), `figures/seq_call_v01.pdf` (figure*). Captions empty: team writes them.
- Tables: none from kit-tables.

## (f) Page budget

- 3.75 pages: figures about 2.25 (four figure* at about 0.5 each, decide_flow 0.25), text about 1.5.
