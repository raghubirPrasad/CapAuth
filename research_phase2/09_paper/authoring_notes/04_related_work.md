> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 04: Related Work (main.tex `sec:related`; outline section_plan[3])

Writer: Member A. Budget: 2.25 pages.

## (a) What it must do

- Feedback item 3 (matrix l.76-91): survey was weak; drop or demote Phase I r3 (FLUTE), r6 (vehicular migration), r7 (LIVA), r8 (ConfidSPEC-V2X); keep r1 = [1] (`01_literature/phase1_reference_classification.md` §1; D15).
- Feedback item 4 (matrix l.93-124): cover capability tokens, Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT.
- Items 9, 10, 11, 12 (matrix l.194-260): place each suggested direction against prior work (taint, offline delegation, PoP, step-up).
- Item 7: AgentDojo/InjecAgent as other papers' benchmarks only.
- Rubric "Updated literature survey (1)": UNVERIFIED (G20). Course: "existing research papers or standards" (`Mid-sem Report Instructions.pdf` p.2).
- Suggested strands (main.tex subsections): capability tokens; OAuth family + PoP + workload identity; agent delegation systems and IETF drafts; LLM-agent defences; chameleon hashes; benchmarks.

## (b) Facts per strand (pointer each)

- Macaroons: chained HMAC, bearer by default, only the target verifies (matrix l.115).
- Biscuit: public-key block chain, Datalog, bearer via `nextSecret` (matrix l.116; `novelty_analysis.md:109`).
- UCAN: structurally closest standard to the Ed25519 mode; signed invocations cover args; no depth field (matrix l.117).
- RFC 8693: online STS round trip; scope semantics service-specific (§2.1); prior actors "informational only" (§4.1) (matrix l.118).
- RFC 9396 RAR: no standard comparison of two details (§6.1) (`novelty_analysis.md:106`).
- RFC 9449 DPoP: binds htm/htu/iat/jti/ath/nonce; body not covered (§4.2, §11.7) (matrix l.119).
- SPIFFE: workload identity documents; CapAuth agent keys generated in-process instead (matrix l.120).
- CaMeL: "capabilities" are provenance/reader tags, not crypto tokens (§5.3 p.9) (matrix l.121).
- Progent v3: LLM writes policy; SMT-checked expansions need approval (matrix l.122).
- IsolateGPT: NDSS 2025 (matrix l.123); per-interaction user permission (`novelty_analysis.md:123`).
- AgentCap v2: delegation keeps a′ = a, r′ = r (§3.1 p.3); per-call Ed25519 JWTs; evaluated on AgentDojo + InjecAgent (matrix l.124; `novelty_analysis.md:111`).
- AAT draft-02: holder-signed hops, offline chain verification, per-invocation PoP over args (§7); no revocation mechanism (§9.8) (matrix l.124, l.149).
- DelegateGuard: five-treatment comparison (§5.6) and residual leaks within granted sinks (Prop. 1) (`novelty_analysis.md:87-88`).
- [1]: attester-signed chameleon hash; single delegation step; IoT firewall (`novelty_analysis.md:114`). Verification cost constant regardless of network size (matrix l.183): fixes Phase I Table II row 1.
- Chameleon primitives: KR 2000, AdM 2004 (key-exposure free; full text unread), Derler 2019 (definitions only read) (`01_literature/chameleon_equations_from_sources.md`; LIMITATIONS S8, P9).
- Suggested directions already in prior work: taint (draft-correa-00 §5, AgentCap `bound_params`), step-up (draft-correa-00 §6, Progent approval, IsolateGPT) (`novelty_analysis.md:120-123`).
- AgentDojo v1.2.2: 97 tasks / 629 security cases in the paper (`citation_verification.csv`, debenedetti2024agentdojo row).

## (c) Citation keys (refs.bib; status from `01_literature/citation_verification.csv`)

- Capability foundations: `saltzer1975protection` [V-partial, §I only], `miller2003capability` [V; report number UNVERIFIED], `dennis1966programming` UNVERIFIED content, `hardy1988confused` UNVERIFIED content.
- Tokens: `birgisson2014macaroons` [V], `biscuit2025spec` [V], `ucan2026spec` [V], `ucan2026delegation` [V], `ucan2026invocation` [V], `ucan2025revocation` [V, release candidate].
- OAuth family: `rfc6749` [V], `rfc8693` [V], `rfc9396` [V], `rfc9449` [V], `rfc7009` [V], `rfc7800` [V], `spiffe2026` [V], `spiffe2026id` [V]; `kasselman2026aims` UNVERIFIED (abstract only).
- Agent delegation: `suresh2026agentcap` [V, v2], `niyikiza2026aat` [V], `correa2026capbinding` [V], `veski2026capmas` [V], `trantruong2026delegateguard` [V], `south2025authdelegation` [V]; `south2025position`, `asor2026agentdelegationchain`, `li2026oauthdelegatedauthz`, `mcguinness2026mission` UNVERIFIED (abstract/metadata only).
- Agent defences: `shi2025progent` [V], `tsai2025conseca` [V], `debenedetti2025camel` [V-partial], `wu2025isolategpt` [V-partial], `costa2025fides` [V-partial], `li2026ace` [V-partial], `wu2024fsecure` [V-partial], `zhu2025melon` [V-partial]; `kim2025pfi`, `zhong2025rtbas` UNVERIFIED (abstract only).
- Chameleon/crypto: `diazsanchez2026zerotrust` [V], `diazsanchez2025dnssec` [V], `krawczyk2000chameleon` [V], `derler2019pch` [V-partial]; `ateniese2004keyexposure`, `chen2004keyexposure`, `camenisch2017chet`, `ateniese2017redactable` UNVERIFIED content.
- Benchmarks: `debenedetti2024agentdojo` [V-partial], `zhan2024injecagent` [V-partial].

## (d) Do not claim

- Any content of UNVERIFIED-content papers beyond their abstract/title (e.g. no AdM theorem or "AdM §x, Eq. y": `novelty_analysis.md:95`).
- That [1] does multi-hop delegation (`novelty_analysis.md:94`).
- ch-dl timings comparable with [1] Tables 4/5 (`novelty_analysis.md:96`; D15).
- Novelty of signed attenuable tokens, PoP over args, or offline holder delegation (`novelty_analysis.md:83-85`): AAT -02 prior art.
- Novelty of residual-harm measurement or multi-treatment comparison (`novelty_analysis.md:87-88`).
- Taint or step-up as new (`novelty_analysis.md:98`).
- CapAuth as an OAuth profile or interoperable (`novelty_analysis.md:97`).
- CaMeL "capabilities" = cryptographic tokens.
- Novelty beyond PRD §2.1 (`docs/PRD.md:54-58`).
- Phase I gap statement or `RESEARCH_GAP.md` §4 wording reused (D20).

## (e) Figures/tables

- None from kit-tables. Optional team-built comparison table from `01_literature/literature_matrix.csv` (columns: holder binding, offline attenuation, PoP coverage, who sets scope).

## (f) Page budget

- 2.25 pages (about 0.4 per strand).
