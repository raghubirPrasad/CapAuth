> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Course requirements for Phase II and Phase III (what the files on this machine actually say)

Agent: a01-context, 4 Dec 2026. Paths are relative to the repo root (`crypto_project/`); `../Cryptography/` is the course folder next to it. Hashes are in `source_inventory.csv`.

## 0. Read this first: how reliable the course sources are

- Every course document on this machine belongs to an **earlier offering** of BITS F463:
  - `../Cryptography/BITS F463-CRYPTOGRAPHY-Final.docx` is "Second Semester 2025-26", dated 02 Feb 2026 (handout header, l.1-5 of the pandoc output). Its project deadlines are April-May 2026 (§7).
  - The four files in `../Cryptography/Project Materials/` have mtimes of Mar-May 2026, and the example report and slides are by a different (2023-batch) team.
- Our project runs in the Oct-Dec 2026 offering. Phase I was due 4/5 Oct 2026 (`phase 1 data/oldchat.md` l.8; `phase 1 data/research/turnitin_submission_checklist.md` last bullet).
- **No Phase II or Phase III brief for the current offering is on this machine.** The claude.ai chat that wrote the PRD cites an "assignment brief" (`Claude-Phase 1 spec and PRD-20261125-1440.md` l.47, l.165, l.281, l.433-436), but that file is not here. Every PRD statement that relies on it is marked UNVERIFIED below.
- The professor's Phase I feedback reached a01 only as a summary in the orchestration task text. No feedback file exists on this machine (Spotlight search by name, 4 Dec).
- Source hierarchy used: course instructions > SPEC/PRD > historical docs > chats. A course document from an earlier offering ranks above the PRD on what the course asks for. It does **not** settle dates for the current offering.

## 1. Phase structure

| Item | What the source says | Pointer |
|---|---|---|
| Phase 1 | "Conceptual Security Problem & Cryptographic Feasibility Study". Items 1-6, incl. item 6: "a report including diagrams, references, and conceptual workflow" | `Instruction 1.pdf` p.1 |
| Phase 2 | "Cryptographic System Design & Architecture Development". It must cover: select primitives; architecture incl. key generation and key management, encryption/decryption workflow, authentication mechanisms, secure communication protocols; data flow and security mechanisms (confidentiality, integrity, authentication, non-repudiation); protocol interactions between entities; "technical documentation, sequence diagrams, and security analysis"; alignment with Phase 1 | `Instruction 1.pdf` p.1-2 |
| Phase 3 | "Prototype Development & Security Defense". It must cover: a functional prototype (examples include "Cryptographic protocol simulation" and "Digital signature verification tool"); core crypto operations; testing that shows correctness of the crypto operations and security properties; attacks and limitations; "Prepare a presentation and defend the design choices"; "Submit a final report including implementation details, experimental results, and lessons learned" | `Instruction 1.pdf` p.2 |
| Weights (previous offering) | Phase 1 20%, Phase 2 10%, Phase 3 10%; open book, team based, "3 per team" | `BITS F463-CRYPTOGRAPHY-Final.docx` §7 |
| Weights (variant file) | Phase 1 15%, Phase 2 10%, Phase 3 15% | `BITS F463-CRYPTOGRAPHY-Final(1).docx` §7 (pandoc diff) |
| Footnotes to the weights | ** Phase 2: "detailed technical design ... key management strategy, protocol design, and system architecture". *** Phase 3: "Implement a working prototype ... present and defend their design, demonstrating the effectiveness" | handout §7 footnotes |
| Project's own reading | PRD header: "Phase II (implementation and evaluation) and III (seminar)" | `docs/PRD.md` l.6 |

- The course documents put implementation in Phase 3 and design in Phase 2. The PRD puts implementation and evaluation in Phase II and makes Phase III a seminar. See contradictions.md C01.
- A combined report would map onto both: the senior example report covers "Phase 1 & Phase 2" in one document (`Cryptography Report Phase 1 and 2.pdf` p.1).

## 2. Deliverables

