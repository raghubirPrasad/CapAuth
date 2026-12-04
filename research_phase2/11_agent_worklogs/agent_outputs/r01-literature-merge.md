> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: r01-literature-merge (Round 2, literature reconciliation), 4 Dec 2026

Repo HEAD 83c58b1 (branch main). No git commands with side effects, no installs, no LLM/Ollama calls, no make targets, no test-split corpus or raw recording text opened (only aggregate `results/<run>/tables/*.csv`).

## Assigned task
Merge the Round-1 literature outputs of a02a (standards/capability tokens), a02b (agent security/benchmarks) and a02c (chameleon hashes/Phase I) into: `references.bib`, `literature_matrix.csv` (first columns "S. No.", "Reference and Paper Title"; order standards, capability systems, agent defenses, chameleon/trapdoor, benchmarks), `citation_verification.csv`, `source_manifest.csv`, `README.md`, `novelty_analysis.md` (all in `research_phase2/01_literature/`) and `research_phase2/RESEARCH_GAP.md`; spot-check at least 8 matrix cells.

## Inputs inspected
- Round-1 outputs: `01_literature/refs_{standards,agents,crypto}.bib`, `matrix_{standards,agents,crypto}.csv`, `closest_work_agents.md`, `phase1_reference_classification.md`, `chameleon_equations_from_sources.md`, `paper_notes/` (listing; `veski2026capmas.md`, `trantruong2026delegateguard.md` grep), `papers/` (all 38 files hashed and identity-checked).
- Worklogs: `11_agent_worklogs/agent_outputs/a02a-lit-standards.md`, `a02b-lit-agents.md`, `a02c-lit-crypto.md`; `05_experiments/manifests/run_index.csv`, `05_experiments/*.md` (grep for run e6b0d11); `00_context/contradictions.md`, `course_requirements.md` (grep).
- Repo docs (read only): `docs/PRD.md` l.16-107, l.150-175, heading list; `docs/SPEC.md` heading list and l.111-116, l.208, l.297, l.353, l.493-511, l.641-660, l.709, l.744, l.866.
- Code (read only): `capauth/constraints.py:1-45`, `capauth/enforcers/c3_scoped.py:1-35`, `capauth/enforcers/c4_capability.py:27-32`, `capauth/delegate.py:10-20`, `capauth/agent/delegation.py:1-12`, `capauth/chains/{chameleon.py:12-32, ed25519.py:37-48, macaroon.py:20-25}`, `capauth/broker/decide.py:68-72, 118-122`, `capauth/broker/revocation.py:15-20`, `capauth/tools/adapter_app.py:24-30`.
- Results (aggregates only): `results/20261129-1310-e6b0d11/tables/{e1.csv, e3.csv, e6_matrix.csv, e7.csv, mcnemar.csv}`; `ls results/`.
- Phase I: `phase 1 data/New reports/Zero-trust ... firewalls.pdf` (text extracted, Tables 4-7 checked); sha256 of `phase 1 data/papers/02_...manuscript.pdf`; `phase 1 data/research/paper_matrix.csv` header.

## External sources read (public pages and APIs only; nothing downloaded into the repo)
- Crossref API: 30 DOIs (27 from the bibs + ACE 10.14722/ndss.2026.230352, Conseca 10.1145/3713082.3730378, AgentSpec 10.1145/3744916.3764546).
- arXiv API (export.arxiv.org): 20 ids in the bibs + 4 leads (2512.11147, 2509.13597, 2606.28679, 2604.11790), metadata and abstracts.
- datatracker API: document and documentauthor/person records for 7 Internet-Drafts.
- PMLR pages south25a, zhu25z; NeurIPS 2024 proceedings page for AgentDojo (citation_* meta tags).
- NDSS paper pages for ACE and IsolateGPT (title, PDF link; no DOI shown).
- IACR ePrint abstract pages 1998/010, 2004/243, 2009/035, 2017/011, 2016/757, 2004/038 (HTTP 200). No ePrint PDF was requested (a02c had 403s there; not retried).

## Files written
- `research_phase2/01_literature/references.bib` (70 entries)
- `research_phase2/01_literature/literature_matrix.csv` (49 rows x 20 columns)
- `research_phase2/01_literature/citation_verification.csv` (70 rows)
- `research_phase2/01_literature/source_manifest.csv` (38 rows)
- `research_phase2/01_literature/README.md`
- `research_phase2/01_literature/novelty_analysis.md`
- `research_phase2/RESEARCH_GAP.md`
- this worklog
- Scratch only: `<scratchpad>/phase2/r01/` (`scripts/{extract.py, firstpage.py, crossref.py, arxiv.py, arxiv_abs.py, build_matrix.py, build_csvs.py}`, `text/*.txt` PDF extracts, `web/*` API responses).

