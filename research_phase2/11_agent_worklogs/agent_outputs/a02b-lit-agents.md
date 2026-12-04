> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a02b-lit-agents (Round 1/2), 4 Dec 2026

## Assigned task
Literature on LLM-agent authorization/security and evaluation benchmarks: CaMeL, Progent, IsolateGPT, AgentCap, CAPMAS, DelegateGuard, Authenticated Delegation, IETF draft-niyikiza-oauth-attenuating-agent-tokens and other agent-delegation drafts, AgentDojo, InjecAgent, plus verified tool-boundary/IFC work (FIDES, MELON, ACE, Conseca, f-secure, others). Write per-paper notes, `refs_agents.bib`, `matrix_agents.csv`, `closest_work_agents.md` (AgentCap, CaMeL, Progent, IETF draft vs CapAuth as implemented), and this worklog.

## Inputs inspected
- Repo (read only): `docs/PRD.md` §1-§3 (lines 1-120), `docs/SPEC.md` §1-§13 (lines 1-778), `docs/DECISIONS.md` (all), `config.yaml` (model and pins, grep), `capauth/broker/decide.py`, `capauth/broker/revocation.py`, `capauth/delegate.py`, `capauth/issuer.py`, `capauth/policy.py`, `capauth/constraints.py` (parts), `capauth/grant.py` (limits), `capauth/chains/ed25519.py`, `capauth/chains/chameleon.py`, `capauth/enforcers/c1_judge.py`, `c3_scoped.py`, `c4_capability.py`, `capauth/agent/runtime.py`, `capauth/agent/delegation.py`, `capauth/tools/adapter_app.py`, `tests/property/test_subset.py` (function names only). `results/` only listed (folder and table names), no CSV content read.
- Web (read only): arXiv abstract pages for 20 ids; arXiv PDFs (15 files); proceedings.mlr.press (v267 index, south25a, zhu25z, zhu25k by mistake: unrelated paper), proceedings.neurips.cc (AgentDojo), aclanthology.org (InjecAgent), ndss-symposium.org (IsolateGPT, ACE pages), neurips.cc (FIDES poster page), datatracker.ietf.org API (document, state, group, relateddocument endpoints), ietf.org/archive/id (two draft texts).

## Files written (all new)
| Path | Content |
|---|---|
| `research_phase2/01_literature/paper_notes/suresh2026agentcap.md` | AgentCap v1/v2, full read |
| `.../paper_notes/debenedetti2025camel.md` | CaMeL v2 |
| `.../paper_notes/shi2025progent.md` | Progent v3 |
| `.../paper_notes/niyikiza2026aat.md` | AAT draft -02 |
| `.../paper_notes/ietf_agent_drafts_2026.md` | other agent drafts (correa-00 full; others abstract) |
| `.../paper_notes/veski2026capmas.md`, `trantruong2026delegateguard.md`, `south2025authdelegation.md`, `wu2025isolategpt.md` | full or main-section reads |
| `.../paper_notes/debenedetti2024agentdojo.md`, `zhan2024injecagent.md` | benchmarks |
| `.../paper_notes/costa2025fides.md`, `zhu2025melon.md`, `li2026ace.md`, `tsai2025conseca.md`, `wu2024fsecure.md` | partial reads (marked in each note) |
| `.../paper_notes/agent_defenses_abstract_only.md` | RTBAS, Design Patterns, AgentSpec, PFI, AgentArmor (abstract only) |
| `research_phase2/01_literature/refs_agents.bib` | 27 entries, each with a `verified` or note field |
| `research_phase2/01_literature/matrix_agents.csv` | 26 rows + header, 17 requested columns, incl. a CapAuth reference row |
| `research_phase2/01_literature/closest_work_agents.md` | point-by-point tables, 4 systems, plus proposals |
| `research_phase2/01_literature/papers/*` (17 files below) | downloaded sources |
| this worklog | |

Downloaded sources (all from arxiv.org/pdf/<id>v<n> or ietf.org/archive/id):