| Deliverable | Status | Pointer |
|---|---|---|
| Phase 2 design documentation with sequence diagrams and a security analysis | Course doc (earlier offering) | `Instruction 1.pdf` p.2 items 4-5 |
| Phase 3 prototype, presentation/defense, final report (implementation details, experimental results, lessons learned) | Course doc (earlier offering) | `Instruction 1.pdf` p.2 items 1-6 |
| "A 20-page report: the improved Phase 1 plus the Phase 2 design and results, with each member's contribution stated" | **UNVERIFIED**: AI chat summary of a brief not on this machine | Claude export l.433-435; `docs/PRD.md` l.200, l.277 |
| "A seminar presentation" | **UNVERIFIED** (same source) | Claude export l.436; `docs/PRD.md` l.9, l.273 |
| Turnitin similarity report and AI report kept with the report | Phase I only. Evidence: AI chat plus an AI-written checklist. For Phase II it rests on the PRD alone | `oldchat.md` l.2501; `turnitin_submission_checklist.md` bullet 6; `docs/PRD.md` l.279 |
| GitHub repository link in the report | **Not a rule.** The senior example shows one on p.1 | `Cryptography Report Phase 1 and 2.pdf` p.1 |
| Video of the presentation | **Not a rule.** The senior example slides end with a "Video Presentation Drive Link" | `Cryptography Presentation.pptx` slide 11 |
| "Lessons learned" section | Course doc (Phase 3 final report). The PRD does not mention it | `Instruction 1.pdf` p.2 item 6 |

## 3. Page count, format, template

| Item | Value | Pointer | Status |
|---|---|---|---|
| Phase 1 length | "Expected length: 6-10 pages (excluding references)" | `Mid-sem Report Instructions.pdf` p.5 | course doc (earlier offering) |
| Phase 1 length (the pasted brief as read in `oldchat.md`) | "total 10 pages including cover and references" | `oldchat.md` l.228 | chat; conflicts with the row above (contradictions.md C04) |
| Font and layout | Times New Roman 10 pt; line spacing 1; 1-inch margins; page numbers bottom centre; figures labelled and referenced in text | `Mid-sem Report Instructions.pdf` p.5 | course doc |
| Phase II length "20 pages" | **NOT FOUND in any course document on this machine.** Only in the PRD and the Claude chat | `docs/PRD.md` l.200, l.277; Claude export l.59, l.280, l.435 | UNVERIFIED |
| Phase II template | **NOT FOUND.** Phase I used IEEEtran `conference` (two columns), from a pasted LaTeX template | `oldchat.md` l.1235-1240; `phase 1 report.pdf` layout | Phase I precedent only |
| PRD instruction | "Keep the Phase I format (Times New Roman, 10 pt) unless told otherwise" | `docs/PRD.md` l.277 | internal |

- a01 did not measure whether IEEEtran conference margins meet the 1-inch rule. UNVERIFIED.

## 4. Required report structure (Phase 1 template; the starting point for the "improved Phase I" part)

`Mid-sem Report Instructions.pdf` pp.1-4:

- Title; student names; student IDs; **contribution statement** (p.1).
- Abstract of 150-250 words covering problem, approach, method, expected benefits (p.1). Keywords: 4-6 (p.1-2).
- 1 Introduction (p.2).
- 2 Literature Review: "Summary of existing research papers or standards"; limitations and gaps (p.2).
- 3 Problem Statement: stakeholders; requirements (confidentiality, integrity, authentication, non-repudiation) (p.2).
- 4 Proposed Cryptographic Solution: framework, techniques, "High-level system architecture diagram", workflow, justification (p.3).
- 5 Feasibility Study: technical, operational, economic, security ("brute force, replay, MITM") (p.3).
- 6 Challenges and Limitations (p.4).
- 7 Conclusion, with future scope for Phase 2 and Phase 3 (p.4).
- References in IEEE or APA style; "research papers, books, and technical documentation" (p.4).

Two more readings:

- The chat log's paraphrase of the Phase I rubric: abstract, introduction, literature survey (recent papers), problem formulation and possible solution, conclusion, references (`oldchat.md` l.229). This list has no feasibility section.
- PRD rubric for Phase II with marks: abstract 1, introduction 1, problem with proposed solution 3, simulation/implemented results 5, updated literature survey 1, conclusion 2, references 2, seminar 5. Total 20 (`docs/PRD.md` l.263-273). **The source is not on this machine. UNVERIFIED.** The total of 20 equals Phase 2 + Phase 3 = 10% + 10% in `BITS F463-CRYPTOGRAPHY-Final.docx`. That may be a coincidence; not evidence.
- "prove the superiority of the proposed method with simulation/experimental results" is quoted as "the brief" in `docs/PRD.md` l.30. The brief is not on this machine. UNVERIFIED.

