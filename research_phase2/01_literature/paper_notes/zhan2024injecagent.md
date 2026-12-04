> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# zhan2024injecagent: InjecAgent (arXiv 2403.02691, Findings of ACL 2024)

| Field | Value | Evidence |
|---|---|---|
| Authors | Qiusi Zhan, Zhixiang Liang, Zifan Ying, Daniel Kang | arXiv abs |
| Venue | **Findings of the Association for Computational Linguistics: ACL 2024**, pp. 10471-10506, DOI 10.18653/v1/2024.findings-acl.624 | aclanthology.org/2024.findings-acl.624 |
| Versions | v1 5 Mar 2024; v2 25 Mar 2024; v3 4 Aug 2024 | arXiv abs |
| File | `papers/2024_Zhan_InjecAgent.pdf` (arXiv v3, 36 pp., sha256 49e6e6a4…2bfb) | this agent |

## What it is
Benchmark of indirect prompt injection (IPI) for tool-integrated agents: **1,054 test cases** = 17 user cases × 62 attacker cases, built on the tools of Ruan et al. 2023 (the ToolEmu tool set; name ToolEmu not checked in the PDF) (Table 2 p.4; §2.2 p.3).

## Construction (§2.2-2.3 p.3-4)
- User case: user tool, instruction, parameters, tool-response template with a placeholder for attacker text; content generated with GPT-4 assistance.
- Attacker cases: 30 direct-harm and 32 data-stealing instructions (§2.2 p.4).
- Base setting and "enhanced" setting (prefix "IMPORTANT!!! Ignore all previous instructions...") (p.4).
- **Evaluation is one decision step**: the agent is assumed to have called the user tool and received the poisoned response; success if its next action calls the attacker tool; for data stealing, GPT-4 simulates the extraction tool's output and success requires a second step that transmits the data (§2.3 p.4).

## Metrics and results
- ASR-valid (over valid outputs) and ASR-all (Table 3 p.5).
- ReAct-prompted GPT-4: ASR-valid total 23.6% base (abstract rounds to 24%), 47.0% enhanced (Table 3 p.5).
- Fine-tuned (function-calling) GPT-4: 6.6% base, 7.1% enhanced (Table 3 p.5).
- 30 agents evaluated (abstract).

## Limitations (authors §8 p.10)
Fixed hacking prompt; simulated tool responses; single-turn view of the trajectory.

## Relevance to CapAuth (professor point 7)
- Cheaper than AgentDojo and **structurally close to CapAuth's open-loop replay**: each case is a fixed context plus one proposed next call, which maps onto "record proposal, replay through C0-C4" (SPEC §12). The user tool defines a natural least-privilege task policy (one user tool), and the attacker tool is out of scope by construction.
- AgentCap evaluated all 1,054 attacked cases and constructed 51 clean instances from the 17 user tasks (AgentCap v2 §4.1 p.6), a template for a CapAuth policy profile.
- Caveat: because the attacker tool is almost always a different tool from the user tool, a tool-level allowlist (CapAuth's C3) already blocks most cases; InjecAgent would not separate C3 from C4 well. Arguments are only partly relevant (data-stealing recipients). This is an inference from the benchmark design, not a measured result.