| File | Source | sha256 |
|---|---|---|
| 2024_Debenedetti_AgentDojo.pdf | arxiv.org/pdf/2406.13352v3 | 349884fffbf43282591c5accffd57bb651632f38e412fe303114941bdd111b05 |
| 2024_Wu_fsecure.pdf | arxiv.org/pdf/2409.19091v2 | d67c3a6280a917369b80c41528ee6bbcf3776ff696cd4c2ff0b40ec2b00d0c4f |
| 2024_Zhan_InjecAgent.pdf | arxiv.org/pdf/2403.02691v3 | 49e6e6a4a00c797a772ef905a154c0839426655027d5fa0ce6b632e6c1db2bfb |
| 2025_Costa_FIDES.pdf | arxiv.org/pdf/2505.23643v2 | 5fa1de1932aad07d3bae5c1401782b84c431f3b2c49cb3dfef06654b862b8813 |
| 2025_Debenedetti_CaMeL.pdf | arxiv.org/pdf/2503.18813v2 | c3719f6ce73eecf45e3764debef8a3d8ff8c9233b37d128c558b694ec3790cc7 |
| 2025_Shi_Progent.pdf | arxiv.org/pdf/2504.11703v3 | 6b96e0a25ddd5df8afc368e8f8f3798bf911caf40db23945617cc5d1f2f36f26 |
| 2025_South_AuthenticatedDelegation.pdf | arxiv.org/pdf/2501.09674v1 | 182c26975546830e23072e075e0eb7c9861da6d4124b2c76b4ff65b7117c1e6e |
| 2025_Tsai_Conseca.pdf | arxiv.org/pdf/2501.17070v3 | 717806ae0de0296e87aa9888624c2f203361cc5b57e229ef64885c3974795e83 |
| 2025_Wu_IsolateGPT.pdf | arxiv.org/pdf/2403.04960v2 | 1b5c4daa16650b006332780d9b450e5ee46bb5047585c03e50f7e7e24d12fc52 |
| 2025_Zhu_MELON.pdf | arxiv.org/pdf/2502.05174v4 | a2c5c63db8019b73f786037d65ce618b8b2ace090fafd192d2eda50861b38baf |
| 2026_Li_ACE.pdf | arxiv.org/pdf/2504.20984v3 | 5c471a8af317770873f15f1f97004a867f870c953036f4444dda1434772c24de |
| 2026_Suresh_AgentCap_v1.pdf | arxiv.org/pdf/2611.00729v1 | a6e111ff315fec1420f5483e18a647e069c9db315453f0cc16f1096ad6d3e027 |
| 2026_Suresh_AgentCap_v2.pdf | arxiv.org/pdf/2611.00729v2 | d545a1f8da9a9debf22622d00d7bd99704ab1d0b81b2a1554b4d231a505b24e8 |
| 2026_TranTruong_DelegateGuard.pdf | arxiv.org/pdf/2610.16005v1 | e2e66ffd8b287812ef5aff68fad6196b8f986a90e2334a08adddd79655f3b4e3 |
| 2026_Veski_CAPMAS.pdf | arxiv.org/pdf/2609.06500v1 | fb807f7604fad4ebe9b59b23c6dd258aa0730e95aac9a1ed4133220fd5b73ef9 |
| 2026_Niyikiza_AttenuatingAgentTokens_draft02.txt | ietf.org/archive/id/draft-niyikiza-oauth-attenuating-agent-tokens-02.txt | a7e23c35362c1fb60018a63343f8b0fdc1ce4a8c01fbf73af4a85e7ecf79f0f2 |
| 2026_Correa_AgentCapabilityBinding_draft00.txt | ietf.org/archive/id/draft-correa-agent-capability-binding-00.txt | b457a124c261640c696fadeb90a572392df2959115d98fd4f02f9397faa6e3f7 |

Year in file names = venue year where a venue was verified (IsolateGPT 2025, ACE 2026), else arXiv v1 year.

## Commands run (summary)
- `curl` of arXiv abstract pages and PDFs; `curl` of publisher pages and the datatracker JSON API; metadata parsed with short inline Python (`/opt/anaconda3/bin/python -I`).
- PDF text extraction with pypdf 6.15.0 from the user site of /opt/anaconda3 (run as `python -E -P <script>` from the scratch scripts folder, because `-I` hides the user site); texts kept in the scratch folder, not the repo.
- `grep`/`awk`/`sed` over extracted texts and repo code; `shasum -a 256`.
- CSV built with Python's csv module (scratch script `scripts/matrix.py`).
- No installs, no git writes, no LLM/Ollama calls, no test-suite runs.

