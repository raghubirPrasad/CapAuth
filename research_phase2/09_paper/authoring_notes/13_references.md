> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Sheet 13: References (main.tex `\bibliography{refs}`)

Writer: Member A (bib check), all (keys). Budget: 1.25 pages.

## (a) What it must do

- IEEE or APA style; papers, books, technical documentation (G15, `Mid-sem Report Instructions.pdf` p.4). IEEEtran `\bibliographystyle{IEEEtran}` already set in main.tex.
- Feedback items 3 and 4 (matrix l.76-124): drop/demote Phase I r3, r6, r7, r8; add the named sources.
- Rubric "References (2)": UNVERIFIED (G20). Whether arXiv preprints, IETF drafts and GitHub specs are acceptable: UNVERIFIED (G24; D01, D15).
- Keys only from `refs.bib` (= byte copy of `01_literature/references.bib`, 70 entries; `overleaf/README.md:10`).

## (b) Verification status (from `01_literature/citation_verification.csv`; all 70 have metadata checked)

- Full text read [V] (safe for content claims): `rfc6749`, `rfc7009`, `rfc7800`, `rfc8693`, `rfc9396`, `rfc9449`, `rfc8032`, `rfc8949`, `spiffe2026`, `spiffe2026id`, `spiffe2026x509svid`, `spiffe2026jwtsvid`, `spiffe2026workloadapi`, `birgisson2014macaroons`, `biscuit2025spec`, `ucan2026spec`, `ucan2026delegation`, `ucan2026invocation`, `ucan2025revocation`, `suresh2026agentcap`, `niyikiza2026aat`, `correa2026capbinding`, `veski2026capmas`, `trantruong2026delegateguard`, `south2025authdelegation`, `shi2025progent`, `tsai2025conseca`, `diazsanchez2026zerotrust`, `diazsanchez2025dnssec`, `krawczyk2000chameleon`, `bernstein2012ed25519`, `miller2003capability` (report number UNVERIFIED).
- Partly read [V-partial] (cite only what was read): `debenedetti2025camel`, `wu2025isolategpt`, `costa2025fides`, `li2026ace`, `wu2024fsecure`, `zhu2025melon`, `derler2019pch` (definitions), `debenedetti2024agentdojo`, `zhan2024injecagent`, `saltzer1975protection` (§I only).
- UNVERIFIED content (metadata/abstract only; existence or abstract-level facts only): `kasselman2026aims`, `asor2026agentdelegationchain`, `li2026oauthdelegatedauthz`, `mcguinness2026mission`, `chen2026agentauthzusecases`, `south2025position`, `zhong2025rtbas`, `wang2026agentspec`, `kim2025pfi`, `wang2025agentarmor`, `beurerkellner2025designpatterns`, `zhu2025miniscope`, `goswami2025agenticjwt`, `mellafezuvic2026capabilitygates`, `zhao2026clawguard`, `krawczyk1998chameleonhashing`, `ateniese2004idchameleon`, `ateniese2004keyexposure` (AdM; full text inaccessible), `chen2004keyexposure`, `ateniese2005sanitizable`, `klonowski2006extsanitizable`, `chen2009kefdl`, `camenisch2017chet`, `ateniese2017redactable`, `mukta2023vctp`, `bernstein2011ed25519ches`, `dennis1966programming`, `hardy1988confused`.

## (c) Rules for keys

- Cite AgentCap as v2 (`suresh2026agentcap`; D15).
- Cite one of `bernstein2012ed25519` / `bernstein2011ed25519ches`, not both (`citation_verification.csv` row).
- `south2025authdelegation` (arXiv, read) and `south2025position` (PMLR, metadata only) are the same work: pick one.
- `refs.bib` l.314: a `%` comment containing an `@`; BibTeX may error (`overleaf/README.md:26`).
- `birgisson2014macaroons`: the PDF prints a placeholder DOI; the bib uses the Crossref DOI.
- Phase I r3/r6/r7/r8 are not in `refs.bib` (D15; `01_literature/phase1_reference_classification.md` §1).

## (d) Do not

- Cite a key not in `refs.bib` (`check_paper.py` CITE finding).
- Attribute section/theorem/equation content to UNVERIFIED-content papers (AdM: `novelty_analysis.md:95`).
- Leave `\nocite{*}` in the final source (prints all 70).
- Reuse Phase I reference descriptions verbatim.

## (e) Figures/tables

- None.

## (f) Page budget

- 1.25 pages (about 35-45 entries in IEEEtran two-column at 10 pt; estimate, not measured).
