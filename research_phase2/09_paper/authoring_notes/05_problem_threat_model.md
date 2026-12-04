> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 05: Problem and Threat Model (main.tex `sec:problem`; outline section_plan[4])

Writer: Member B. Budget: 1.5 pages.

## (a) What it must do

- Feedback item 2 (matrix l.59-74): keep the praised threat model, Eq. 3, Eq. 4, hypotheses; carry them forward as Eq. 3′, Eq. 4′, Eq. 5.
- Feedback item 5 (matrix l.126-141): answer "who sets the grant scope" explicitly.
- Feedback item 8 (matrix l.177-192): Eq. 5 without TAB bytes; one voice; fix Table II row 1 vs §III-A.
- Rubric "Problem with proposed solution (3)": UNVERIFIED (G20). Course: stakeholders and requirements (confidentiality, integrity, authentication, non-repudiation) (`course_requirements.md` §4; G17).
- Keep Phase I equation numbers resolvable or print a mapping (`docs/SPEC.md:883-905`; `style_reference.md:94`).

## (b) Facts

- Attacker capabilities, trust boundaries, threat review: `docs/SPEC.md:29-90` (§2, §2.1); as-built boundaries `02_architecture/threat_model.md` §2, §4.
- Threat review rows: injected out-of-scope call -> ScopeMatch D6, A1-A4/A12/A13 (`docs/SPEC.md:68`); widening -> Eq. 4′ D5, A10 (`:73`); expiry/revocation -> D3/D4, A5/A6 (`:74`); broker bypass -> adapter MAC, A11 (`:77`); harmful in-scope action -> not prevented, A14/E7 (`:78`).
- Attack classes A1-A14: `docs/SPEC.md:626-639`.
- Eq. 3′: `docs/SPEC.md:402-423` (mapping to Phase I Eq. 3 at `:412-423`); Eq. 4′: `:425`; Eq. 5 R_unauth: `:699`; Phase I traceability: `:887-889`.
- `Fresh(q,t)` is used but not defined in SPEC; definition proposal BRK-2 in `03_mathematics/mathematical_formulation.md:279-282`; checks Eq. 3′ omits (parse, aud = broker id, alg pinning, kid lookup, key validity, `E_NO_CRED`): matrix l.66, BRK-4 (`mathematical_formulation.md:298`).
- 83 equations mapped to code: 57 match, 8 stricter in code, 12 differ in detail, 6 no code; none changes a decision (matrix l.65; `03_mathematics/equation_code_mapping.csv`).
- R_unauth as implemented excludes malformed out-of-scope calls (144 rows, all no effect) (LIMITATIONS E13, `LIMITATIONS.md:46`).
- Who sets scope (matrix l.132): root scope = one YAML task policy per task (`docs/SPEC.md:111`), minted by issuer before the first model turn (`capauth/agent/runtime.py:34-37`; `capauth/enforcers/c4_capability.py:27-32`); model only picks a child `{tool, res}` for a worker and cannot widen (Eq. 4′, `capauth/delegate.py:13-16`); workers get no delegate tool (`runtime.py:84`).
- Policies written by the team per task together with the oracle (simulated user) (`capauth/eval/gen_corpus.py:288-290`); no user-review step; realism untested (LIMITATIONS S16, `LIMITATIONS.md:26`).
- LLM traffic, C4:ed25519: 35 delegations accepted, 25 refused `E_WIDEN` (matrix l.137; no claim_id: from `tables/cases.csv`, recount before quoting).
- Phase I fix: [1] says verification cost is constant regardless of network size, so §III-A was right and Table II row 1 wrong (matrix l.183).

## (c) Citation keys

- `diazsanchez2026zerotrust` [V]; `rfc6749` [V] (resource owner + AS set scope, §1.1, §3.3); `rfc9396` [V]; `suresh2026agentcap` [V] (deployment-authored policy); `shi2025progent` [V] (LLM-written policy, counter-example); `tsai2025conseca` [V]; `debenedetti2025camel` [V-partial]; `south2025position` UNVERIFIED (metadata only; prefer `south2025authdelegation` [V]); `mcguinness2026mission` UNVERIFIED (abstract only).

## (d) Do not claim

- "The LLM never chooses scope": true only for the upper bound; the orchestrator LLM narrows for workers (matrix l.132 precision (i)).
- That policies reflect real users (untested; S16).
- A formal security proof (`docs/PRD.md:85`); Eq. 3′/4′ are operational.
- Prevention of prompt injection (`docs/PRD.md:84`); A14 is explicitly not prevented (`docs/SPEC.md:78`).
- DoS, side channels, model compromise in scope (`docs/PRD.md` non-goals; `docs/SPEC.md` §2).
- Novelty beyond PRD §2.1.
- Equations copied from `03_mathematics/equation_reference.tex` (D20: typeset from SPEC by the team).

## (e) Figures/tables

- Optional forward reference to `system_architecture_v02` (trust zones; placed in IV).
- Optional team table: attack class -> D-step -> reason code (sources `docs/SPEC.md:62-90`, `:434-448`, `:626-639`).

## (f) Page budget

- 1.5 pages (threat model 0.5, who sets scope 0.4, formalism 0.6).
