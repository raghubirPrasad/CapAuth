> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a01-context (Agent 01, Project Context and Historical Research)

Date: 4 Dec 2026. Round 1/2. Repo: `crypto_project/`; HEAD 83c58b1.

## Assigned task

Reconstruct the project context and history, and write four files under `research_phase2/00_context/`:

1. `source_inventory.csv`: every source, with sha256, size, date and whether it is accessible;
2. `course_requirements.md`: the Phase II/III requirements that can be found, each with a pointer, and an explicit list of what was not found;
3. `phase1_reconstruction.md`: Phase I's research question, decisions, Eq. 3 and Eq. 4, hypotheses, the Table II vs §III-A contradiction, which ideas were implemented or dropped, and outdated assumptions;
4. `contradictions.md`: every conflict found, resolved by the given hierarchy.

## Inputs inspected / files read

- **Phase I and history:**
  - `phase 1 data/oldchat.md` (whole: user turns and outputs fully; tool-call code blocks skimmed);
  - `Claude-Phase 1 spec and PRD-20261125-1440.md` (whole);
  - `phase 1 report.pdf` (all 10 pages, Read tool; metadata via pypdf);
  - `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` (structure, front matter, §III-A, §III-G, Tables I/II, equations);
  - Overleaf zip (listing; `cmp` against the tex);
  - the two Phase I docx files (pandoc to text; grep for placeholders);
  - `phase 1 data/research/*` (all four files);
  - `phase 1 data/papers/download_status.md`;
  - `phase 1 data/references/*.bib` (titles only);
  - `phase 1 data/tmp/source_text/Zero-trust ... firewalls.txt` (grep only, to check [1]'s abstract and §3.2.1).
- **Course:**
  - `../Cryptography/Project Materials/Instruction 1.pdf`, `Mid-sem Report Instructions.pdf`, `Cryptography Report Phase 1 and 2.pdf` (Read tool, all pages);
  - `Cryptography Presentation.pptx` (unzipped to the scratchpad; slide and notes XML text);
  - `../Cryptography/BITS F463-CRYPTOGRAPHY-Final.docx` and `Final(1).docx` (pandoc to markdown in the scratchpad; diffed).
- **Repo:**
  - `docs/PRD.md` (whole);
  - `docs/SPEC.md` (§1-§3, §4.1, §7-§9, §12 metrics rows, §16 P1, §17-§19);
  - `docs/DECISIONS.md` and `docs/PAYLOAD_PILOT.md` (whole);
  - `CONTRIBUTIONS.md`, `README.md`, `config.yaml`, `Makefile`, `.gitignore`, `.claude/launch.json`;
  - `gates/G*.ok` (commit and time fields);
  - all 16 `results/*/manifest.json` (summary fields);
  - `results/20261129-1310-e6b0d11/tables/{e1,e2,e7,mcnemar,e6,e6_matrix,e3,e4}.csv` (aggregate tables only);
  - function signatures in `capauth/broker/decide.py`, `capauth/delegate.py`, `capauth/policy.py`, `capauth/issuer.py`, `capauth/eval/metrics.py`.
- **Git:** `git log` (all 19 commits, with authors and trailers), `git tag`, `git show --stat` for 83c58b1 and b2ddac6, `git log 2ff5bd7..HEAD -- capauth`.
- **Web:** a ChatGPT share link (ID not published) via WebFetch, twice. Both returned **HTTP 503**; recorded as inaccessible.
- **Not opened:**
  - any test-split corpus file or raw recording;
  - `results/*/tables/cases.csv` and `case_outcomes.csv` (per-case);
  - `secrets/`;
  - the eight paper PDFs themselves (only the text extract of [1], via grep).

## Files written

- `research_phase2/00_context/source_inventory.csv` (111 data rows).
- `research_phase2/00_context/course_requirements.md`.
- `research_phase2/00_context/phase1_reconstruction.md`.
- `research_phase2/00_context/contradictions.md`.
- `research_phase2/11_agent_worklogs/agent_outputs/a01-context.md` (this file).
- Scratch only (not in the repo), under `<scratchpad>/phase2/`:
  - `make_inventory.py` (the inventory generator; re-runnable);
  - `pptx/`;
  - `bits_f463_final.md`, `bits_f463_final_1.md`;
  - two Phase I docx text dumps;
  - `abs.txt`.

## Commands run (all read-only on the repo, apart from the five files above)

- `ls`, `find`, `wc`, `grep`, `sed -n`, `head`, `od -c`, `cmp`, `diff`, `unzip -l/-p/-q` (pptx into the scratchpad), `mdls`, `mdfind` (to look for the missing files);
- `git log/show/tag/rev-list/diff --stat`;
- `/opt/anaconda3/bin/pandoc` (docx to markdown/plain, into the scratchpad);
- `/opt/anaconda3/bin/python` (pypdf metadata; manifest summaries; the inventory script; small text replacements in my own files);
- WebFetch (one URL, twice).
- No installs, no git writes, no LLM or Ollama calls, no `make`, no test run.

## Verified findings (with evidence)

1. **All course documents on this machine are from the previous offering.**
   - The handout is "Second Semester 2025-26", 02 Feb 2026, with deadlines in Apr-May 2026 (handout §7).
   - No current Phase II/III brief exists here.
   - The "20 pages", "before 10 Dec" and rubric marks in the PRD trace only to an AI chat summary of an unseen brief (Claude export l.54, l.433-436; `docs/PRD.md` l.9, l.200, l.263-277).
2. **`Instruction 1.pdf` defines Phase 2 as design and architecture and Phase 3 as prototype and defense** (p.1-2). The PRD defines Phase II as implementation and evaluation and Phase III as the seminar (l.6). See contradictions C01.
3. **"No AI Generated content"** is printed in red on p.1 of `Mid-sem Report Instructions.pdf`. No rule on AI use for code or experiments was found anywhere.
4. **Phase I provenance** (professor feedback item 1): details kept privately; evidence in the local `oldchat.md` (l.2130 for the "Draft status" note, tex l.75).
5. **The submitted PDF's wording differs from the tex.** The changed wording caused the Table II row 1 vs §III-A contradiction:
   - tex l.203: "fixed, predictable ... as ... vary";
   - PDF p.7: "changes as the network grows".
   - [1]'s abstract confirms §III-A ("constant regardless of network size, rule growth, or concurrency"; source_text l.26-27).
   - The changed wording also produced Table I row 2 ("I want to ask about...", tex l.181) and the broken §III-G sentence (tex l.159).
6. **Eq. 5 rendering bug.** The cause is a literal TAB in the tex at l.281-282 (`od -c`), from `\text` written inside a non-raw Python string in the build script.
7. **`phase 1 report.pdf` was compiled 2026-11-22** (PDF CreationDate). It may not be the byte-identical submitted file. The submitted source is still missing (PRD §13 Q6).
8. **Phase I compliance gaps** measured against the Phase 1 template:
   - no student IDs and no contribution statement (p.1);
   - abstract about 276 words against 150-250;
   - 7 keywords against 4-6;
   - no diagrams;
   - no feasibility or challenges sections.
9. **Contributions.** `CONTRIBUTIONS.md` says "Owners are not assigned yet". All 19 commits come from one account, and 18 carry a Claude co-author trailer.
10. **Macaroon results vs PRD.** E6 results show macaroon mode allows **three** holder-binding variants (`e6_matrix.csv`). PRD §9 criterion 2 says two. `docs/DECISIONS.md` item 6 already proposes the fix.
11. **H1 vs C1.** On the crafted family, C1 = C4 (0/144 each; McNemar p=1.0). On the LLM family C1 is 18/120 and C4 is 0/120 (p=0.031). C1 costs FRR 11.8% and TSR 80.6% in replay (`e1.csv`, `e2.csv`, `mcnemar.csv`).
12. **Gates and release tag.** The gate files attest commit 2ff5bd7, and `capauth/` changed in four later commits. There is no `v1.0` tag. The latest `make all` run is at e6b0d11 with `problems: []`. HEAD differs from it only in demo, test and doc files.
13. **Who sets scope.** Root scope comes from team-written YAML policies (SPEC §4.1; `capauth/issuer.py:20`). The model can only narrow it, via `delegate`, checked by Eq. 4′ (`capauth/delegate.py:13`; `docs/DECISIONS.md` item 23).
14. **Missing works.** Biscuit, UCAN, RFC 8693, DPoP, SPIFFE and IsolateGPT, all named in the professor's feedback, appear nowhere in PRD, SPEC or DECISIONS (grep: 0 hits).

## Remaining uncertainty

- The current offering's Phase II/III requirements: page limit, template, deadline, seminar date, rubric, rules on AI in code, similarity threshold, venue rules. None are on this machine.
- Whether `phase 1 report.pdf` equals the submitted PDF.
- The professor's feedback was available only as the orchestrator's summary.
- The ChatGPT share link could not be read (HTTP 503).
- The abstract word count is from a manual transcription of the rendered PDF (±a few words).
- Venue and DOI details of the eight papers were not re-verified (literature agents' job).
- The test-suite count (1110 passed, 2 skipped) was not re-run.
- Whether the gate commands call the LLM was not checked.

## Recommendations (for the team; proposals only)

1. Ask the instructor, before writing:
   - Phase II/III definitions, page limit, template, deadline and seminar date;
   - whether arXiv, RFC and IETF sources are allowed;
   - AI disclosure for code;
   - whether an AgentDojo or InjecAgent subset is expected (course_requirements §12).
2. Write the Phase II report entirely by hand. Do not reuse any sentence from the Phase I PDF or tex. Remove the AI note. Fix Eq. 5, Table I row 2, §III-G and Table II row 1. Use one voice.
3. Add a team-agreed contribution statement, and fill workstream owners in `CONTRIBUTIONS.md`.
4. Add the Phase 2 design artefacts the course docs ask for: sequence diagrams, key management, a CIA/non-repudiation analysis. Add a "lessons learned" item.
5. Before the freeze: tag `v1.0`, re-run `make all`, and consider re-earning the gates at the release commit.
6. Update the PRD wording for macaroons (C15) and the SPEC items in C16-C20. These are proposals; the PRD and SPEC were not edited.

## Dependencies on other agents

- **Literature agents:** venue/DOI checks of the eight Phase I papers and of PRD §1.1; adding Biscuit, UCAN, RFC 8693, DPoP, SPIFFE, IsolateGPT, CaMeL, Progent, AgentDojo and InjecAgent; replacements for [3], [6], [7], [8].
- **Experiments and statistics agents:** the H1 nuance on the crafted family (C22); E3/E4 vs the PRD pilot numbers (not compared here).
- **Benchmark agents:** the AgentDojo/InjecAgent decision (C09).
- **Paper and presentation agents:** course_requirements.md §2-§7 and the NOT FOUND list.

## Completion status

Complete for the assigned scope. All four deliverables and this worklog are written. Items that could not be verified are marked UNVERIFIED or NOT FOUND in the files.
