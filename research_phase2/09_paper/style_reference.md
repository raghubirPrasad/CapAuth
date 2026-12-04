> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Phase I style reference and IEEEtran setup notes for the Phase II report

Agent key `a12-paperorchestra`, 4 Dec 2026. These notes record facts and checklists only: there are no prose sections here. Page numbers ("p.N") refer to the submitted Phase I PDF.

## 0. Sources and which one is authoritative

| Source | sha256 (prefix) | Date | Notes |
|---|---|---|---|
| `phase 1 report.pdf` (repo root) | `200314579de2d325` | PDF CreationDate 2026-11-22. Producer pdfTeX-1.40.29, TeX Live 2026, "LaTeX with hyperref". | **The submitted version.** 10 pages, US Letter (612 × 792 pt, all pages). |
| `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` | `a215ee68312f1767` | file dated 4 Oct 2026 | **An older draft.** It has "Member 2/3" placeholders, a contribution table saying "Contribution to be completed", and the earlier wording. |
| `phase 1 data/report/Cryptographic_Authorization_Overleaf_Project.zip` | `b1c2e3309144989a` | 4 Oct 2026 | `unzip -l` lists `main.tex` (50,164 B) and `README.md` (440 B). Its `main.tex` is **byte-identical** to the `.tex` above (same sha256). The README says to upload it to Overleaf, edit the name placeholders, and that it uses 10-pt IEEE conference layout with Times-compatible fonts. |
| `phase 1 data/tmp/overleaf_agent_auth_project/main.tex` | `1d83126e6b269f85` | earlier | An even earlier draft: no spacing block, no "Mathematical mechanisms" subsection (`diff`). |

**The LaTeX source of the submitted PDF is not on this machine.** The PDF has things none of the `.tex` files have:

- real names and e-mails in the author block;
- the running footer "BITS Pilani, Dubai Campus | N | Cryptographic Authorization for LLM Agents";
- rewritten wording.

PRD §13 Q6 records the same gap. The submitted source is probably on Overleaf; **UNVERIFIED**.

Course format sources:

- `../Cryptography/Project Materials/Mid-sem Report Instructions.pdf`, 5 pp., A4. It carries the header "No AI Generated content" (p.1) and the formatting guidelines (pp.4–5).
- `Instruction 1.pdf`, 2 pp.: what Phases 1 to 3 must contain.
- `BITS F463-CRYPTOGRAPHY-Final.docx`: the evaluation scheme.

No Phase II-specific format document was found. The PRD §14 "20 pages" rubric source is **UNVERIFIED** (see § 11).

## 1. Document class and engine

| Item | Phase I value | Evidence |
|---|---|---|
| Class | `\documentclass[10pt,conference]{IEEEtran}` | `.tex:1` |
| Lockouts | `\IEEEoverridecommandlockouts` | `.tex:2` |
| Paper size | US Letter, 8.5 × 11 in (no `a4paper` option) | PDF mediabox 612 × 792 pt on all 10 pages (pypdf) |
| Engine | pdfLaTeX (the `\ifPDFTeX` branch). The PDF fonts are TeXGyreTermesX and NewTX Type1, which is what `newtxtext,newtxmath` produce. | `.tex:4–13`; PDF font list in § 2 |
| Vertical layout | `\raggedbottom` | `.tex:33` |
| Local TeX | **None installed** (`which pdflatex latexmk` found nothing). Every compile goes through Overleaf (assumed from the zip README). | shell check, 4 Dec |

## 2. Fonts and sizes as measured in the PDF (pypdf text positions)

| Element | Font | Size |
|---|---|---|
| Body text | TeXGyreTermesX-Regular (a Times clone from `newtxtext`) | 10 pt |
| Italic, bold, bold italic | TeXGyreTermesX-Italic, -Bold, -BoldItalic | — |
| Math | NewTXMI, NewTXMI7, txmiaX, txsys | — |
| Title | TeXGyreTermesX | about 24 pt (23.9) |
| Subtitle (`\large\textit`) | | 12 pt |
| Author names | | 11 pt |
| Tables (`\small`) | | 9 pt (pp. 6–7) |
| Footer | | 8 pt |

The course asks for "Times New Roman, 10 pt". `newtxtext` gives a metric-compatible Times clone, not Microsoft's Times New Roman. That is probably acceptable for a LaTeX report, but it is the team's call. The CapAuth figures request "Times New Roman" with STIX as the fallback (`capauth/eval/figures.py:12`).

## 3. Packages and spacing, from the old `.tex`

