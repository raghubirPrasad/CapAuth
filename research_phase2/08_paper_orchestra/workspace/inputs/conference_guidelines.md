> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Conference guidelines (input G): course constraints for the Phase II report

Producer: p06-paper-workspace, 4 Dec 2026. Every row comes from `research_phase2/00_context/course_requirements.md` (a01), which cites the course files in `../Cryptography/`.

Status labels:

- **VERIFIED**: a course document on this machine states it. p06 re-checked the wording in a01's text extractions of those documents (scratch `phase2/txt/Mid-sem_Report_Instructions.txt`, `Instruction_1.txt`, `handout.txt`). All these documents belong to an **earlier offering** of BITS F463 (course_requirements.md §0), so VERIFIED means "stated for that offering", not "confirmed for Oct-Dec 2026".
- **UNVERIFIED**: found only in the PRD or an AI chat, or not found at all.

profile: audit-report (limitations and negative results are reported; a12 `schemas.md` §1.2, §1.4)

| ID | Constraint | Value | Status | Source |
|---|---|---|---|---|
| G01 | Page limit, Phase II report | 20 pages: improved Phase I plus Phase II | UNVERIFIED | `docs/PRD.md` l.200, l.277; course_requirements.md §3 ("NOT FOUND in any course document") |
| G02 | Page length, Phase 1 report (earlier offering) | 6-10 pages excluding references | VERIFIED (Phase 1 only) | Mid-sem Report Instructions.pdf p.5; course_requirements.md §3 |
| G03 | Submission deadline, Phase II report | before 10 Dec 2026 | UNVERIFIED | `docs/PRD.md` l.9; course_requirements.md §5 |
| G04 | Deadlines in the handout | Phase 2 on or before 18-05-2026, Phase 3 on or before 21-05-2026 (earlier offering; not applicable) | VERIFIED (earlier offering) | BITS F463-CRYPTOGRAPHY-Final.docx §7; course_requirements.md §5 |
| G05 | Presentation (Phase III) date, length, format | not found | UNVERIFIED | course_requirements.md §6, §11 |
| G06 | Font | Times New Roman, 10 pt | VERIFIED | Mid-sem Report Instructions.pdf p.5 |
| G07 | Line spacing | 1 | VERIFIED | Mid-sem Report Instructions.pdf p.5 |
| G08 | Margins | 1 inch on all sides (IEEEtran conference default is narrower; style_reference.md §7 defect 20, §9) | VERIFIED | Mid-sem Report Instructions.pdf p.5 |
| G09 | Page numbers | bottom centre | VERIFIED | Mid-sem Report Instructions.pdf p.5 |
| G10 | Figures and diagrams | labelled and referenced in the text | VERIFIED | Mid-sem Report Instructions.pdf p.5 |
| G11 | Front-matter order | title; student names; student IDs; contribution statement; abstract; keywords | VERIFIED | Mid-sem Report Instructions.pdf p.1 |
| G12 | Abstract length | 150-250 words | VERIFIED | Mid-sem Report Instructions.pdf p.1 |
| G13 | Keywords | 4-6 | VERIFIED | Mid-sem Report Instructions.pdf p.1-2 |
| G14 | Contribution statement | contribution of each team member | VERIFIED | Mid-sem Report Instructions.pdf p.1; `CONTRIBUTIONS.md` l.3 (owners not assigned) |
| G15 | Reference style | IEEE or APA; research papers, books, technical documentation | VERIFIED | Mid-sem Report Instructions.pdf p.4 |
| G16 | AI-generated content | "No AI Generated content" (header) | VERIFIED | Mid-sem Report Instructions.pdf p.1 |
| G17 | Phase 2 content | key generation and key management; data flow and security mechanisms; protocol interactions; technical documentation, sequence diagrams, security analysis | VERIFIED (earlier offering) | Instruction 1.pdf p.1-2 |
| G18 | Phase 3 content | prototype; testing of correctness and security properties; attacks and limitations; presentation defending design choices; final report with implementation details, experimental results, lessons learned | VERIFIED (earlier offering) | Instruction 1.pdf p.2 |
| G19 | Team size | 3 per team | VERIFIED (earlier offering) | BITS F463-CRYPTOGRAPHY-Final.docx §7 |
| G20 | Rubric marks (abstract 1, introduction 1, problem with solution 3, results 5, survey 1, conclusion 2, references 2, seminar 5) | as listed in PRD §14 | UNVERIFIED | `docs/PRD.md` §14; course_requirements.md §4 |
| G21 | Similarity limit and Turnitin reports | similarity at most 10 %; keep similarity and AI reports | UNVERIFIED | `docs/PRD.md` §14; course_requirements.md §7 |
| G22 | LaTeX template | IEEEtran conference was the Phase I choice; no Phase II template found | UNVERIFIED (Phase I precedent only) | course_requirements.md §3; style_reference.md §1 |
| G23 | Paper size | Phase I PDF was US Letter; course PDFs are A4; no rule found | UNVERIFIED | style_reference.md §1, §9 |
| G24 | Acceptable reference types (arXiv preprints, IETF drafts, GitHub-hosted specifications) | not stated | UNVERIFIED | `docs/PRD.md` §13 Q7; course_requirements.md §8 |
| G25 | Rule on AI assistance for code or experiments | none found | UNVERIFIED | course_requirements.md §7, §11 |

Submission items without a rule on this machine: GitHub link, presentation video (course_requirements.md §2: "Not a rule").

Open: confirm G01, G03, G05, G20-G25 with the instructor or the LMS (DECISIONS D01; PROJECT_STATUS blocker B1).