## 5. Deadlines

| Event | Date | Pointer | Status |
|---|---|---|---|
| Phase I submission | "deadline extended to 05-10-2026"; LMS showed 5 Oct 2026 00:00 | `oldchat.md` l.8; `turnitin_submission_checklist.md` | chat/AI checklist only |
| Phase II report and Phase III presentation | "before 10 Dec 2026" | `docs/PRD.md` l.9; Claude export l.54, l.433 | **NOT FOUND in any course document. UNVERIFIED** |
| Seminar date | unknown | `docs/PRD.md` §13 Q1 (still open) | open |
| Code freeze 5 Dec 2026 | internal plan, not a course rule | `docs/PRD.md` l.189, l.199; `CLAUDE.md` | internal |
| Handout dates 13-04 / 18-05 / 21-05-2026 | previous offering; not applicable | handout §7 | n/a |

## 6. Presentation and demo rules

- The course asks for a presentation that defends the design choices and explains the cryptographic techniques (`Instruction 1.pdf` p.2 item 5). The Phase 3 footnote adds "demonstrating the effectiveness of their cryptographic solution" (handout §7 ***).
- **Not found:** duration, slide limit, a required live demo, a video, Q&A format, or a date.
- Internal plan: a short demo with one injected document, traced under C0 and C4 in both modes (`docs/PRD.md` l.273). It is built in `demo/` (commit b2ddac6).

## 7. Rules on AI use

| Scope | Rule found | Pointer | Status |
|---|---|---|---|
| Report text | "No AI Generated content" (red header) | `Mid-sem Report Instructions.pdf` p.1 | course doc (earlier offering) |
| Report text (Phase I brief as read in the chat log) | "AI-generated content will not be evaluated" | `oldchat.md` l.80, l.231, l.838 | chat paraphrase |
| Enforcement evidence | The professor's Phase I feedback flagged the AI drafting note under the abstract | orchestration task summary; the note is in `phase 1 report.pdf` p.1 | feedback summary |
| Turnitin AI report | Phase I asked for one | `oldchat.md` l.2501 | chat |
| Similarity at most 10% | in the PRD only | `docs/PRD.md` l.200, l.279 | **NOT FOUND. UNVERIFIED** |
| AI use for **code or experiments** | **No rule found on this machine** | none | gap: human decision (see §11) |

- The code was written with AI help: 18 of the 19 commits carry a `Co-Authored-By: Claude` trailer (`git log --format=%B`).
- Phase I provenance: professor feedback item 1; details kept privately (see `phase1_reconstruction.md` §1).

## 8. References, approved venues, date windows

- Template: IEEE or APA style; "research papers, books, and technical documentation" (`Mid-sem Report Instructions.pdf` p.4). The literature review should cover "existing research papers or standards" (p.2). This plausibly admits RFCs and specifications. Not confirmed for the current offering.
- Phase I applied:
  - a journal filter, using the "instructor's list" (`oldchat.md` l.48; `phase 1 report.pdf` §II p.2);
  - a date window of 4 Oct 2024 to 4 Oct 2026, described in the chat as "our agreed window" (`oldchat.md` l.48).
  - **The instructor's journal list is not on this machine.** Whether the window was set by the instructor or chosen by the team: UNVERIFIED.
- The professor's Phase I feedback (summary) asks the team to add:
  - Macaroons, Biscuit, UCAN, OAuth Token Exchange (RFC 8693), DPoP, SPIFFE;
  - CaMeL, Progent, IsolateGPT.

  Most of these are not journal papers (RFCs, specifications, arXiv/conference papers). That suggests such sources are acceptable at least for these items. Confirm (`docs/PRD.md` §13 Q7).
- The professor also asks for a standard benchmark (AgentDojo or InjecAgent). The PRD treats an AgentDojo subset as an optional P2 extra (`docs/PRD.md` l.261). See contradictions.md C09.

