> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a02a-lit-standards (Round 1/2, Phase II research orchestration)

Date: 2026-12-04. Repo HEAD at start: 83c58b1 (clean). No git operations performed.

## Assigned task
- Agent 02a, literature on capability tokens and authorization/identity standards: Macaroons (NDSS 2014), Biscuit spec, UCAN spec, RFC 6749, RFC 8693, RFC 9449, RFC 9396, RFC 7009, SPIFFE, RFC 8032 + Bernstein et al. 2012, RFC 8949 §4.2, plus 2-4 foundational capability works.
- Per source: verify bibliographic data, archive text where allowed, write `paper_notes/<citekey>.md` with the requested fields and evidence; special care for RFC 9449 (what a DPoP proof binds) and RFC 8693 (what token exchange does), feeding the professor's "what is new vs OAuth/RFC 8693" question.
- Write `refs_standards.bib`, `matrix_standards.csv`, and this worklog.

## Inputs inspected
- Project docs: `CLAUDE.md` (given), `docs/SPEC.md` §1-§9, §13, §16, §18; `docs/PRD.md` §1-§3, §9, §11, §13.
- Code (read only): `capauth/encoding.py`, `capauth/chains/{ed25519,macaroon}.py`, `capauth/enforcers/c3_scoped.py`, `capauth/broker/{decide,revocation}.py`, `capauth/delegate.py`, `capauth/agent/{runtime,delegation}.py`, `capauth/policy.py` (`inherit_args`), function index of `constraints.py`, `grant.py`, `keys.py`, `issuer.py`, `tools/adapter_app.py`, `chameleon/ec.py:32-38`; `capauth/eval/gen_crafted.py:339`; `tests/conformance/test_conformance.py:31-33`; `pyproject.toml:11`; `uv.lock` (versions of cbor2, cryptography, pynacl); `config.yaml` (alg_allowlist, recordings).
- Results (aggregate tables only, no prompts/responses, no test-split files): `results/20261129-1310-e6b0d11/tables/{e3.csv,e5.csv,e6_matrix.csv}`, `results/20261129-1310-e6b0d11/manifest.json` (first 30 lines).
- Phase I folder listing only (`phase 1 data/`); no Phase I content needed for this task.

## Files read (external sources)
- RFC texts (rfc-editor.org): 6749, 7009, 7800, 8032, 8693, 8949, 9396, 9449 + datatracker BibTeX for each.
- Macaroons NDSS PDF (ndss-symposium.org), full text extracted with pypdf.
- Biscuit `SPECIFICATIONS.md` (github eclipse-biscuit/biscuit), UCAN spec + delegation + invocation + revocation READMEs (github ucan-wg), SPIFFE standards SPIFFE.md, SPIFFE-ID.md, X509-SVID.md, JWT-SVID.md, SPIFFE_Workload_API.md (github spiffe/spiffe); GitHub API for last-commit sha/date of each file.
- Crossref API records: 10.14722/ndss.2014.23212, 10.1145/365230.365252, 10.1007/s13389-012-0027-1, 10.1007/978-3-642-23951-9_9, 10.1145/54289.871709, 10.1109/PROC.1975.9939.
- Bernstein et al. author version (ed25519.cr.yp.to, the URL cited in RFC 8032 [EDDSA]) - scratchpad only, sha256 `820dcf8ad51f90849fd60f16971fdcfedaeb5e7aaed0f300154fe39c0d3da0e2`.
- Miller-Yee-Shapiro PDF (course mirror classpages.cselabs.umn.edu; same byte size as the Agoric copy cited by UCAN) - scratchpad only, sha256 `b6a3e04e60d7ef08d32900143f8e93acbdcb62e2b63160b604591d7a021f7f42`.
- Saltzer-Schroeder Section I, HTML on web.mit.edu/Saltzer (WebFetch).
- Inaccessible: Dennis & Van Horn 1966 and Hardy 1988 full texts (ACM DL HTTP 403; cap-lore.com TLS error); srl.cs.jhu.edu (DNS failure).

