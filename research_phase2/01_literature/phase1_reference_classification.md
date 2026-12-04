> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Phase I references: classification for Phase II

Agent a02c-lit-crypto, 4 Dec 2026. Paths are relative to the repo root.

Scale used:
- **Directly relevant**: CapAuth builds on it or must be compared with it in the report.
- **Supporting**: supplies a definition, design precedent or comparator that the report can use.
- **Contextual**: motivation or background only; at most one sentence in the report.
- **Out of scope**: does not bear on capability authorization for tool-using agents; drop from the Phase II survey (the professor called several of these off topic).

Bibliographic data below was checked against Crossref on 4 Dec 2026 (DOI, authors, journal, volume, issue, pages). All eight Phase I bibliography entries (tex l.311-325) match Crossref exactly.

## 1. The eight PDFs in `phase 1 data/New reports/` (= Phase I bibliography r1-r8)

| Ref | Paper (venue, verified) | File sha256 (prefix) | Phase I class (tex l.91) | **Phase II class** | One-line reason |
|---|---|---|---|---|---|
| r1 | Díaz-Sánchez et al., "Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls", FGCS 176, art. 108227, 2026, doi 10.1016/j.future.2025.108227 | 73a210db | Direct | **Directly relevant** | Source of CapAuth's chameleon-hash delegation (SPEC §6.4); signed, policy-carrying, per-flow tokens with holder collisions. Notes: `paper_notes/diazsanchez2026zerotrust.md` |
| r5 | Emami et al., "LLM-Enabled In-Context Learning for Data Collection Scheduling in UAV-Assisted Sensor Networks", IoT-J 12(23) 51664-51676, 2025, doi 10.1109/JIOT.2025.3615410 | 7c71989e | Supporting | **Supporting** | Deterministic rule verifier between LLM output and execution, tested against manipulated task descriptions; precedent for "model proposes, verifier decides" (Phase I Eqs. 15-16 came from it). No cryptography |
| r4 | Rivkin et al., "AIoT Smart Home via Autonomous LLM Agents" (SAGE), IoT-J 12(3) 2458-2472, 2025, doi 10.1109/JIOT.2024.3471904 | 0352543e | Supporting | **Contextual** | Shows LLM agents calling device APIs that change state (motivation for a tool boundary); no authorization mechanism to compare with |
| r2 | Chen et al., "AgentChain: Blockchain-Empowered Multi-Agent Coordination for Trustworthy LLM Question-Answering Systems", TDSC 23(4) 8501-8518, 2026, doi 10.1109/TDSC.2026.3685256 | da42f07e | Contextual | **Contextual** | LLM multi-agent answer integrity via consensus; no tool permissions or credentials |
| r3 | Xue et al., "FLUTE: FSS-Based Secure Two-Party LLM Inference Using Partial Transformer Encryption", TDSC 23(1) 685-702, 2026, doi 10.1109/TDSC.2025.3610646 | 9221432b | Supporting | **Out of scope** | Inference confidentiality, not action authorization; the professor named FLUTE off topic |
| r6 | Wen et al., "Defending Against Network Attacks for Secure AI Agent Migration in Vehicular Metaverses", IoT-J 13(3) 4153-4166, 2026, doi 10.1109/JIOT.2025.3633501 | 6f75c011 | Contextual | **Out of scope** | Network-level DDoS/RSU trust for agent migration; the professor named the vehicular migration paper off topic |
| r7 | Yang et al., "LIVA: A Multi-Agent LLM-Assisted System for IoT Vulnerability Analysis", TDSC 23(3) 6474-6489, 2026, doi 10.1109/TDSC.2026.3665343 | f39ae70b | Contextual | **Out of scope** | Offline firmware taint analysis; no runtime authorization; the professor named LIVA off topic |
| r8 | Okafor et al., "ConfidSPEC-V2X: A Quantum-Blockchain Intelligence for Mitigating Confidentiality Threats in Vehicle-to-Everything Networks", IoT-J 13(14) 31319-31334, 2026, doi 10.1109/JIOT.2026.3686364 | bcbffd2e | Supporting | **Out of scope** | V2X confidentiality (CV-QKD, DRL, blockchain PKI); agents are DRL controllers, not LLM tool agents; the professor named V2X off topic |

Result: one directly relevant paper, one supporting, two contextual, four out of scope. This matches the professor's point (3) that only [1] is directly relevant.

## 2. The three PDFs in `phase 1 data/papers/`

