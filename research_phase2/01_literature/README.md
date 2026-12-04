> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# 01_literature: how this folder is organized

Round 1 (agents a02a standards/capability tokens, a02b LLM-agent security and benchmarks, a02c chameleon hashes and Phase I corpus) wrote the per-area inputs. Round 2 (agent r01-literature-merge, 4 Dec 2026) merged them into the files marked **merged** below. Repo HEAD at the time: 83c58b1.

## Files

| Path | Written by | What it is | Status |
|---|---|---|---|
| `references.bib` | r01 | Single BibTeX file, 70 entries, deduplicated, one citekey rule | **merged; use this** |
| `literature_matrix.csv` | r01 | 48 sources + 1 CapAuth reference row, 20 columns; first two columns `S. No.`, `Reference and Paper Title` | **merged; use this** |
| `citation_verification.csv` | r01 | One row per bib entry: verified fields, sources checked, read depth, archived file, sha256, issues | **merged** |
| `source_manifest.csv` | r01 | Every file in `papers/`: format, bytes, sha256, source URL, access date, citekey, version/commit | **merged** |
| `novelty_analysis.md` | r01 | What CapAuth reuses, integrates, measures, possibly adapts, and must not claim (within PRD §2.1) | **merged** |
| `../RESEARCH_GAP.md` | r01 | Gap derived from the matrix, row by row | **merged** |
| `refs_standards.bib`, `refs_agents.bib`, `refs_crypto.bib` | a02a, a02b, a02c | Round-1 bib files (25 + 27 + 14 entries) | input; superseded by `references.bib` |
| `matrix_standards.csv`, `matrix_agents.csv`, `matrix_crypto.csv` | a02a, a02b, a02c | Round-1 matrices (17 + 26 + 13 rows, 17 identical columns) | input; superseded by `literature_matrix.csv` |
| `closest_work_agents.md` | a02b | Point-by-point CapAuth vs AgentCap v2, CaMeL v2, Progent v3, AAT draft -02 (facts K1-K20 with code pointers) | input; still the detailed comparison |
| `chameleon_equations_from_sources.md` | a02c | KR / [1] / DNSSEC / SPEC §6.4 / code equation comparison, differences D1-D17 | input; still authoritative for equations |
| `phase1_reference_classification.md` | a02c | Phase I refs r1-r8 and papers/01-03 reclassified (direct / supporting / contextual / out of scope) | input |
| `paper_notes/` | a02a, a02b, a02c | 42 files: 40 notes named `<citekey>.md` + `agent_defenses_abstract_only.md` (RTBAS, Design Patterns, AgentSpec, PFI, AgentArmor) + `ietf_agent_drafts_2026.md` (asor, li, mcguinness, chen, wimse-aims) | input |
| `papers/` | a02a, a02b, a02c | 38 archived sources: 18 PDF, 10 RFC/draft `.txt`, 10 spec `.md` | input; hashes in `source_manifest.csv` |

Notes without their own file: `south2025position` (see `south2025authdelegation.md`), `bernstein2011ed25519ches` (see `bernstein2012ed25519.md`), `krawczyk1998chameleonhashing` (see `krawczyk2000chameleon.md`), UCAN sub-documents (see `ucan2026spec.md`), SPIFFE sub-documents (see `spiffe2026.md`), `chen2009kefdl` (see `chen2004keyexposure.md`), `ateniese2004idchameleon`, `ateniese2005sanitizable`, `klonowski2006extsanitizable`, `mukta2023vctp` (matrix row only), and the four Round-2 leads (bib only).

## Counts