- **Packages:** `iftex`, `inputenc[utf8]`, `fontenc[T1]`, `newtxtext`, `newtxmath` (pdfTeX) or `tgtermes` + `newtxmath` (XeTeX/LuaTeX), `cite`, `amsmath`, `array`, `tabularx`, `booktabs`, `graphicx`, `textcomp`, `xcolor`, `hyperref` (`.tex:4–30`).
- **Spacing overrides** (`.tex:17–25`):
  - `\parskip` = 0;
  - `\textfloatsep` and `\dbltextfloatsep` = 8 pt;
  - `\floatsep`, `\dblfloatsep` and `\intextsep` = 6 pt;
  - display skips = 5 pt (each with plus/minus glue).
- **Footer:** the submitted PDF has one on pp. 2–10 (none on p.1). No footer package is in the old `.tex`, so the mechanism (probably `fancyhdr`) is **UNVERIFIED**.
- **Unused:** `graphicx` is loaded but the Phase I report has **no figures** (no `\includegraphics` in the `.tex`; none in the PDF).

## 4. Front matter

| Element | Old `.tex` | Submitted PDF |
|---|---|---|
| Title | `\title{…Tool-Using LLM Agents\\ \large\textit{A Bounded Literature Survey and Problem Formulation}}` (`.tex:35–36`) | Same. "Agents" wraps alone onto line 2 of the title (p.1). |
| Author block | Three `\IEEEauthorblockN`/`\IEEEauthorblockA` with "Student ID", "*Cryptography L1*" and the campus; "Member 2/3" placeholders (`.tex:38–53`). Member 2's ID string at `.tex:45` looks mistyped; check it. | Three blocks: name, "*Student, BITS Pilani Dubai Campus*", "Dubai, United Arab Emirates", BITS e-mail. **No student IDs.** (p.1) |
| Contribution statement | A `tabularx` table after `\maketitle` saying "Contribution to be completed" (`.tex:57–65`) | **Missing** (p.1). PRD §14 notes this too. |
| Abstract | `\begin{abstract}` (`.tex:67`) | IEEEtran conference style (bold, run-in "Abstract—"), **about 270 words** (pypdf count). The course asks for 150–250. |
| Keywords | `IEEEkeywords`, 7 terms (`.tex:71–73`) | "Index Terms—", 7 terms. The course asks for 4–6. |
| AI drafting note | `\footnotesize\textit{Draft status: …}` (`.tex:75`) | **Printed under the Index Terms on p.1.** This is professor feedback item 1. |

## 5. Section structure of Phase I (submitted PDF numbering)

| # | Heading | `.tex` line | PDF page |
|---|---|---|---|
| I | Introduction | 77 | 1 |
| II | Review Scope and Method | 87 | 2 |
| III | Literature Survey: A Cryptographic policy and authorization tokens, B Cryptographic protection of LLM computation, C LLM agents that execute or validate actions, D Decentralized coordination and cryptographic network infrastructure, E Mathematical mechanisms reported in the reviewed papers, F Synthesis, G Comparative interpretation | 99–157 | 2–4 |
| IV | Comparison and Research Gap, with an unnumbered `\subsection*{Cross-paper patterns and research gap}` | 165, 215 | 4–5 |
| V | Problem Formulation (Eqs. 3–4, hypotheses) | 221 | 5 |
| — | TABLE I and TABLE II (`table*`, full page each) | 169, 192 | 6, 7 |
| VI | Possible Solution and Evaluation Plan: A Candidate architecture, B Experimental design, C Expected Phase II evidence (preceded by `\clearpage`) | 254–291 | 8–9 |
| VII | Conclusion (preceded by `\clearpage`) | 297–299 | 9 |
| — | References `[1]–[8]` | 309–327 | 9–10 |

SPEC §18 cites Phase I by these numbers (§VI-A, §VI-B, §VI-C, §III-F, Eq. 3, Eq. 4, Eq. 5). The Phase II report should keep these numbers resolvable, or print a mapping.

## 6. Equation conventions

- There are five numbered equations: `equation` with an inner `aligned`, and `\operatorname{…}` for predicates.
- Labels:
  - `eq:icldc-actions` (1);
  - `eq:v2x-signature` (2);
  - `eq:broker-decision` (3), the **Eq. 3** the professor praised;
  - `eq:delegation-constraint` (4), **Eq. 4**;
  - `eq:unauth-rate` (5), R_unauth.