| File | Paper | Venue status | **Class** | One-line reason |
|---|---|---|---|---|
| `01_secure_ai_agent_migration_author_preprint.pdf` (3a15e8ce) | Same paper as r6 (arXiv 2412.20154v1, 28 Dec 2024) | Preprint of r6; journal version is r6 | **Out of scope** | Duplicate of r6; if ever cited, cite the IoT-J version |
| `02_beyond_pki_dnssec_delegation_author_accepted_manuscript.pdf` (6ffa4c2b) | Diaz-Sanchez, Almenarez, Campo, García-Rubio, Sherratt, "Beyond PKI: a DNSSEC delegation approach for scalable dynamic credential management in IoT" | IoT-J 12(21) 45663-45679, 2025, doi 10.1109/JIOT.2025.3600371 (CentAUR cover page; Crossref still shows early-access "1-1") | **Directly relevant** | Same group as [1]; chameleon-hash signature delegation limited by signed pattern records checked before crypto; SPEC §6.4 cites it. Not cited in Phase I. Notes: `paper_notes/diazsanchez2025dnssec.md` |
| `03_llm_timing_side_channel_author_preprint.pdf` (ceaf2dc0) | Song et al., "The Early Bird Catches the Leak: Unveiling Timing Side Channels in LLM Serving Systems" (arXiv 2409.20002v5, 21 Oct 2025) | arXiv comment says accepted by IEEE TIFS; final TIFS DOI/volume **UNVERIFIED** (not found in this pass) | **Out of scope** | KV-cache/semantic-cache timing leaks of prompts; no authorization; at most one line in the threat model's exclusions. Not cited in Phase I |

PRD l.270 asks to "verify every venue, including /papers/03": done above as far as public pages allow; TIFS acceptance rests on the arXiv comment only.

## 3. The bibliography of `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex`

`\begin{thebibliography}{8}` at l.309 holds exactly r1-r8 (l.311-325), identical to §1. No other works are cited. The Overleaf zip (`report/Cryptographic_Authorization_Overleaf_Project.zip`) contains only `main.tex` and `README.md`; its `main.tex` has the same size (50,164 B) as the tex above. The submitted `phase 1 report.pdf` lists the same eight references (PDF p.9-10).

## 4. Second-order references reached through [1] and papers/02 (crypto side only)

Listed so the Phase II survey can add the works the professor asked for with a traceable path from the anchor paper. "Verified" = checked against Crossref or the source's own page by this agent; otherwise the data is as printed in the citing paper.

| Work | Cited as | Verified | **Class** | Reason |
|---|---|---|---|---|
| Krawczyk & Rabin, Chameleon Signatures, NDSS 2000 / ePrint 1998/010 | [1] [34],[35] p.14; DNS [47],[48] p.17 | yes (NDSS page; full text read; ePrint page) | **Directly relevant** | Defines the primitive; DL hash `g^m y^r`; its key exposure is why CapAuth uses AdM. `paper_notes/krawczyk2000chameleon.md` |
| Ateniese & de Medeiros, On the Key Exposure Problem in Chameleon Hashes, SCN 2004 (LNCS, pub. 2005), doi 10.1007/978-3-540-30598-9_12 | [1] [36]; DNS [53] | metadata + abstract only; **full text inaccessible** | **Directly relevant** | Named by SPEC §6.4 as CapAuth's scheme. `paper_notes/ateniese2004keyexposure.md` |
| Camenisch et al., Chameleon-Hashes with Ephemeral Trapdoors, PKC 2017, doi 10.1007/978-3-662-54388-7_6 | [1] [37]; DNS [54] | metadata + abstract | **Supporting** | Stronger collision-resistance notion; cited by [1] next to AdM. `paper_notes/camenisch2017chet.md` |
| Birgisson et al., Macaroons, NDSS 2014, doi 10.14722/ndss.2014.23212 | [1] [26] p.14 | Crossref | **Directly relevant** | CapAuth's macaroon comparator (SPEC §6.5); professor asked for it. Notes by another literature agent: `paper_notes/birgisson2014macaroons.md` |
| Hardt (ed.), OAuth 2.0, RFC 6749 | [1] [25] | as printed | **Supporting** | Basis of C2/C3 bearer conditions; professor asks for the OAuth/RFC 8693 contrast. Notes by another agent: `paper_notes/rfc6749.md`, `paper_notes/rfc8693.md` |
| Privacy Pass RFCs 9576, 9577, 9578 | [1] [27]-[29] | as printed | **Contextual** | [1]'s token inspiration (p.3, p.13); CapAuth does not use anonymous tokens |
| RSA blind signatures RFC 9474; OPRF RFC 9497 | [1] [30],[31] | as printed | **Out of scope** | Unlinkable issuance; not in CapAuth |
| RATS architecture RFC 9334 | [1] [16] | as printed | **Contextual** | Attestation is out of scope in [1] and in CapAuth |
| NIST SP 800-207 Zero Trust Architecture | [1] [4] | as printed | **Contextual** | Framing for "verify every call" |
| ElGamal 1985 | [1] [33]; DNS [52] | as printed | **Contextual** | DL background |
| MuSig (Maxwell et al. 2019), MuSig-DN (Nick et al. 2020) | [1] [38],[39] | as printed | **Out of scope** | [1]'s aggregated keys; not implemented in CapAuth |
| Ateniese & de Medeiros, Identity-Based Chameleon Hash and Applications, FC 2004, doi 10.1007/978-3-540-27809-2_19 | DNS [50] | Crossref | **Contextual** | Earlier key-exposure fix (per AdM abstract) |
| Klonowski & Lauks, Extended Sanitizable Signatures, ICISC 2006, doi 10.1007/11927587_28 | DNS [49] | Crossref | **Contextual** | Chameleon hashes underpin sanitizable signatures (DNS p.4) |
| Canetti, Goldreich, Halevi, The random oracle methodology, revisited, JACM 51(4) 2004 | DNS [51] | as printed | **Contextual** | Relevant only if the report's security argument uses the random-oracle model |

