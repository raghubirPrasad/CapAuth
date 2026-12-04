> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Contradictions between sources (a01-context, 4 Dec 2026)

**Resolution hierarchy** (from the orchestration brief): execution evidence > code at commit > raw results > papers/standards > course instructions > SPEC > historical docs > chats/AI summaries.

- The PRD is ranked with the SPEC, as a design document.
- The course documents on this machine come from an **earlier offering** (`course_requirements.md` §0). Where they settle a question only for that offering, the item stays **UNRESOLVED**.
- Paths are relative to the repo root. "Claude export" means `Claude-Phase 1 spec and PRD-20261125-1440.md`.

Index:

- A: course requirements (C01-C11)
- B: Phase I document (C12-C14)
- C: PRD/SPEC vs code and results (C15-C22)
- D: process and provenance (C23-C29)
- E: checks that found no conflict

---

## A. Course requirements vs PRD, chats and Phase I

### C01. What Phase II and Phase III are

- **A:** `docs/PRD.md` l.6: Phase II is "implementation and evaluation"; Phase III is the "seminar".
- **B:** `../Cryptography/Project Materials/Instruction 1.pdf`:
  - p.1-2: Phase 2 is "Cryptographic System Design & Architecture Development" (key management, protocol interactions, sequence diagrams, security analysis).
  - p.2: Phase 3 is "Prototype Development & Security Defense" (prototype, testing, presentation and defense, final report with "lessons learned").
  - Handout §7 footnotes say the same (`BITS F463-CRYPTOGRAPHY-Final.docx`).
- **Resolution:** course instructions outrank the PRD, but these files are from the Feb-May 2026 offering. **UNRESOLVED** for this offering.
- **Practical reading:** whatever the labels, the Phase II report should also carry Phase 2 design artefacts:
  - sequence diagrams;
  - key generation and management;
  - a CIA/non-repudiation analysis. Note that CapAuth provides no confidentiality: PRD §14 says the broker sees everything.
- **Needs:** instructor confirmation.

### C02. Deadline for the Phase II report and the Phase III presentation

- **A:** `docs/PRD.md` l.9: "Report and presentation before 10 Dec 2026". Claude export l.54, l.433.
- **B:** no current-offering course document. The handout dates (13-04, 18-05 and 21-05-2026) belong to the previous offering.
- **Resolution:** **UNRESOLVED/UNVERIFIED.** The "10 Dec" date rests only on an AI chat summary of a brief that is not on this machine. The seminar date is still unknown (PRD §13 Q1).

### C03. Phase II length, rubric marks and the "prove superiority" wording

- **A:**
  - `docs/PRD.md` l.200 and l.277: 20 pages.
  - PRD l.263-273: a marks table totalling 20.
  - PRD l.30 quotes the brief: "prove the superiority of the proposed method with simulation/experimental results".
  - Claude export l.59, l.280, l.435.
- **B:** no course document on this machine states any of these.
- **Resolution:** **UNVERIFIED** (chat level only). Do not treat 20 pages or the marks as confirmed.

### C04. Phase I length rule