- References in the text are written by hand ("Eqs.~(15)--(16)") rather than with `\eqref`.
- SPEC uses primed versions (Eq. 3′, Eq. 4′; SPEC §7, §18). If the report shows them, amsmath `\tag{3$'$}` gives a primed number. That choice is the team's.

## 7. Defects visible in the submitted PDF (fix checklist)

| # | Defect | Where | Professor / PRD item |
|---|---|---|---|
| 1 | The "Draft status" AI-drafting note is printed | p.1, under Index Terms | Professor item 1; PRD §14 |
| 2 | Eq. (5) renders as "N outext−ofext−scope effects". The `.tex` has **literal TAB characters** where `\text` should be (`.tex:281–282`; `grep -c $'\t'` → 2 lines), probably an escaping slip in generation. | p.8, Eq. (5) | PRD §14 |
| 3 | Table II row 1 says the verification cost changes as the network and rules grow. §III-A says the cost does *not* grow with network size, rule growth or concurrency. | p.7 vs p.2 | Professor item 8 |
| 4 | Table I row 2 begins "I want to ask about decentralized question answering…" (garbled). Row 3 says "We model computation roles…", attributing FLUTE's model to us. | p.6 | Professor item 8; PRD §14 |
| 5 | Broken sentence in §III-G: "The vehicular works [6], [8] You can't just put all 'trust' ideas into one number." | p.4 | PRD §14 |
| 6 | Mixed voice: "I treat…" (§II, p.2), "I picked… In Table 1, I list…" (§IV, p.4), "The eight papers I picked" (§VII, p.9), and second-person "you/your" (pp. 2–4, 8–9). The rest uses "we". | as listed | Professor item 8 |
| 7 | The text says "Table 1 / Table 2" (Arabic) while the captions read TABLE I / II and other text says "Tables I and II" | p.4 | — |
| 8 | Missing space after a citation or full stop: "[5].A rule verifier", "[7].LIVA", "[3].It", "2026.For", "enough.So", "done.For" | pp. 2–4 (visible in the render of p.3) | — |
| 9 | Duplicated content in §I ¶1: the network-scheduler example is stated twice | p.1 | Professor item 8 |
| 10 | Grammar: "This Phase I review eight papers…" | p.1 | Professor item 8 |
| 11 | Abstract about 270 words, over the 150–250 guideline; 7 keywords against 4–6 | p.1 | Course guideline |
| 12 | Hyperlinks show coloured boxes around citation numbers (hyperref defaults) | p.1, p.3 render | — |
| 13 | PDF metadata Title and Author are empty | pypdf metadata | — |
| 14 | No page number on p.1. The footer starts on p.2 (pypdf: p.1 text ends at y = 75.6 pt; pp. 2–10 have the footer at y = 35.1 pt). | p.1 | Course: page numbers bottom centre |
| 15 | Full-width tables use justified `X` columns, which leaves large inter-word gaps ("System objective and mechanism" header, "UAV data-collection scheduling" cells) | pp. 6–7 | — |
| 16 | The two tables fill pp. 6–7 and are cited on p.4, so they float two pages away | pp. 4–7 | — |
| 17 | "Eqs. (15) - (16)" uses a spaced hyphen; it should be an en dash | p.3 | — |
| 18 | No figures or diagrams. Instruction 1.pdf Phase 1 item 6 asks for diagrams; Phase 2 item 5 asks for sequence diagrams. | whole PDF | Course |
| 19 | Survey scope: only [1] is directly relevant; [6], [7] and [8] are off-topic | §III | Professor item 3 |
| 20 | Margins measured at about 0.68 in left (text starts at x = 49 pt) and about 0.82 in top (body top at y ≈ 733 pt). The course asks for 1 in on all sides. | pypdf positions, pp. 2–8 | Course guideline |

## 8. Tables, figures, citations and bibliography (Phase I)

- **Tables:**
  - two `table*` floats, `[!t]`, caption above (IEEEtran puts "TABLE I" plus a small-caps caption above the table);
  - `booktabs` rules;
  - `tabularx{\textwidth}` with columns `p{0.42in} p{2.00in} X X X` / `X X`;
  - `\small`, `\tabcolsep` 3–4 pt, `\arraystretch` 1.12 (`.tex:169–199`).
- **Figures:** none.
- **Citations:** `\cite{r1}` … `\cite{r8}` with the `cite` package, which produces compressed ranges ("[1]–[8]").
- **Bibliography:** a hand-written `thebibliography{8}` (`.tex:309–327`) in IEEE reference style:
  - initials and surname;
  - "Title" in quotes;
  - journal in italics in the PDF;
  - vol., no., pp. or Art. no., year, doi.
  - There is no `.bib` file.

