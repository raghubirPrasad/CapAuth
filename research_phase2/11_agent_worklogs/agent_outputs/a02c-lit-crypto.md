> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a02c-lit-crypto (Round 1)

Date: 4 Dec 2026. Repo HEAD 83c58b1 (branch main). No repo file outside my assignment was edited; no git commands with side effects; no LLM calls; no test-split data opened.

## Assigned task
Literature on chameleon/trapdoor hashes and the Phase I corpus: KR (NDSS 2000), Ateniese–de Medeiros (SCN 2004) and the exact construction CapAuth uses, Phase I ref [1] (mechanism, equations, delegation, evaluation, venue), the DNSSEC delegation paper (papers/02), further directly relevant chameleon-hash / sanitizable / redactable / delegation work; classify all Phase I references; extract venue/date-window rules; write paper notes, bib, matrix, and a source-vs-SPEC §6.4 equation comparison.

## Inputs inspected
- Repo: `docs/SPEC.md` (§1, §6, §7, §18, §19), `docs/PRD.md` (grep for chameleon/[1]/venue lines), `capauth/chameleon/{base,dl,ec}.py`, `capauth/chains/chameleon.py`, `capauth/encoding.py`, `CLAUDE.md`.
- Phase I: all 8 PDFs in `phase 1 data/New reports/`, all 3 in `phase 1 data/papers/` (+ `download_status.md`), `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` (bibliography l.309-326, scope l.87-97), the Overleaf zip listing, `phase 1 report.pdf`, `phase 1 data/research/{search_log.md,paper_matrix.csv,gap_and_phase2.md}`, `phase 1 data/references/searchable_encryption.bib`, `phase 1 data/oldchat.md` (grep for venue/window).
- Course: `../Cryptography/Project Materials/{Instruction 1.pdf, Mid-sem Report Instructions.pdf, Cryptography Report Phase 1 and 2.pdf}`, `../Cryptography/BITS F463-CRYPTOGRAPHY-Final.docx` (converted with macOS `textutil`).
- Other agents' outputs (read only): `research_phase2/00_context/course_requirements.md` §8, `research_phase2/01_literature/paper_notes/shi2025progent.md`, `refs_agents.bib` header, `matrix_agents.csv` header (to match structure and columns).

## External sources
| Source | What was obtained | Result |
|---|---|---|
| https://www.ndss-symposium.org/ndss2000/accepted-papers/ and /ndss2000/chameleon-signatures/ | KR paper page and PDF link | PDF downloaded |
| https://www.ndss-symposium.org/wp-content/uploads/2017/09/Chameleon-Signatures-paper-Hugo-Krawczyk.pdf | KR full text | `papers/2000_Krawczyk_ChameleonSignatures.pdf`, sha256 c7cc2dfdcf245468162950b8bc7f08a603bb71999bc0ec5e3b8e469144924f2f |
| https://www.ndss-symposium.org/wp-content/uploads/2019/02/ndss2019_02A-3_Derler_paper.pdf | Derler et al. NDSS 2019 | `papers/2019_Derler_PolicyBasedChameleonHash.pdf`, sha256 2beb7d1248eaff38a71115d0b2e60a107c8ea1050f69ca7d9bc456f633b02774 |
| eprint.iacr.org abstract pages 1998/010, 2004/243, 2004/038, 2009/035, 2016/757, 2017/011 | titles, authors, dates, abstracts | read via WebFetch |
| eprint.iacr.org PDFs (1998/010.pdf, 2004/243.pdf); www.iacr.org/archive/pkc2017/... | full texts | **HTTP 403** (plain curl and WebFetch). A retry with a browser user-agent was refused by the permission system and not attempted again |
| Springer chapter pages (AdM) | metadata | redirect to login; not accessed |
| https://iris.uniroma1.it/handle/11573/431411 (OpenAlex location for AdM) | possible open copy | HTTP 403 |
| api.crossref.org (19 DOIs), api.semanticscholar.org, api.openalex.org | metadata, OA status | AdM: OA "closed" in both indexes |
| arxiv.org/abs/2409.20002, 2412.20154, 2308.01539 | papers/03 venue, papers/01 identity, VCTP | read |
| WebSearch (8 queries) | AdM copies; chameleon-hash + agent/capability/delegation work | no chameleon-hash-based agent authorization work found (2 queries only; bounded) |

## Commands run (all read-only on the repo except writing my assigned files)
- `osascript -l JavaScript <scratchpad>/pdf2txt.js <pdf>`: PDF text via macOS PDFKit (no pdftotext/pypdf on this machine). Output in scratchpad `phase2/txt/`.
- `osascript -l JavaScript <scratchpad>/pdfpage2png.js <pdf> <page>`: page images, used for [1] p.5 and all KR pages (KR text layer is garbled).
- `curl` downloads listed above; `shasum -a 256` on all Phase I PDFs and downloads; `textutil -convert txt` on the course handout; `grep`/`sed` on repo files; a Crossref lookup script in the scratchpad run with `/opt/anaconda3/bin/python -I`; a CSV writer with a column-count assertion.

## Files written
- `research_phase2/01_literature/chameleon_equations_from_sources.md`
- `research_phase2/01_literature/phase1_reference_classification.md`
- `research_phase2/01_literature/refs_crypto.bib` (14 entries)
- `research_phase2/01_literature/matrix_crypto.csv` (13 rows, 17 columns, same header as `matrix_agents.csv`)
- `research_phase2/01_literature/paper_notes/{diazsanchez2026zerotrust, diazsanchez2025dnssec, krawczyk2000chameleon, ateniese2004keyexposure, derler2019pch, camenisch2017chet, ateniese2017redactable, chen2004keyexposure}.md`
- `research_phase2/01_literature/papers/2000_Krawczyk_ChameleonSignatures.pdf`, `.../2019_Derler_PolicyBasedChameleonHash.pdf`
- this worklog