| Item | Count | How counted |
|---|---|---|
| Bib entries | 70 | 66 from Round 1 (no duplicate keys or duplicate works across the three files) + 4 Round-2 leads |
| Bib by section | standards 12, capability/agent delegation 17, agent defenses 13 + 4 leads, chameleon/trapdoor 14, benchmarks 2, foundations/primitives 8 | section headers in `references.bib` |
| Full text read (`citation_verification.csv`) | yes 32, partial 10, no 28 | "no" = abstract, metadata or registry page only |
| Archived copy | 37 entries in `papers/` (38 files; AgentCap v1 and v2), 2 in the Phase I folder ([1], DNSSEC manuscript), 31 none | `pdf_saved_path` column |
| Matrix rows | 48 sources + 1 reference row | standards 8, capability systems 12, agent defenses 13, chameleon/trapdoor 13, benchmarks 2 |
| Matrix read depth | full 21, partial 9, abstract only 15, metadata only 3 | `Read depth` column |
| Paper notes | 42 files | `ls paper_notes` |

## Conventions

- Citekey rule: `<first-author surname><year><keyword>`, lowercase ASCII; RFCs `rfcNNNN`; author-less project specs `<project><year of last commit><keyword>`. Renames in the merge: `south2025authdelegation_arxiv` -> `south2025authdelegation`, `south2025authdelegation_icml` -> `south2025position`, `ietfwimse2026aims` -> `kasselman2026aims`. The Round-1 files still use the old keys.
- `papers/` file names: `YYYY_FirstAuthor_ShortTitle.ext`; YYYY = venue year where a venue was verified, else arXiv v1 year; GitHub specs use the year of the last commit and the project or editor name.
- Matrix status labels (columns "Holder key binding" to "Revocation"): `Yes`, `Partial`, `No`, `Not specified` (source silent or leaves it to other specs), `Discussed` (no mechanism), `N/A`, `UNVERIFIED`; the Round-1 text and its evidence follow the colon. "Who sets the scope" uses `Fixed deployment policy`, `Fixed per-task policy`, `User/resource owner`, `User consent + issuer/AS policy`, `Issuer/AS policy`, `LLM-generated`, `Learned retriever (ML)`, `Mixed`, `N/A`. "Prompt-injection role" uses `Effect limiting (authorization at tool boundary)`, `Flow control / isolation`, `Detection`, `N/A`. The labels are a relabelling of Round-1 cells, not new judgements, except the new column "Delegation authenticator (hop crypto)", which r01 filled from the mechanism/key-binding cells and the spec lines cited in it (Biscuit spec L180, L817-831; UCAN main L521).
- Not in the matrix (cited as foundations or primitives, not compared as mechanisms): `rfc8032`, `bernstein2012ed25519`, `bernstein2011ed25519ches`, `rfc8949`, `dennis1966programming`, `saltzer1975protection`, `hardy1988confused`, `miller2003capability`; also `chen2026agentauthzusecases` (use-case document) and the four Round-2 leads (abstract only).
- Phase I refs r2-r8 are not in `references.bib`. If the team keeps any (only r5 is "Supporting" in `phase1_reference_classification.md` §1), take the entries from `phase 1 data/report/Cryptographic_Authorization_Phase_I_Report.tex` l.311-325 (a02c: all eight match Crossref).

## Spot checks of matrix cells (r01, against the archived sources)

Text extracted by r01 with pypdf into its scratchpad; page = PDF page index.