## 9. IEEEtran setup recommendations for Phase II (untested: no local TeX; try on Overleaf)

Preamble checklist:

- [ ] Keep the Phase I class line `\documentclass[10pt,conference]{IEEEtran}` and `\IEEEoverridecommandlockouts`. PRD §14 says "Keep the Phase I format… unless told otherwise".
  - Paper size: the Phase I PDF was Letter, while the course PDFs are A4. **Team decision:** add `a4paper` or not.
- [ ] Keep the Phase I font block (`.tex:4–13`), so Phase II matches the Phase I PDF.
- [ ] Margins. **Team decision:**
  - keep the IEEEtran defaults (about 0.68 in, as in Phase I, consistent with PRD "keep Phase I format");
  - or meet the course's 1 in with `\usepackage[margin=1in]{geometry}`. That shrinks the text area and affects the 20-page budget, and the IEEEtran documentation discourages changing its geometry (**UNVERIFIED** quote; not re-read).
- [ ] `\usepackage[hidelinks]{hyperref}` plus `\hypersetup{pdftitle={…}, pdfauthor={…}}` to fix defects 12 and 13.
- [ ] A page number on every page including p.1, bottom centre (defect 14). Phase I used a custom footer whose source is missing. Re-create it (for example `fancyhdr` with a matching `plain` style) and check p.1 on Overleaf (**UNVERIFIED** mechanism).
- [ ] Bibliography: switch from `thebibliography` to `refs.bib` with `\bibliographystyle{IEEEtran}` and `\bibliography{refs}`.
  - IEEEtran.bst numbers references in citation order, so Díaz-Sánchez et al. stays [1] only if it is cited first. PRD and SPEC say "[1]" throughout.
  - arXiv preprints and IETF drafts: `@misc` with `howpublished` and `url`. RFCs: `@misc` or `@techreport` with the RFC number. Whether IEEEtran.bst prints `eprint` is **UNVERIFIED**; prefer `note`/`howpublished`.
- [ ] Tables: make every text column ragged-right, for example `\newcolumntype{Y}{>{\raggedright\arraybackslash}X}` (defect 15). Place each table near its first reference, prefer `[!t]`, and split large tables (defect 16). Keep `booktabs`.
- [ ] Figures: use the CapAuth PDFs (vector, `pdf.fonttype 42`; `capauth/eval/figures.py:12`):
  - `figure*` with `width=\textwidth` for WIDE figures (7.16 in);
  - `figure` with `width=\columnwidth` for NARROW figures (3.5 in);
  - sizes from `figures.py:16`, chosen there to match IEEE columns. Check `\the\textwidth` on Overleaf.
  - Never rename the `_vNN` files (CLAUDE.md "Figures"). Copy them into `09_paper/figures/` with sha256 in provenance.
- [ ] Cross-references: `Fig.~\ref{}` and `Table~\ref{}`, which give Roman table numbers automatically (defect 7). Use `\eqref{}` for equations. Use `--` for ranges (defect 17).
- [ ] Remove every drafting note or AI note. Add a check that fails the build if "Draft status" appears (README § 7 of 08).
- [ ] Equations: no literal tabs. In `.tex:281–282` the `\t` of `\text{-}` became a TAB character, so restore the `\text` command there (defect 2). The build check should flag any TAB inside math.
- [ ] Front matter, following the course template order (Mid-sem Report Instructions.pdf p.1): title, names, IDs, contribution statement, abstract (150–250 words), 4–6 keywords. In IEEEtran, the contribution statement can be an unnumbered section after the keywords or a table after `\maketitle` as in the old `.tex`. **Team decision.**
- [ ] One voice throughout ("we"), with no second person (defect 6). This is for the team's own text; no AI rewriting.
- [ ] Similarity at most 10% and keep the Turnitin reports (PRD §14). Do not reuse Phase I sentences verbatim where they will be rewritten anyway.

Untested starting preamble (for the team to adapt; it carries forward Phase I lines and adds only the fixes above):

```latex
\documentclass[10pt,conference]{IEEEtran}   % add a4paper only if the team decides
\IEEEoverridecommandlockouts
\usepackage{iftex}
\ifPDFTeX
  \usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{newtxtext,newtxmath}
\else
  \usepackage[T1]{fontenc}\usepackage{tgtermes}\usepackage{newtxmath}
\fi
\usepackage{cite,amsmath,array,tabularx,booktabs,graphicx}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\usepackage[hidelinks]{hyperref}
\hypersetup{pdftitle={<title>}, pdfauthor={<authors>}}
% footer with centred page number on every page: re-create Phase I footer here (source not on this machine)
% \usepackage[margin=1in]{geometry}   % only if the team chooses the course 1-inch rule over the Phase I layout
...
\bibliographystyle{IEEEtran}
\bibliography{refs}
```