## 9. Individual contribution statements

- Template: "Contribution Statement: Briefly describe the contribution of each team member (research, analysis, diagrams, writing, etc.)" (`Mid-sem Report Instructions.pdf` p.1).
- The chat log reads the Phase I brief as: "Cover must show every team member's name/ID and their contribution" (`oldchat.md` l.230).
- The senior example uses one line per member: name, then roles (`Cryptography Report Phase 1 and 2.pdf` p.1).
- Phase I PDF: names and emails only; no student IDs and no contribution statement (`phase 1 report.pdf` p.1).
- Repo: `CONTRIBUTIONS.md` l.3 says "Owners are not assigned yet", and every row is "asked for by Raghubir". `docs/PRD.md` §9 criterion 8 and `CLAUDE.md` ("Team and contributions") require a per-member statement.
- Team size is 3 (handout §7).

## 10. Professor's Phase I feedback mapped to requirements (summary source only)

| # | Feedback item (as summarised in the task) | Where the repo or PRD stands now |
|---|---|---|
| 1 | AI drafting note under the abstract; AI content not allowed | Note present in `phase 1 report.pdf` p.1 and tex l.75. `docs/PRD.md` l.285 lists it for removal |
| 2 | Threat model, Eq. 3 and Eq. 4, hypotheses clear | Built on in SPEC §2, §7 |
| 3 | Survey weak; V2X, LIVA, FLUTE, vehicular migration off topic | PRD §14 still plans to keep "the eight Phase I papers". See C08 |
| 4 | Add capability tokens, Macaroons, Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT | PRD §1.1 covers CaMeL and Progent only; macaroons appear as a comparator (SPEC §6.5). Biscuit, UCAN, RFC 8693, DPoP, SPIFFE and IsolateGPT do not appear in the PRD or SPEC (grep, 4 Dec) |
| 5 | Who sets grant scope: the user or a fixed trusted policy, never the LLM | Root scope comes from team-written YAML task policies (`docs/SPEC.md` §4.1; `capauth/policy.py`). The model only proposes a narrower child scope for delegation, checked by Eq. 4′ (`capauth/delegate.py:13` `attenuates`; `docs/DECISIONS.md` item 23). See `phase1_reconstruction.md` §6 |
| 6 | Explain what is new compared with OAuth and RFC 8693 | C3 is an "OAuth-like" scoped bearer token (`docs/SPEC.md` §9). No RFC 8693 analysis exists in the repo |
| 7 | Use AgentDojo or InjecAgent | Not done. agentdojo is not installed (task context). The PRD calls it optional (§13 Q8) |
| 8 | Garbled sentences, mixed I/we voice, Table II row 1 vs §III-A | Explained in `phase1_reconstruction.md` §4 |

## 11. What a01 could NOT find (explicit)

- Any document stating a **20-page** Phase II limit.
- Any document stating a **10 Dec 2026** deadline, or the presentation or seminar date.
- The current-offering (Oct-Dec 2026) handout, Phase II brief or Phase III brief, and their marks rubric.
- Any rule on **AI use for code or experiments**.
- Any similarity threshold (the 10% figure).
- The instructor's approved journal list.
- Presentation length or format rules; whether a video is required.
- The professor's written feedback (only a summary was available).
- The ChatGPT share link (HTTP 503, inaccessible) and the handover files named in the task (`13_MASTER_HANDOVER.md`, `CapAuth_Complete_Technical_Handover.zip`, `Cryptographic Authorization Project (1) (1).pdf`).

## 12. Questions only the team or instructor can answer

1. Do the Phase 2/3 definitions in `Instruction 1.pdf` (design, then prototype and defense) apply this semester? Or is it "Phase II = implementation and results; Phase III = seminar" as the PRD assumes?
2. Page limit, template and due date for the Phase II report. Date and format of the Phase III presentation.
3. Are arXiv preprints, RFCs and IETF drafts acceptable references? Is the journal list or date window still enforced?
4. Must AI assistance in code or experiments be disclosed, and how?
5. Is a full AgentDojo or InjecAgent run expected, or is a subset or a mapping acceptable given the 5 Dec code freeze?