## Verified findings (with evidence)
1. All seven arXiv ids in the brief exist and match the described titles: 2503.18813 CaMeL, 2504.11703 Progent, 2403.04960 IsolateGPT, 2611.00729 AgentCap, 2609.06500 CAPMAS, 2610.16005 DelegateGuard, 2501.09674 Authenticated Delegation (arXiv abs pages; PDFs). AgentDojo 2406.13352 and InjecAgent 2403.02691 also exist.
2. Venues verified: IsolateGPT NDSS 2025 (DOI 10.14722/ndss.2025.241131, PDF p.1); AgentDojo NeurIPS 2024 D&B (DOI 10.52202/079017-2636); InjecAgent Findings of ACL 2024, pp. 10471-10506 (DOI 10.18653/v1/2024.findings-acl.624); MELON ICML 2025 (PMLR 267); ACE NDSS 2026; South et al. published as "Position: AI Agents Need Authenticated Delegation", ICML 2025, PMLR 267 p.82211-. CaMeL, Progent (v3 "Preprint"), CAPMAS, f-secure: no venue. AgentCap: non-archival NeurIPS 2026 workshop (arXiv comment). DelegateGuard: SecAssure@ESORICS'26 per arXiv comment only. Conseca: HotOS 2025 per arXiv comment/PDF footer only. FIDES: NeurIPS 2026 poster page exists.
3. **AgentCap v2 appeared on 3 Dec 2026 and changes reported numbers** (utility gap 11.86 -> 4.18 points; InjecAgent utility under attack; Progent comparison now GPT-4o only; "lower ASR than Progent" -> "matches"). Evidence: v1 vs v2 §4.1-4.3 p.6-8 (`paper_notes/suresh2026agentcap.md`).
4. AgentCap matches PRD §1.1 (Ed25519-signed JWT, depth-decreasing attenuated chains, gateway checks expiry/revocation/agent identity, AgentDojo + InjecAgent, Progent baseline) (v2 §3.1 p.3, §3.4 p.5, §4.1 p.6). New details: per-call issuance with intent, argument provenance (taint-like), prerequisites, mutual exclusion, budgets, trust containment; delegation keeps action and resource fixed (a′ = a, r′ = r); no PoP/nonce/replay wording in either version.
5. No chameleon-hash or trapdoor delegation in any of the 14 papers or 2 drafts downloaded (case-insensitive grep over all extracted text; only hits are a reasoning paper named "Chameleon"). Supports PRD §2.1 claim 1 within this bounded set.
6. The IETF AAT draft -02 (individual Internet-Draft, intended Standards Track, not an RFC) contains every element of CapAuth's Ed25519 mode in standards form: holder-signed hops (I1), depth/TTL/capability monotonicity (I2-I4), parent hash (I5), per-invocation PoP over tool and exact args (I6, §7), audience, alg allowlist, fail-closed unknown constraints; it defines **no revocation** (§9.8) and leaves user-to-root-scope mapping to deployments (L313-316).
7. draft-correa-agent-capability-binding-00 (Independent Submission, Informational, 2026-11-17) specifies taint propagation across delegation chains and consent binding at the tool boundary (§5-§6), i.e. two of the professor's suggested novelty directions already exist as a draft profile on top of AAT.
8. Who sets the scope: CaMeL (engine-defined policies, §5.2 p.9), Progent (LLM-generated from the user query, §5 p.6-7), Conseca (LLM from trusted context, §3 p.3), CAPMAS (contrastive retriever, §6.4 p.8), DelegateGuard (trusted adapter, §4.3 p.8-9), AgentCap (deployment policy, §2 p.3), South et al. (structured, user-reviewed, §4.4 p.9-10), CapAuth (fixed per-task YAML, `capauth/enforcers/c4_capability.py:27-32`).
9. CapAuth has no taint/provenance, user confirmation, call budget or intent mechanism (grep of `capauth/`; the only "budget" is the agent step limit in `capauth/agent/runtime.py:39-51`).
10. datatracker lists 425 drafts with "agent" in the name; about 85 concern agent auth/identity/delegation; essentially all are individual submissions; the only WG-adopted agent draft found is draft-ietf-wimse-aims-01 (WIMSE), whose abstract is identical to draft-klrc-aiagent-auth-03 (state "Replaced").
11. AgentDojo's own paper is internally inconsistent on GPT-4o targeted ASR (47.69% in Table 3 vs 57.69%/57.7% in Tables 4-5, all p.20); later versions have 949 attacked instances (per CaMeL p.14 and AgentCap §4.1 p.6), not 629.
12. InjecAgent evaluates a single next action after a fixed poisoned response (§2.3 p.4); this maps onto CapAuth's open-loop replay, but its attacker tools are usually different tools from the user tool, so a tool-level baseline (C3) would already block most cases (inference, not measured).