## Verified findings (evidence)
1. [1] is Díaz-Sánchez, Almenarez-Mendoza, Campo-Vázquez, García-Rubio, FGCS 176 (2026) art. 108227, doi 10.1016/j.future.2025.108227, online 31 Oct 2025, CC BY (PDF p.1; Crossref). Phase I bib r1 is exact (tex l.311).
2. [1] §3.2.1 p.5 writes `chash_D(m, r, s) = (r − (y^e · g^s mod p)) mod q`, `e = H(m, r)`, opening `r' = (chash + g^{k'} mod p) mod q`, `s' = k' − e'x mod q`, `p = kq + 1` "typically with k = 2", attributing it to refs [36] (AdM, SCN) and [37] (Camenisch et al., PKC 2017) (p.5, p.14-15). SPEC §6.4's citation statements are all correct (equations file §5).
3. CapAuth code implements SPEC §6.4 equation for equation (`capauth/chameleon/base.py:16-58`, `dl.py`, `ec.py`, `encoding.py:66-70`). One SPEC/code gap: the code rejects non-canonical openings (`r ≥ q`, `s = 0`, `s ≥ q`, `base.py:29-34`); SPEC §6.4 does not state this (D12).
4. [1] and the DNSSEC paper write the trapdoor as `x ∈ Z_p*` ([1] p.5; DNS manuscript p.5); KR Fig. 1 p.6 has `x ∈ Z_q*`, as SPEC and code do (D1).
5. SPEC's challenge `e = H_q(...)` is full-size mod q, so ch-dl verification does a ~2047-bit `y^e`; [1] leaves `e`'s length unspecified. ch-dl timings are not comparable to [1]'s tables without saying so (D3).
6. SPEC's hash-derived anchors work only because an AdM-type opening needs just the hash value; a KR collision needs the old `(m, r)` (KR p.5; [1] p.5) (D6).
7. The security property CapAuth needs (no new opening of a reused anchor after many openings) is stronger than key-exposure freeness per Derler et al. 2019 (p.6 fn 6; App. A p.13). SPEC §6.4 argues only non-exposure of `x` (D14).
8. [1] §4.2 p.10 shows that knowing `k'` for one opening gives the trapdoor: nonce secrecy and uniqueness are essential (D13; code uses `secrets`, `base.py:38-45`).
9. DNSSEC paper: IoT-J 12(21) 45663-45679, 2025 (CentAUR cover), same group as [1]; its equations are KR one-random form; implementation uses AdM/CHET (p.5); pattern-record check precedes collision and signature (p.12), matching SPEC §7 D5/D6-before-D8-D10.
10. [1] Table 4 shares exact numbers with DNSSEC Tables VII-VIII; DNSSEC DL collision times (2-3 µs) look like KR-style collisions (inference) (D17).
11. Phase I classes vs proposed: r1 Direct; r5 Supporting; r2, r4 Contextual; r3, r6, r7, r8 Out of scope (matches the professor's "off topic" list); papers/02 Direct; papers/01 duplicate of r6; papers/03 out of scope, TIFS acceptance only per arXiv comment.
12. Venue/date rules: Phase I used instructor-listed journals (TDSC, IoT-J, FGCS; search_log also names TIFS) and an Oct 2024-Oct 2026 window that the chat calls "our agreed window" (tex l.89, l.95; oldchat l.48; search_log l.3-5). The instructor's list itself is not on this machine. Course templates state no venue or date rule (Mid-sem Instructions p.4).

## Remaining uncertainty
- AdM full text unread: exact construction location, parameter ranges, theorem and model are UNVERIFIED. Same for Camenisch 2017, Ateniese et al. 2017 (possible source of "enhanced collision resistance" for this DL hash), Chen 2004/2009.
- LNCS volume numbers for AdM (3352, web snippet) not verified.
- DNSSEC final IEEE pagination only from the repository cover page.
- papers/03 final TIFS publication data not found.
- Whether the Phase I venue/date screen binds Phase II.
- The novelty check for "chameleon-hash delegation for agents" was two web searches; it found nothing, which is weak evidence.

## Recommendations
1. A team member with library or browser access reads AdM (ePrint 2004/243) and Ateniese et al. 2017 (ePrint 2016/757) and fills in §6 of the equations file. Highest priority for the report's security section.
2. Report wording: cite the formula as written in [1] §3.2.1 p.5; call ch-ec "our adaptation with an informal argument" (SPEC already says so); state the needed property (unforgeable openings of a fixed anchor under chosen-message openings) explicitly, as an assumption unless a proof is cited (D14).
3. Proposal (not made: SPEC is off limits): add the canonical-form rule for openings to SPEC §6.4 (D12).
4. When E3 timings are reported next to [1]'s, state hardware, key size and the full-length `e` (D3) and do not use the DNSSEC collision times (D17).
5. Drop r3, r6, r7, r8, papers/01, papers/03 from the survey; add the DNSSEC paper, KR, AdM, Macaroons (subject to the venue decision).

## Dependencies on other agents
- 03_mathematics: security argument for D14 (Schnorr-like shape of an opening; random-oracle treatment of hashed F in ch-ec).
- a01-context: venue/date-window question to the instructor (`00_context/course_requirements.md` §8, question 3).
- Agents literature agent (a02b): Macaroons, OAuth/RFC 8693 notes referenced from the classification file.
- Report/presentation agents: use `phase1_reference_classification.md` §1-2 for the survey rewrite.

## Completion status
Complete for everything reachable from this machine. Partial for AdM (and the other metadata-only papers) because their full texts are inaccessible here; all such items are marked UNVERIFIED.