## Commands run (summary)
- `shasum -a 256` on all 38 files in `papers/` and the two Phase I PDFs; `file`, `head`, `xxd` for format checks.
- `/opt/anaconda3/bin/python -E -P` with the already-installed user-site pypdf 6.15.0 for text extraction and first-page checks (PDF paths passed as arguments; scripts in scratchpad).
- `/opt/anaconda3/bin/python -I` scripts for Crossref/arXiv/datatracker queries (generic User-Agent, no personal data), CSV generation with column-count and key-existence asserts, bib validation (70 keys, no duplicates, brace balance 0).
- `curl` GETs to datatracker.ietf.org, proceedings.mlr.press, proceedings.neurips.cc, ndss-symposium.org, eprint.iacr.org (HTML pages only).
- `grep`/`sed`/`awk` on repo files and scratch extracts; `sed -i` only on scratch scripts and on `RESEARCH_GAP.md` (own file).

## Verified findings (with evidence)
1. No duplicate citekeys or duplicate works across the three Round-1 bibs (66 keys). Merged bib = 66 + 4 Round-2 leads = 70; renamed `south2025authdelegation_arxiv` -> `south2025authdelegation`, `_icml` -> `south2025position`, `ietfwimse2026aims` -> `kasselman2026aims` (`references.bib` header).
2. All 38 archived files' sha256 equal the values in the Round-1 worklogs; every PDF's first page matches its title and, for arXiv files, the claimed version stamp (`source_manifest.csv` "identity_check"). Krawczyk-Rabin PDF text layer is garbled (pypdf), as a02c reported.
3. 20 matrix cells spot-checked against the archived sources; all contents confirmed; one evidence pointer corrected: DelegateGuard 0.844 -> 0.20 is §5.5 p.11, not §5.4 (`01_literature/README.md` "Spot checks"; `papers/2026_TranTruong_DelegateGuard.pdf` p.11).
4. Bibliographic data completed or corrected from primary registries: Internet-Draft authors for asor/li/mcguinness/chen/wimse-aims (datatracker; Round-1 had surnames inferred from draft names); ACE DOI 10.14722/ndss.2026.230352, Conseca DOI + pages 8-17, AgentSpec DOI (arXiv API + Crossref); MELON pages 80310-80329, AgentDojo 82895-82920, South ICML pages 82211-82231 and 7-author list (PMLR/NeurIPS meta); UCAN Invocation and Revocation author lists (archived files' Authors sections).
5. South et al. ICML version lists 7 authors (no Dazza Greenwood); arXiv v1 lists 8 (PMLR meta; arXiv API).
6. IsolateGPT: Crossref title omits "Agentic"; PDF p.1, arXiv API and NDSS page include it (Crossref 10.14722/ndss.2025.241131).
7. **DelegateGuard §5.6 Table 1 p.12 compares five treatments (unrestricted, static allowlist, label-flow IFC, output monitor, DelegateGuard) on the same 26 within-authority attacks (leaks 18/3/3/0/3), and Prop. 1 p.13 proves capability predicates cannot stop leaks through an authorized observable sink.** This is prior art for parts of PRD §2.1 claims 2 and 3; Round-1 notes did not flag it (`novelty_analysis.md` §3, §8; `RESEARCH_GAP.md` Steps E-F).
8. Matrix-derived: only #11 UCAN, #13 AAT -02, #14 draft-correa and CapAuth have Yes on holder binding, argument constraints, offline attenuation and PoP; #13 defines no revocation (§9.8 L2973-2993) and none of #11/#13/#14 evaluates with LLM agents (`RESEARCH_GAP.md` Steps A-B).
9. No capability/agent row uses a chameleon-hash hop authenticator; chameleon rows are primitives or single-step delegations outside LLM agents (`literature_matrix.csv` column "Delegation authenticator"; `RESEARCH_GAP.md` Step C). The four Round-2 lead abstracts contain no chameleon/trapdoor terms (arXiv API).
10. AgentCap v2 has no PoP/nonce/replay wording (grep of extracted v2 text) and preserves action and resource on delegation (§3.1 p.3: a′ = a, r′ = r); its baselines are native, Progent, and in scenarios ambient authority and lifetime-and-budget-only (§4.3-4.4 p.7-8).
11. Aggregate results used: E1 replay R_unauth C3 154/264, C4:ed25519 0/264, C4:ch-ec 0/264, C1 18/264; live C4 0/69 both modes (`results/20261129-1310-e6b0d11/tables/e1.csv`); E7 replay 10/12 for C0, C2, C3, C4:ed25519, C4:ch-ec and 8/12 for C1 (`e7.csv`); E3 depth-1 mint medians ed25519 54.2 µs, ch-ec 51.9 µs, ch-dl 22,719 µs, macaroon 30.8 µs (`e3.csv`); E6 C3 allows A10 widening and A8 PoP rows, C4:macaroon allows A7 captured-fresh-rid and A8 rows (`e6_matrix.csv`).

## Contradictions found
- DelegateGuard evidence pointer §5.4 vs §5.5 (a02b matrix): resolved, pointer corrected in the merged matrix with an [r01] note.
- `closest_work_agents.md` §4 "Encoding" row says cbor2 canonical implements RFC 8949 §4.2.1; a02a finding 7 (local test) shows §4.2.3 length-first order, identical for CapAuth's text-only keys. a02a's tested statement taken; no consequence.
- South et al.: 8 authors (arXiv) vs 7 (PMLR). Unresolved which is "the" citation; both entries kept, team chooses.
- IsolateGPT title: Crossref vs PDF/NDSS page. Resolved in favour of the printed title.
- RFC 8693 / RFC 7009: Crossref omits the editors listed in the RFC headers. Resolved in favour of the RFC headers.
- PRD §2.1 claims 2-3 as worded vs DelegateGuard §5.6/Prop. 1: not a factual contradiction; claim wording should cite DelegateGuard (proposal, `novelty_analysis.md` §8).
- Observed while reading E6 (not my scope, confirms a02a): SPEC l.866 says "the two holder-binding variants" are allowed in macaroon mode; `e6_matrix.csv` shows three C4:macaroon allow rows (A7 captured-fresh-rid, A8 missing-pop, A8 foreign-pop).

## Remaining uncertainty
- AdM (#38), CHET, Redactable Blockchain, Chen 2004/2009: full texts unread; the property claim 1 depends on is UNVERIFIED (a02c D14).
- 15 matrix rows abstract-only, 3 metadata-only; the four Round-2 leads and SAGA (NDSS 2026) unread.
- Matrix status labels are relabellings of Round-1 cells; only the 20 spot-checked cells were re-verified against sources by this agent.
- DNSSEC final IEEE pagination, Miller et al. report number, ACE camera-ready pages, Biscuit/UCAN/SPIFFE commit metadata (not re-queried).
- Results numbers come from run `20261129-1310-e6b0d11`, not regenerated.

## Recommendations (proposals; see `novelty_analysis.md` §8)
1. Cite DelegateGuard §5.6 and Prop. 1 alongside claims 2 and 3; narrow the wording to what is specific to CapAuth.
2. Present the chameleon mode as an adaptation with the same decisions and similar cost (ch-ec), no shown security advantage; state the new-opening unforgeability property as an assumption until AdM or a proof is read.
3. Use `references.bib` and `literature_matrix.csv` only; treat Round-1 files as inputs. Use the new citekeys.
4. Read AdM and Ateniese et al. 2017 via the library; read the Round-2 leads and SAGA before finalising RESEARCH_GAP G1-G3.
5. Choose one of each version pair before the report (bernstein2012 vs bernstein2011; south2025authdelegation vs south2025position; krawczyk2000 vs krawczyk1998).

## Dependencies on other agents
- a02a, a02b, a02c (inputs). 03_mathematics / crypto audit agents: the D14 property behind claim 1. 06_standard_benchmarks agent: professor point 7. Report/presentation agents: should consume `references.bib`, `literature_matrix.csv`, `novelty_analysis.md`, `RESEARCH_GAP.md`.

## Process notes
- CLAUDE.md asks that finished tasks be noted in `CONTRIBUTIONS.md`; the orchestration rules forbid editing it, so it was not updated. The team should record this literature task (not a WS-A/B/C code workstream; PRD §11).
- One stray scratch file (a list of paper-note file names) was written to `/tmp` instead of the session scratchpad and deleted immediately; it contained no project or personal data.

## Completion status
Complete for the assigned scope: all seven deliverables written, 20 cells spot-checked, bibliography re-verified against registries. Partial only where sources are inaccessible (AdM and other unread crypto papers) or unread (abstract-only rows, Round-2 leads).