## 5. What Phase I and the course say about approved venues and date windows

| Statement | Pointer |
|---|---|
| Phase I used only journals "named by the instructor": TDSC, IoT-J, FGCS; window October 2024 to October 2026 ("two-year window") | tex l.89 (§"Review Scope and Method"); `phase 1 report.pdf` §II p.2 |
| Screening rule: included only if the journal is named in the assignment, the final or online date is in the period, and the PDF is a journal article; "no conference paper is counted" | tex l.95 |
| Window stated as "our agreed window of 4 October 2024–4 October 2026" (so possibly agreed by the team, not set by the instructor) | `phase 1 data/oldchat.md` l.48; also l.498, l.504 |
| An earlier topic search (searchable encryption, 4 Oct 2026) names "Instructor-listed journal families searched: IEEE Transactions on Information Forensics and Security; IEEE Transactions on Dependable and Secure Computing; Future Generation Computer Systems. The provided list is a list of journals, not conferences." | `phase 1 data/research/search_log.md` l.3-5 |
| The instructor's full journal list is **not on this machine**. The chat cites a pasted-text attachment, which does not exist here | `oldchat.md` l.7-8; checked with `ls` on 4 Dec 2026 |
| Course template: references "in a standard research format such as IEEE / APA"; "Include research papers, books, and technical documentation"; no venue list and no date window | `../Cryptography/Project Materials/Mid-sem Report Instructions.pdf` p.4 |
| `Instruction 1.pdf` (Phase 1-3 description) and the course handout (`BITS F463-CRYPTOGRAPHY-Final.docx`) contain no venue or date rule | full text of both, read 4 Dec 2026 |
| Same conclusions, from the context agent | `research_phase2/00_context/course_requirements.md` §8 |

Consequences for the crypto sources:
- Inside the Phase I screen: [1] (FGCS, online 31 Oct 2025) and the DNSSEC paper (IoT-J, 2025; exact online date not checked).
- Outside it: KR (NDSS 2000), AdM (SCN 2004), Camenisch et al. (PKC 2017), Ateniese et al. (EuroS&P 2017), Derler et al. (NDSS 2019). They are the primary sources of the primitive CapAuth implements, and [1] itself cites the first three.
- The professor's feedback asks for Macaroons (NDSS 2014), RFC 8693, DPoP, SPIFFE, CaMeL, Progent, IsolateGPT, which also fail a journal-only, 2024-2026 screen. That suggests the screen does not bind Phase II, but nothing on this machine says so.

## 6. Contradictions found

- Phase I classed FLUTE (r3) and ConfidSPEC-V2X (r8) as Supporting (tex l.91, l.205, l.210); the professor called them off topic. Resolved here in favour of the professor: Out of scope.
- `search_log.md` names TIFS, TDSC, FGCS as instructor-listed; the Phase I report names TDSC, IoT-J, FGCS. Not a real conflict (each lists the journals used in that search), but it shows the full list has at least four journals and is not reproduced anywhere on this machine. Unresolved.
- The DNSSEC paper's page range: CentAUR cover gives 12(21) 45663-45679; the Crossref record still has early-access data. Use the CentAUR/IEEE values, after checking IEEE Xplore.

## 7. Decisions for the team

1. Does the journal + Oct 2024-Oct 2026 screen still apply in Phase II? If yes, KR, AdM and the other primitive papers need an explicit exception ("foundational primitives") or must be cited only through [1]. Ask the instructor.
2. Drop r3, r6, r7, r8 (and papers/01, papers/03) from the Phase II survey, or keep one sentence each? The professor's feedback points to dropping.
3. Add the DNSSEC paper (papers/02) to the survey (PRD l.270 already says so).
