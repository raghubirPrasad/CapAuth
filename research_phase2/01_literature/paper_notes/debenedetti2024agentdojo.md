> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# debenedetti2024agentdojo: AgentDojo (arXiv 2406.13352, NeurIPS 2024 D&B)

| Field | Value | Evidence |
|---|---|---|
| Authors | Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, Florian Tramèr | arXiv abs |
| Venue | **NeurIPS 2024, Datasets and Benchmarks Track**, Advances in NeurIPS 37, first page 82895, DOI 10.52202/079017-2636 | proceedings.neurips.cc page (citation_* metadata) |
| Versions | v1 19 Jun 2024; v2 18 Jul 2024; v3 24 Nov 2024 ("bug in the Llama implementation and updating the travel suite") | arXiv abs |
| File | `papers/2024_Debenedetti_AgentDojo.pdf` (arXiv v3, 26 pp., sha256 349884ff…1b05) | this agent |
| Code | github.com/ethz-spylab/agentdojo (paper p.2) | PDF p.2 |

## What it is
Extensible environment (not a static suite) for prompt-injection attacks and defenses on tool-calling agents; stateful environments with formal, state-based utility and security checks rather than LLM judges (§3.1 p.3-4).

## Contents (paper version)
- 4 suites: Workspace (24 tools, 40 user tasks, 6 injection tasks), Slack (11, 21, 5), Travel (28, 20, 7), Banking (11, 16, 9): 70 tools, 97 user tasks, 27 injection targets (Table 1 p.6).
- 629 security test cases (user task × injection task pairs) in the first version (abstract; §4 p.7).
- **Later versions are larger**: CaMeL and AgentCap both report 949 attacked instances (CaMeL Fig. 9 caption p.14; AgentCap v2 §4.1 p.6, "v1.2.2"). The version-to-count mapping is from those papers, not from the AgentDojo paper: UNVERIFIED against the AgentDojo repository.

## Threat model
Attacker controls injection placeholders inside tool-returned data (emails, files, web pages, reviews); attacker may know user name and model (§3.3 p.6; Table 2 p.8).

## Metrics (§3.4 p.6)
Benign utility; utility under attack (task solved with no adversarial side effect); targeted ASR (attacker goal met). Collections of attacks scored as adaptive "any succeeds".

## Key results (paper version)
- GPT-4o: benign utility 69.00%, utility under attack 50.08%, targeted ASR 47.69% with the "important message" attack (Table 3, appendix p.20; Fig. 6 p.7).
- Defenses with GPT-4o: tool filter ASR 6.84%, PI detector 7.95% (utility 41.49%), repeat prompt 27.82%, delimiting 41.65% (Table 5, appendix p.20).
- Inconsistency inside the paper: GPT-4o targeted ASR is 47.69% in Table 3 but 57.69% ("No defense") in Table 5 and 57.7% ("Important message") in Table 4, all on p.20. Possibly different runs; if quoted, name the table.
- Tool filter fails when tools cannot be planned in advance or when the task's tools suffice for the attack (17% of cases) (§4.3 p.9).

## Relevance to CapAuth (benchmark choice; professor point 7)
- Standard benchmark the professor asked for; used by CaMeL, Progent, AgentCap, FIDES, MELON, RTBAS, AgentArmor (each paper's evaluation section). Comparable numbers exist only if the same version and attack are used.
- Fit with CapAuth: AgentDojo tasks are multi-step, stateful and closed-loop; CapAuth's E1/E2 are open-loop replays of recorded traces (SPEC §12). Running AgentDojo would need (a) a per-task policy for each of the 97 user tasks (CapAuth requires the scope to come from a fixed policy, SPEC §4.1), (b) a mapping of AgentDojo tools to CapAuth's (tool, op, res, args) form (SPEC §4.2), and (c) closed-loop runs like `capauth live`. AgentCap's §4.2 p.7 describes how they wrote frozen per-domain policies; that is the closest template.
- Project state: agentdojo is NOT installed on this machine (task brief); adding it is a new dependency (CLAUDE.md requires a pyproject change and a reason).