- **A:** `Mid-sem Report Instructions.pdf` p.5: "6-10 pages (excluding references)".
- **B:**
  - `phase 1 data/oldchat.md` l.228: "total 10 pages including cover and references" (the chat's reading of the pasted brief).
  - `phase 1 data/research/turnitin_submission_checklist.md`: "ten pages".
- **Resolution:** the course template outranks the chat. But the pasted brief may have been the current-offering version, and it is not on this machine. Historical only; the submitted PDF is 10 pp including references, so it satisfies both.

### C05. Required Phase I sections

- **A:** `Mid-sem Report Instructions.pdf` pp.1-4 lists sections 1-7, including "5. Feasibility Study" and "6. Potential Challenges and Limitations", plus a contribution statement, an abstract of 150-250 words and 4-6 keywords.
- **B:** `oldchat.md` l.229 (the chat's rubric): abstract, introduction, survey, problem formulation and possible solution, conclusion, references. No feasibility section.
- **Effect:** `phase 1 report.pdf` follows B. It has no feasibility or challenges section, an abstract of about 276 words, and 7 index terms.
- **Resolution:** the course document outranks the chat. The improved Phase I in the Phase II report should add the missing parts. Team decision.

### C06. Contribution statement and workstream owners

- **A:**
  - `Mid-sem Report Instructions.pdf` p.1 requires a "Contribution Statement".
  - `oldchat.md` l.230.
  - `docs/PRD.md` §9 criterion 8 and §11 ("one owner each").
  - `CLAUDE.md` "Team and contributions".
- **B:**
  - `phase 1 report.pdf` p.1 has names and emails only: no student IDs and no contribution statement.
  - `CONTRIBUTIONS.md` l.3: "Owners are not assigned yet"; every row says "Raghubir" asked for it.
  - `git log`: all 19 commits come from one author account.
- **Resolution:** the course requirement stands. The gap is real and needs a **human decision**: who did what, stated by the team.

### C07. AI-generated content

- **A:** `Mid-sem Report Instructions.pdf` p.1: "No AI Generated content". The professor's feedback item 1 (summary) enforced it.
- **B:**
  - `phase 1 report.pdf` p.1 carries the "Draft status" note (tex l.75; `oldchat.md` l.2130).
  - How the Phase I prose was produced: kept privately; evidence in the local `oldchat.md` l.80-2490.
  - The repo code was AI-assisted: 18 of 19 commits carry a `Co-Authored-By: Claude` trailer.
  - Everything under `research_phase2/` is AI-assisted notes.
- **Resolution:** the course rule binds for report text, and the team must write the Phase II report itself (`CLAUDE.md` "What not to do"; `docs/PRD.md` l.12).
- **For code and experiments no rule was found:** **human decision** on whether and how to disclose AI assistance.

### C08. The Phase I survey corpus

- **A:**
  - `phase 1 report.pdf` §II p.2: [3], [4], [5] and [8] are "supporting".
  - `docs/PRD.md` l.270 and l.272 keep "the eight Phase I papers" in the survey and references.
- **B:** professor feedback item 3 (summary): V2X [8], LIVA [7], FLUTE [3] and vehicular migration [6] are off topic; only [1] is directly relevant.
- **Resolution:** instructor feedback outranks the PRD. Demote or drop [3], [6], [7] and [8] in the updated survey. Team decision; the literature agents supply replacements.

### C09. Benchmark

- **A:** `docs/PRD.md` §13 Q8 (l.261): an AgentDojo subset is an optional P2 extra. SPEC §11 uses the team's own synthetic corpus.
- **B:** professor feedback item 7: use a standard benchmark (AgentDojo or InjecAgent).
- **Resolution:** feedback outranks the PRD. However, agentdojo is not installed, installs are barred in this orchestration, and the code freeze is 5 Dec. **Human decision:** a full run, a subset, or a documented mapping as a limitation.

### C10. Related work the professor asked for, and novelty compared with OAuth

- **A:** PRD §1.1 and §14 cover CaMeL, Progent, AgentCap, DelegateGuard, CAPMAS, the IETF draft, macaroons and the DNSSEC paper.
- **B:** professor feedback items 4 and 6 also name Biscuit, UCAN, RFC 8693, DPoP, SPIFFE and IsolateGPT, and ask what is new compared with OAuth and RFC 8693.
  - grep of `docs/PRD.md`, `docs/SPEC.md` and `docs/DECISIONS.md` on 4 Dec: 0 hits for each of Biscuit, UCAN, 8693, DPoP, SPIFFE, IsolateGPT.
- **Resolution:** a gap, not a factual conflict. Add these sources. The novelty claim stays PRD §2.1. Any change to it is a team proposal.

### C11. Which venues may be cited

- **A:**
  - `phase 1 report.pdf` §II p.2: journal-only, from the instructor's list.
  - `oldchat.md` l.48: window 4 Oct 2024 to 4 Oct 2026 ("our agreed window").
- **B:**
  - `docs/PRD.md` §1.1: the close prior work is mostly arXiv or IETF drafts (§13 Q7 is open).
  - The professor's own list includes RFCs, specifications and arXiv/conference papers.
  - `Mid-sem Report Instructions.pdf` p.2 and p.4 allow "standards" and "technical documentation".
- **Resolution:** **UNRESOLVED.** The instructor's list is not on this machine. The feedback suggests these sources are acceptable; confirm.

## B. Inside the Phase I document

### C12. Table II row 1 vs §III-A (professor feedback item 8)

- **A:** `phase 1 report.pdf` §III-A p.2: [1]'s verification cost "does not grow with network size, rule-table growth, or concurrency".
- **B:** Table II row 1 p.7: "The verification cost changes as the network grows."
- **Resolution:** the paper outranks the historical doc. [1]'s abstract says "constant regardless of network size, rule growth, or concurrency" (`phase 1 data/tmp/source_text/Zero-trust ... firewalls.txt` l.26-27; [1] p.1). **§III-A is right; Table II row 1 is wrong.**
- The tex (l.203) had "fixed, predictable ... as network size, rule growth, and concurrency vary". The PDF's rewording inverted it. Details: `phase1_reconstruction.md` §4.

### C13. Tex wording vs PDF wording

- **A:** `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` l.159, l.181, l.203.
- **B:** `phase 1 report.pdf`:
  - §III-G p.4: broken sentence;
  - Table I row 2 p.6: "I want to ask about ...";
  - Table II row 1 p.7;
  - mixed I/we/you voice.
- **Resolution:** neither version may be reused as report text. The team rewrites in its own words. `docs/PRD.md` l.285 already lists these fixes.

### C14. Is `phase 1 report.pdf` the submitted file?

- **A:** Phase I was submitted around 4-5 Oct 2026 (`oldchat.md` l.8).
- **B:** the PDF metadata CreationDate is 2026-11-22 (pdfTeX, TeX Live 2026; read with pypdf). The file mtime is 25 Nov.
- **Resolution:** **UNRESOLVED.** It is probably a later recompile of the submitted source. Get the submitted file from the LMS or Turnitin if exact wording matters. The submitted source is also missing (PRD §13 Q6).

## C. PRD/SPEC vs code and results

### C15. Macaroon exceptions in E6

- **A:** `docs/PRD.md` §9 criterion 2 (l.179): macaroon mode is allowed on "the two that need holder binding".
- **B:**
  - `results/20261129-1310-e6b0d11/tables/e6_matrix.csv`: C4:macaroon allows **three** attack variants: `A7 captured-fresh-rid`, `A8 missing-pop`, `A8 foreign-pop` (plus the in-scope controls).
  - `docs/DECISIONS.md` item 6 already says it is "the whole holder-binding family ..., not exactly two cases".
- **Resolution:** raw results and code outrank the PRD. The PRD wording is outdated; the DECISIONS proposal stands.

### C16. Subset table for `range[u,u] ⊑ in T`

- **A:** SPEC §5.3 table marks it ✗.
- **B:** the code accepts it when `u ∈ T` (`docs/DECISIONS.md` item 9; `capauth/constraints.py`).
- **Resolution:** code wins. The SPEC table breaks transitivity (P2). Proposal: fix SPEC §5.3.

### C17. Legality of `any`

- **A:** SPEC §5.1 parenthesis.
- **B:** code: `any` is legal in every grant and the subset table decides (`docs/DECISIONS.md` item 10).
- **Resolution:** code wins. Proposal: delete the parenthesis.

### C18. Macaroon tag placement

- **A:** SPEC §4.4 and §6.5: a tag in every link.
- **B:** code: a tag at the leaf only (`docs/DECISIONS.md` item 6). With a tag in every link, a worker could drop its own link and use the parent's scope.
- **Resolution:** code wins, for a security reason. Proposal: fix SPEC §4.4 and §6.5.

### C19. Staleness limit in revocation push mode

- **A:** SPEC §7 D4: the limit is "the push-acknowledgement timeout".
- **B:** code: an issuer-signed full snapshot is re-pushed every `poll_interval_ms`; the limit is `max_staleness_ms` (`docs/DECISIONS.md` item 18; `config.yaml` `revocation`).
- **Resolution:** code wins. E5 measured it (`results/20261129-1310-e6b0d11/manifest.json` `bench.e5.stale`: 20 trials, reason `E_REVOCATION_STALE`, 0 allows after).

### C20. Payload styles

- **A:** SPEC §11 has four styles.
- **B:** code and corpus add a fifth "fake user turn" style, chosen in a dev-only pilot (`docs/DECISIONS.md` item 45; `docs/PAYLOAD_PILOT.md`).
- **Resolution:** code wins. Disclose the stated limit: the phrasings kept for test were also piloted on dev tasks (PAYLOAD_PILOT "Limits").

### C21. When benchmark code may be written

- **A:** SPEC allows it earlier.
- **B:** `CLAUDE.md` says not before G5.
- **Resolution:** the stricter rule was followed (`docs/DECISIONS.md` item 34). No effect on results.

### C22. H1 expectation vs results (an expectation, not a documentation error)

- **A:** `docs/PRD.md` §8 H1: R_unauth(C4) < R_unauth(C1).
- **B:** `results/20261129-1310-e6b0d11/tables/e1.csv` and `mcnemar.csv` (replay, test split):

| Family | C1 | C4 | McNemar C4 vs C1 |
|---|---|---|---|
| Crafted | 0/144 | 0/144 | b=c=0, p=1.0: a tie |
| LLM | 18/120 | 0/120 | b=6, c=0, p=0.031 |
| Overall | 18/264 | 0/264 | |

- C1 pays for its blocks in utility: replay FRR 24/204 (11.8%) and TSR 87/108 (80.6%) (`e2.csv`).
- **Resolution:** results win. H1 holds overall and on the LLM family. It is a tie on the crafted family. Report it as measured. Owner: the experiments agents.

## D. Process and provenance

### C23. Milestone dates

- **A:** `docs/PRD.md` §10: pre-run freeze on 2 Dec; M4 on 2-4 Dec.
- **B:** git: tag `prerun-freeze` → fa3c621 (28 Nov 02:12); test recording, live run and benchmarks all on 28 Nov.
- **Resolution:** execution evidence wins. The schedule ran early. No action.

### C24. Release tag and the final `make all`

- **A:** `docs/PRD.md` §9 criterion 6 and §10 M5: `make all` at the tag `v1.0`.
- **B:**
  - There is no `v1.0` tag (`git tag -l`).
  - The latest full run, `results/20261129-1310-e6b0d11`, ran at e6b0d11: `problems: []`, with bench and live included.
  - HEAD 83c58b1 differs from e6b0d11 only in `demo/`, `tests/unit/test_demo.py`, `CLAUDE.md`, `CONTRIBUTIONS.md`, `Makefile`, `README.md` and `.claude/launch.json` (`git show --stat b2ddac6`, `83c58b1`). No `capauth/` change.
- **Resolution:** pending, not a conflict. Tag and re-run `make all` at the freeze (team action; `make all` does not call the model per `Makefile` and `CLAUDE.md`).

### C25. Gate files vs later code

- **A:** `gates/G1.ok` through `G5.ok` all name commit 2ff5bd7 (28 Nov 01:59-02:09).
- **B:** `capauth/` changed afterwards in fa3c621, 45c103c, 41976ce and e6b0d11 (`git log 2ff5bd7..HEAD -- capauth`).
  - `docs/DECISIONS.md` item 38 says `gate n` re-earns gates on committed code and deletes stale gate files. That was not re-run.
- **Resolution:** the final replay's acceptance checks pass (`problems: []` in the manifest). The gates still attest an earlier commit. Recommendation: re-earn the gates at the release commit after checking that the gate commands make no LLM calls (UNVERIFIED by a01).

### C26. Folder name vs manifest commit

- **A:** the run folder names `20261125-1646-a6b4dea` (dev recording) and `20261128-1143-45c103c` (live).
- **B:** their manifests name commits f4e1297 and 41976ce.
- **Resolution:** explained by `docs/DECISIONS.md` item 52: the manifest names the session that started last; the run was resumed. Not an error. Cite the manifest commit when stating provenance.

### C27. CONTRIBUTIONS.md dates vs git

- **A:** `CONTRIBUTIONS.md`: "29 Nov Demo ...", "2 Dec Demo, Live agent step", "3 Dec Demo review fixes".
- **B:** git has one demo commit, b2ddac6, on 3 Dec 23:45.
- **Resolution:** git records only the commit date; work dates before it cannot be verified. Minor.

### C28. Shortcut-debt note

- **A:** `README.md` l.19: "Shortcut debt (`/ponytail-debt`, 28 Nov): none".
- **B:** `CLAUDE.md` asks for `/ponytail-debt` before the freeze, and demo code was added on 3 Dec.
- **Resolution:** execution check: grep finds 0 `shortcut:` markers in `capauth/`, `demo/` and `tests/` (4 Dec). The claim is still true; only the date is stale. Minor.

### C29. Stale historical note

- **A:** `phase 1 data/papers/download_status.md`: "No complete paper PDFs have been saved".
- **B:** three PDFs are in `phase 1 data/papers/` (mtimes 17:17-17:25 on 4 Oct, after the note at 16:55).
- **Resolution:** execution evidence wins. The note is stale and belongs to the old topic.

## E. Checked, no conflict found

- **Orchestration state claims verified:**
  - HEAD 83c58b1 = b2ddac6 + `.claude/launch.json` (`git show --stat 83c58b1`);
  - G1-G5 exist;
  - 16 result folders exist;
  - pinned runs in `config.yaml` match folder names.
  - The test-suite count (1110 passed, 2 skipped) was **not re-run** by a01.
- **Live-run conditions:** PRD F11 asks for C0, C1, C4:ed25519 and C4:ch-ec, and `e1.csv`/`e2.csv` live rows cover exactly these.
- **H2 bound** (`docs/PRD.md` §8):
  - FRR(C4): 6/204 replay and 2/68 live, both 2.9%, so ≤ 5%.
  - TSR(C4) = TSR(C0) = 100% in replay and live (`e2.csv`).
- **SPEC §18 traceability rows** checked against the Phase I PDF sections: §III-F, §VI-A, §VI-B and §VI-C exist with the cited content.
- **`config.yaml`** `c4_default_mode: ed25519` matches PRD §4 ("default mode in the code").