## 10. Candidate section skeleton for the team to choose (headings only; mapped to sources)

| Candidate heading | Feeds rubric row (PRD §14) | Course requirement | Professor item | Evidence source (pointer only) |
|---|---|---|---|---|
| Abstract and Index Terms | Updated abstract (1) | Abstract 150–250 words; 4–6 keywords | 1 | PRD §2.1 |
| Contribution statement | — | Mid-sem template p.1 | — | `CONTRIBUTIONS.md` |
| I. Introduction | Updated introduction (1) | — | 2, 6 | PRD §1–2 |
| II. Related Work: capability tokens (Macaroons, Biscuit, UCAN); OAuth scoped tokens, RFC 8693, DPoP, SPIFFE; LLM-agent defences (CaMeL, Progent, IsolateGPT, AgentCap, DelegateGuard, CAPMAS); Phase I corpus [1]–[8] trimmed | Updated literature survey (1) | Literature review | 3, 4 | 01_literature (other agents); PRD §1.1 |
| III. Problem and Threat Model: who sets grant scope; trust boundaries | Problem with proposed solution (3) | Phase 2 item 3 (security mechanisms) | 5 | SPEC §2, §2.1, §4.1 ("Task policy (single source of truth)") |
| IV. System Design: architecture; grant format and encoding; key management; broker rule Eq. 3′; delegation (Ed25519 chain, chameleon-hash adaptation of [1], macaroon comparator) with Eq. 4′; protocol and sequence diagram | Problem with proposed solution (3) | Instruction 1 Phase 2 items 1–5 | 2, 6 | SPEC §3, §4.3, §5–§7 |
| V. What is new compared with OAuth / RFC 8693 (could be a subsection of II or IV) | — | — | 6 | PRD §2.1; SPEC §9 C3 |
| VI. Security analysis: attack classes, fail-closed behaviour | — | Phase 1 item 5, Phase 2 item 5, Phase 3 item 4 | — | SPEC §2.1, §7 D1–D11, E6 |
| VII. Implementation and testing: stage gates G1–G5, conformance | — | Instruction 1 Phase 3 items 1–3 | — | SPEC §12, §16; `gates/` |
| VIII. Evaluation: setup; E1 security; E2 utility; E3 delegation cost; E4 overhead; E5 revocation; E6 conformance; E7 residual risk; live runs | Simulation/implemented results (5) | Phase 3 item 3 and final report "experimental results" | 7 (standard benchmark) | PRD §7–8; `results/<run>/tables/e1…e7.csv`, `mcnemar.csv`; F1–F6 |
| IX. Limitations | — | Phase 3 item 4 | — | PRD §14 list |
| X. Conclusion | Conclusion (2) | "lessons learned" (Phase 3 item 6) | — | H1–H4 outcomes |
| References | References (2) | IEEE or APA | 3, 4 | `refs.bib` from the citation pool |

Professor item 7 (a standard benchmark) has no evidence on this machine yet: agentdojo is not installed (orchestrator state), and PRD §13 Q8 leaves it open. **Team decision:** add a subset, or state it as a limitation.

## 11. Open points and UNVERIFIED items

- Where the submitted Phase I LaTeX source is (probably Overleaf). It is needed to reuse the author block and footer exactly.
- **The page limit and deadline for Phase II.**
  - PRD says 20 pages and "before 10 Dec 2026".
  - The course handout `BITS F463-CRYPTOGRAPHY-Final.docx` (dated 02 Feb 2026) lists Phase 2 "On or before 18-05-2026" and Phase 3 "On or before 21-05-2026" (evaluation scheme).
  - These conflict with the current timeline, so the handout is probably from an earlier offering or out of date. The Mid-sem guideline's "6–10 pages" applies to Phase 1.
  - Confirm the Phase II limits with the instructor.
- The IEEEtran footer mechanism, the behaviour of `eprint` in IEEEtran.bst, `\textwidth` = 7.16 in, and the effect of `geometry` with IEEEtran. None of these can be compiled here (no TeX).
- Whether "Times New Roman" must be literal. That would need XeLaTeX with `fontspec`, which differs from Phase I.