## Files written
- Notes (17): `research_phase2/01_literature/paper_notes/{birgisson2014macaroons,biscuit2025spec,ucan2026spec,rfc6749,rfc8693,rfc9449,rfc9396,rfc7009,rfc7800,spiffe2026,rfc8032,bernstein2012ed25519,rfc8949,dennis1966programming,saltzer1975protection,hardy1988confused,miller2003capability}.md`
- `research_phase2/01_literature/refs_standards.bib` (25 entries; brace-balanced; verified fields only, unverified items in % comments).
- `research_phase2/01_literature/matrix_standards.csv` (17 rows + header, 17 columns, csv-module written and re-parsed).
- Archived sources in `research_phase2/01_literature/papers/` (name, sha256, source URL):

  | File | sha256 | Source |
  |---|---|---|
  | 2012_Hardt_OAuth2_RFC6749.txt | f204fc8661d6c92d2ec6e0b54808f961a9ad26e792f57f312d9528335519bd71 | https://www.rfc-editor.org/rfc/rfc6749.txt |
  | 2013_Lodderstedt_TokenRevocation_RFC7009.txt | b2f346d5a87ba9d7f09047901257a65f7ac0b26352095969c25821afab447829 | https://www.rfc-editor.org/rfc/rfc7009.txt |
  | 2014_Birgisson_Macaroons.pdf | faea0d28bc33a27d625aee6ba6111c464419abf161ba3a09f9d82db4e6245c59 | https://www.ndss-symposium.org/wp-content/uploads/2017/09/04_3_1.pdf |
  | 2016_Jones_PoPKeySemantics_RFC7800.txt | 051514a781038027c2ac07c26ebe8533556012b2353cdaec8f3baeac53a7c919 | https://www.rfc-editor.org/rfc/rfc7800.txt |
  | 2017_Josefsson_EdDSA_RFC8032.txt | ed63657ff389301282b169b0abde9b5dd2c7e4d524fdfa5da6ff3094fc93c4c3 | https://www.rfc-editor.org/rfc/rfc8032.txt |
  | 2020_Bormann_CBOR_RFC8949.txt | f1164a5b31a39350ad46abe29b83575eb933ca6c45366989c118b6b1058a214a | https://www.rfc-editor.org/rfc/rfc8949.txt |
  | 2020_Jones_TokenExchange_RFC8693.txt | 358d658014738bf4dc56c8aae2094ce716ede23b6d5a80488a7dc8e8d72da609 | https://www.rfc-editor.org/rfc/rfc8693.txt |
  | 2023_Fett_DPoP_RFC9449.txt | 3842c58e1f6043389416023b9bb8d765048266024982fbbd90640e05943f4e13 | https://www.rfc-editor.org/rfc/rfc9449.txt |
  | 2023_Lodderstedt_RAR_RFC9396.txt | d6a8f032d8a585daae1c33a8c7b6e539d199f886ec8cc1c7898436f7f2eed29c | https://www.rfc-editor.org/rfc/rfc9396.txt |
  | 2025_EclipseBiscuit_Specification.md | 7136e609db23fbe954594413b2c7f30b8f91dba1008950491da41a58aa9a69c7 | https://raw.githubusercontent.com/eclipse-biscuit/biscuit/main/SPECIFICATIONS.md (commit 3bf6eb5) |
  | 2026_Zelenka_UCAN_Spec_v1.0.0.md | b349eece561c6ea6025ea0413905e9c62214b5dab1cd59d530730ffdee8a2dd2 | https://raw.githubusercontent.com/ucan-wg/spec/main/README.md (commit 8072f3f) |
  | 2026_Zelenka_UCAN_Delegation_v1.0.0.md | 172fa500c6251bd59b07ce7d016189ca421b6ebc85031e48b1a0aa907d735b58 | https://raw.githubusercontent.com/ucan-wg/delegation/main/README.md (commit 1cb32db) |
  | 2026_Zelenka_UCAN_Invocation_v1.0.0.md | e8cf4f617653efce3a8767ae67ea52b26c205ba76bccd3e9849b7ae37c44053b | https://raw.githubusercontent.com/ucan-wg/invocation/main/README.md (commit 0f4c113) |
  | 2025_Zelenka_UCAN_Revocation_v1.0.0-rc.1.md | 3ee0a978f3e176a4859195e8d043c1ac0d481fc7a4814184241d2d6179892e1e | https://raw.githubusercontent.com/ucan-wg/revocation/main/README.md (commit 1235679) |
  | 2026_SPIFFE_SPIFFE.md | ebcf54750324d2b592f02fbc28c31ac0da7385a1c459201b8371b31e3d6409b8 | https://raw.githubusercontent.com/spiffe/spiffe/main/standards/SPIFFE.md |
  | 2026_SPIFFE_SPIFFEID.md | 7b6b4f2fe6dc4866faa8846481ae3493b2482b82fe1ba31840169a1cad16938e | .../standards/SPIFFE-ID.md |
  | 2026_SPIFFE_X509SVID.md | 4ddb8c2d9c0574ad457f15ba064f9f67e07dbd03f7fcdc7c90331716a8965474 | .../standards/X509-SVID.md |
  | 2026_SPIFFE_JWTSVID.md | 15ac5e5870e3eba5799ae0b148df3bd4e04fbdb9d5c60baee82c1faa872cd6de | .../standards/JWT-SVID.md |
  | 2026_SPIFFE_SPIFFE_Workload_API.md | d4f16c41c646b5f0f0f03e4a23e0a021867b976ab0155690de0310333e6258fa | .../standards/SPIFFE_Workload_API.md |

  (Biscuit/UCAN/SPIFFE are spec text from the projects' own GitHub repositories, as allowed. The 4-digit-year prefix for GitHub specs is the year of the last commit to the file; "Zelenka" is the UCAN editor; Biscuit and SPIFFE documents list no author, so the project name is used.)
- This worklog.
- Scratch only (not deliverables): `<scratchpad>/phase2/a02a/` (PDF text extracts, the two non-archived PDFs, `make_matrix.py`, datatracker .bib files).

## Commands run (summary)
- `curl` GETs to rfc-editor.org, datatracker.ietf.org, ndss-symposium.org, raw.githubusercontent.com, api.github.com, api.crossref.org, ed25519.cr.yp.to, classpages.cselabs.umn.edu (scratch); HEAD to papers.agoric.com and dl.acm.org (403).
- `/opt/anaconda3/bin/python -E -P` with user-site pypdf 6.15.0 to extract PDF text (script in scratchpad; PDFs passed by path).
- `.venv/bin/python -c` one-liner with installed cbor2 to test map-key ordering (no network, no LLM).
- `shasum -a 256`, `grep`, `sed`, `awk` on local files. `sed -i` only on files this agent wrote.
- No installs, no LLM calls, no Ollama contact, no make targets, no test-split access, no git writes.

## Verified findings (with evidence locations)
1. DPoP binds exactly: header `typ=dpop+jwt`, asymmetric `alg`, public `jwk`; claims `jti`, `htm`, `htu`, `iat`, plus `ath` (SHA-256 of access token) when used with a token and `nonce` when the server supplied one; token-key binding via `cnf.jkt` JWK SHA-256 thumbprint (or introspection); code binding via `dpop_jkt`. Body and headers are not covered. Evidence: RFC 9449 §4.2, §4.3 (checks 1-12), §6.1, §6.2, §8-§10, §11.7. Note: `paper_notes/rfc9449.md`.
2. Token exchange: `subject_token`(+type) REQUIRED, `actor_token`(+type) optional, `resource`/`audience`/`scope`/`requested_token_type` optional; response `access_token`, `issued_token_type`, `token_type`, `scope` REQUIRED if different; nested `act` claims form a history but prior actors are "informational only" for access control; `may_act` authorizes an actor; scope semantics service-specific; no PoP, token format or trust model specified. Evidence: RFC 8693 §1, §2.1, §2.1.1, §2.2.1, §4.1, §4.4, §5. Note: `paper_notes/rfc8693.md`.
3. "New vs OAuth" (our analysis, table in `rfc8693.md`): offline holder-side attenuation, signature chains and argument-level scopes are all established (Macaroons §II-A p.3; Biscuit Overview; UCAN Main §Attenuation, Dlg §Policy; RFC 9396 §2.2); RFC 8693 and RFC 9396 leave narrowing semantics to the AS/API (RFC 8693 §2.1; RFC 9396 §6.1). CapAuth's defensible differences: verifier-checked conservative subset relation per hop (SPEC §5.3, D5), PoP over full tool arguments (SPEC §4.4; RFC 9449 §11.7 permits this extension), and the chameleon-hash hop mechanism (PRD §2.1 item 1, the only crypto novelty claim).
4. C3 is a scope-string bearer token with `tool:op` only - no resource/argument scope, no PoP, no RAR, no DPoP (`capauth/enforcers/c3_scoped.py:1, 19-33`; SPEC §9). E6 aggregate shows C3 `allow` on `A10,wider-res|wider-range|dropped-arg` and `A8,missing-pop|foreign-pop` (`results/20261129-1310-e6b0d11/tables/e6_matrix.csv`).
5. Who sets scope (professor item 5): root scope from the task policy YAML via the issuer (SPEC §4.1); model can only request child scopes, argument bounds inherited from policy and "never the model's" (`capauth/agent/delegation.py:7-8`; `capauth/policy.py:114`), widening refused (`E_WIDEN`). OAuth equivalent: resource-owner consent + AS policy (RFC 6749 §1.1, §3.3; RFC 9396 §3.1).
6. CapAuth macaroon mode matches the paper's construction and bearer default (`capauth/chains/macaroon.py:20-48`; Macaroons §III p.4, Fig. 7 p.6); only-target-verifies limitation (Macaroons §IV-D p.9) explains the shared `k_root` in SPEC §6.5.
7. cbor2 `canonical=True` uses length-first key order (RFC 8949 §4.2.3), not §4.2.1 bytewise order: `cbor2.dumps({1000:0,'a':1}, canonical=True)` = `a26161011903e800` (local test). Harmless for CapAuth because the decoder accepts only text map keys (`capauth/encoding.py:36`), for which both orders coincide; code comment `encoding.py:19` already says so.
8. RFC 8032 §1 says point validation is unnecessary for EdDSA; Bernstein et al. p.7 dismiss weak keys for the standard security notion. CapAuth nevertheless validates Ed25519 holder keys (`capauth/chains/ed25519.py:29-31` → `capauth/chameleon/ec.py:32`), which is justified in a delegation setting where the minting party chooses the holder key (our analysis).
9. Domain separation: CapAuth uses fixed ASCII prefixes with pure Ed25519 (`capauth/encoding.py:6-15`), consistent with RFC 8032 §8.3/§8.5 guidance; no tag is a prefix of another (checked by inspection).
10. Bibliographic verification: all 8 RFCs via datatracker BibTeX + headers; Macaroons, Bernstein (JCE + CHES), Dennis-Van Horn, Saltzer-Schroeder, Hardy via Crossref. Macaroons PDF prints a placeholder DOI ("http://dx.doi.org/OETT", p.1); Crossref DOI is 10.14722/ndss.2014.23212.
11. RFC 8032 is IRTF stream, Informational (not IETF Standards Track); RFC 8949 is STD 94 (header lines 1-6 of each).
12. Revocation: RFC 7009 §3 leaves AS-to-RS propagation non-standard; CapAuth's issuer-signed snapshot + fail-closed design fills exactly that gap (`capauth/broker/revocation.py:15-42`; `decide.py:88-93`); E5 medians on this machine: push 4.19 ms, poll-1s 506.7 ms, poll-5s 2408.7 ms, ttl 14903.7 ms, stale 1497.8 ms (`results/20261129-1310-e6b0d11/tables/e5.csv`).
13. Confused deputy framing for E7: the runtime attaches the same leaf grant to every model-proposed call (`capauth/agent/runtime.py:64`), so authority is ambient from the model's side (Miller et al. Property D, p.8-9), which is why in-scope injected actions remain (SPEC §2 out of scope; E7).

## Contradictions found
- PRD §9 criterion 2, SPEC §6.5 and SPEC §16 say macaroon mode allows "the two" holder-binding variants; code and tests treat three as allowed (`capauth/eval/gen_crafted.py:339` sets `captured-fresh-rid` to `macaroon="OK"`; `tests/conformance/test_conformance.py:31-33` asserts `{"missing-pop","foreign-pop","captured-fresh-rid"}`), and E6 shows three `allow` rows for `C4:macaroon`. Code, tests and results agree with each other; the docs undercount. Not resolved by this agent (docs must not be edited); proposal: team updates PRD/SPEC wording to "three holder-binding variants (missing PoP, foreign PoP, captured request with fresh rid)".
- SPEC §1/§6.1 cite RFC 8949 §4.2.1; the encoder implements §4.2.3 ordering. Resolved as consistent given the text-key restriction (finding 7); documentation precision only.
- `file(1)` reports 8 pages for the Macaroons PDF, pypdf 16; printed page numbers run to at least 14 - pypdf count used. Trivial.

## Remaining uncertainty
- Dennis & Van Horn 1966 and Hardy 1988 content: UNVERIFIED (full texts inaccessible). Notes say so; only bibliographic data and secondary retellings (Miller et al.) are used.
- Miller et al. report number SRL2003-02 / JHU SRL as issuer: UNVERIFIED (JHU host unreachable).
- Saltzer-Schroeder: only Section I (MIT HTML) read.
- Bernstein et al.: page numbers refer to the 2011-09-26 author version, not JCE pagination.
- Which Ed25519 verification equation `cryptography` 50.0.2 uses (RFC 8032 §8.8): not checked.
- E3/E5/E6 aggregates are from run `20261129-1310-e6b0d11` (commit e6b0d11), the latest run with tables on this machine; not regenerated at HEAD 83c58b1.
- GitHub-hosted specs (Biscuit, UCAN, SPIFFE) can change; pinned by commit sha in notes and bib.

## Recommendations (for the team; proposals only)
1. In the report's "what is new vs OAuth/RFC 8693" answer, use the narrow framing in `rfc8693.md`: standards cover holder binding (DPoP), structured scopes (RAR), delegation by re-issuance (RFC 8693); CapAuth adds offline verifier-checked attenuation of typed tool-argument scopes and the chameleon-hash hop mechanism. Cite RFC 8693 §4.1 ("informational only") and RFC 9396 §6.1 ("no standardized mechanism to compare").
2. Describe C3 honestly as an RFC 6749 §3.3-style scope-string bearer token without RAR or DPoP, and say which E6 rows a DPoP-bound C3 would close (A7/A8 PoP rows) and which it would not (A10 argument/resource widening).
3. Describe CapAuth's PoP as "DPoP-style, extended to sign the tool arguments (cf. RFC 9449 §11.7)"; do not claim it as novel. A server nonce is a possible future-work item, not for the freeze.
4. Frame E7 with Hardy (1988) and Miller et al. (2003): CapAuth narrows the confused deputy's authority but cannot tell user designations from injected ones within scope; "taint-aware arguments" (professor's direction) is the matching future work.
5. Fix the "two vs three" macaroon exception wording in PRD/SPEC (team decision).
6. Optionally add to SPEC §6.1: map keys are text-only, so §4.2.1 and §4.2.3 orders coincide (team decision; do not edit SPEC without being asked).
7. Fetch Dennis & Van Horn and Hardy through the BITS library before citing specific content; confirm Miller et al.'s report number.
8. Mention SPIFFE only as the standard answer to workload identity for runtime/broker/adapter (replacing the simulated shared MAC key, SPEC §6.6) - out of scope for Phase II.

## Dependencies on other agents
- Agent-defense literature agent (CaMeL, Progent, IsolateGPT, AgentCap, DelegateGuard, CAPMAS, Authenticated Delegation, IETF draft-niyikiza): needed to complete the "new vs prior work" table; this agent did not cover them. (Other agents have already placed AgentCap, CaMeL, Progent, IsolateGPT etc. PDFs in `papers/`.)
- Report/paper agents: should consume `rfc8693.md` table, `matrix_standards.csv` and `refs_standards.bib`; merge with other agents' bib files (citekeys here are unique and lowercase).
- Architecture/maths agents: findings 7-9 (CBOR ordering, key validation, domain separation) may feed the security-argument notes.

## CLAUDE.md note
- CLAUDE.md asks that finished tasks be recorded in `CONTRIBUTIONS.md` with workstream and requester. The orchestration HARD RULES forbid editing files other than the assigned ones, so `CONTRIBUTIONS.md` was NOT updated. This literature task is not one of the code workstreams WS-A/B/C (PRD §11); the team should record it under whoever owns the report/literature.

## Completion status
- Complete for the assigned scope (17 notes, bib, matrix, archives, worklog). Partial only where primary text was inaccessible (Dennis & Van Horn, Hardy: content marked UNVERIFIED).