| # | Row (S. No.) | Column | Cell claim | Source location found | Result |
|---|---|---|---|---|---|
| 1 | 12 AgentCap | Offline attenuation | action and resource preserved; depth strictly decreases | v2 §3.1 p.3: "a′ = a, r′ = r, b′ ≤ b, e′ ≤ e, d′ < d" | confirmed |
| 2 | 12 AgentCap | Evaluation | GPT-4o AgentDojo ASR 45.63% -> 5.09% | v2 §4.3 p.7 | confirmed (matrix evidence says §4.1-4.3 p.6-7) |
| 3 | 12 AgentCap | Per-request PoP | no PoP/nonce in text | grep of v2 for nonce, replay, possession: no hits | confirmed (absence) |
| 4 | 22 Progent | Evaluation | AgentDojo 39.9% -> 1.0%; ASB 70.3% -> 3.9% | p.2 (intro) and §8.1 p.8 | confirmed |
| 5 | 22 Progent | Who sets the scope | LLM-generated from the user query | p.1 abstract; §5 p.7 | confirmed |
| 6 | 21 CaMeL | Evaluation | o3 High utility 77.3% vs 84.5% native | table p.33 | confirmed |
| 7 | 21 CaMeL | Main limitations | token overhead about 2.8x | p.18 ("2.82x more input") | confirmed |
| 8 | 9 Macaroons | Enforcement point | only the minting target can verify | §IV-D p.9 | confirmed |
| 9 | 18 CAPMAS | Per-request PoP | No; acknowledged, sidecar/asymmetric chains proposed | §8 p.9 (impersonation, silent forwarding, sidecar proxy) | confirmed |
| 10 | 18 CAPMAS | Evaluation | 30x faster delegation vs RFC 8693 and signed-nested | p.1, p.9 | confirmed |
| 11 | 19 DelegateGuard | Evaluation | leakage 0.844 -> 0.20 (90 runs) | §5.5 p.11 (38/45 vs 9/45) | number confirmed, section pointer corrected (Round-1 evidence said §5.4). p.14 gives 0.73 -> 0.20 for the separate 450-execution topology study; do not mix the two. r01 also found §5.6 Table 1 p.12 (five treatments on the same within-authority attacks), added to the cell; it matters for PRD §2.1 claims 2-3 (see `novelty_analysis.md` §4) |
| 12 | 48 InjecAgent | Evaluation | 1,054 cases (17 user x 62 attacker tools); ReAct GPT-4 base 23.6% | p.1; Table 3 p.5 ("Total", base setting) | confirmed |
| 13 | 47 AgentDojo | Evaluation | 97 tasks, 629 security cases, 70 tools | p.1, p.6, p.7 | confirmed |
| 14 | 13 AAT draft | Revocation | none defined | §9.8 L2973-2993 ("This document defines no revocation mechanism") | confirmed |
| 15 | 4 RFC 8693 | Offline attenuation | nested act informational only | §4.1, L725 | confirmed |
| 16 | 6 RFC 9449 | Argument constraints | body and headers not covered | §11.7 Request Integrity, L1450-1458 | confirmed |
| 17 | 34 [1] | Evaluation | 2048-bit collision 17,453 µs; coll. verify 3126 µs (1 core); 274.64 flows/s | Table 5 p.12; Table 6 p.13; Table 7 p.13 | confirmed |
| 18 | 10 Biscuit | Holder key binding | bearer; token carries nextSecret | spec L1, L5, L730, L811 | confirmed |
| 19 | 11 UCAN | Argument constraints | all policies in the chain must pass | Invocation spec L302 | confirmed |
| 20 | R CapAuth | Argument constraints | any, eq, in, range, prefix, maxlen | `capauth/constraints.py:1-41` (`check_constraint`) | confirmed |

No cell content failed a spot check; one evidence pointer was corrected (row 19). Bibliographic re-checks by r01 (Crossref for 30 DOIs, arXiv API for 20 ids, datatracker API for 7 drafts, PMLR/NeurIPS pages for 3 entries, ePrint abstract pages for 6) are recorded per entry in `citation_verification.csv`.

## Open items (see also `../RESEARCH_GAP.md` §6)

1. AdM (`ateniese2004keyexposure`) full text is unread: the construction's location, theorem and proof model are UNVERIFIED. Highest priority for the report's security section (a02c §6 of `chameleon_equations_from_sources.md`).
2. Abstract-only rows (15) and metadata-only rows (3) carry weaker evidence; do not cite their mechanisms in detail.
3. Round-2 leads (MiniScope, Agentic JWT, ScopeGate/"Capability Gates Are Not Authorization", ClawGuard) are in the bib but unread; SAGA (NDSS 2026) not checked at all.
4. DNSSEC paper final IEEE pagination, Miller et al. report number, ACE camera-ready pages: unverified.