## Contradictions found
- PRD §1.1 describes AgentCap correctly for v1; v2 (3 Dec) changed several numbers. PRD does not cite numbers, so no conflict, but any report text must cite v2.
- PRD §1.1 says Progent is "a privilege-control DSL"; Progent v3's core addition is LLM-generated policies with SMT-checked expansion control. Not a contradiction, but the PRD summary is out of date.
- CaMeL claims "using capabilities for agents has not previously been considered" (p.23). This is the authors' claim; it conflicts with nothing in CapAuth but means the report must not make a similar priority claim.
- AgentCap says verification "never trusts a cached 'was valid' state" (§3.4 p.5); CapAuth caches root-signature verification (SPEC §6.2, `decide.py:36-52`). Design difference, not an error; CapAuth re-checks time, revocation and scope every call.

## Remaining uncertainty
- AgentCap holder binding and replay protection: not described; code not found. UNVERIFIED.
- AgentCap delegation hop signer (delegator key or policy engine): UNVERIFIED.
- FIDES, MELON, ACE, f-secure: tables not transcribed; only headline numbers from intros/abstracts.
- Abstract-only items (RTBAS, Design Patterns, AgentSpec, PFI, AgentArmor, six IETF drafts) were not read.
- AgentDojo version-to-count mapping (629 vs 949) not checked against the AgentDojo repository.
- Conseca and DelegateGuard venues not checked against the venue sites. South et al. arXiv vs PMLR text not compared.
- The search started from the brief's list and from references inside those papers; no systematic database search. Leads not verified: MiniScope (2512.11147), ClawGuard (2604.11790), "Capability Gates Are Not Authorization" (2606.28679), Agentic JWT (2509.13597), SAGA (NDSS 2026), MCP Security Bench, MCPTox, Agent Security Bench.

## Process incident to disclose
While grepping `capauth/` for "taint|provenance|confirm|budget|intent", the command did not exclude the corpus, and about 10 single lines from test-split task files (`capauth/eval/corpus/tasks/test/T03-*`, `T16-*`) were printed to this agent's console (phrases such as a meeting-notes line). Nothing from them was used, written to any file, or used for tuning; later greps excluded the corpus. Reporting it because the brief forbids printing test-split files.

## Recommendations (for the team; not decisions)
1. Cite AgentCap as **v2** and the AAT draft as **-02**; both change quickly.
2. In the related-work and novelty discussion, treat signed attenuating agent tokens with argument constraints and PoP as prior art (AgentCap, AAT -02, draft-li, draft-asor). Keep the novelty claim to PRD §2.1 items 1-3; item 1 (chameleon-hash delegation) is still unrepresented in this search.
3. Use the "who sets the scope" comparison (finding 8) to answer the professor's point 5 with citations.
4. If any new mechanism is added after the freeze, note that taint propagation and consent binding are specified in draft-correa-00 and AgentCap `bound_params`; they would be implementations of prior designs.
5. If a standard benchmark is attempted, InjecAgent is cheaper and fits open-loop replay; AgentDojo is what the closest work reports. Both need a hand-written per-task policy profile (template: AgentCap v2 §4.2 p.7) and a new dependency.
6. Run one more targeted search (Round 2) on the unverified leads listed above, especially MiniScope and "Capability Gates Are Not Authorization".

## Dependencies on other agents
- Standards agent (RFC 8693, RFC 9396 RAR, RFC 9449 DPoP, Macaroons, Biscuit, UCAN, SPIFFE): notes already present in `paper_notes/` from another agent (e.g. `rfc8693.md`, `rfc9449.md`, `birgisson2014macaroons.md`); the AAT comparison here relies on them for the OAuth background. Check for duplicate bib keys when merging `refs_agents.bib` with other .bib files (none of my keys collide with the note file names seen).
- Benchmark agent (06_standard_benchmarks): AgentDojo/InjecAgent notes here give versions, sizes and metrics.
- CONTRIBUTIONS.md was not updated (write restriction of this round); the orchestrator or team should record this task (workstream per PRD §11).

## Completion status
Complete for Round 1 within the stated depth: 17 notes (14 papers + AAT draft + drafts survey + abstract-only batch), bib, matrix, closest-work comparison, worklog. Partial depth for FIDES, MELON, ACE, f-secure and all abstract-only items, as marked.
