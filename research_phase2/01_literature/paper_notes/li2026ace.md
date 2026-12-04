> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# li2026ace: ACE, Abstract-Concrete-Execute (arXiv 2504.20984, NDSS 2026)

| Field | Value | Evidence |
|---|---|---|
| Authors | Evan Li, Tushin Mallick, Evan Rose, William Robertson, Alina Oprea, Cristina Nita-Rotaru | arXiv abs |
| Venue | **NDSS 2026** | arXiv journal-ref; NDSS paper page title; PDF p.1 footnote "full version of the paper accepted for publication at NDSS 2026" |
| Versions | v1 29 Apr 2025; v2 7 May 2025; v3 10 Sep 2025 | arXiv abs |
| File | `papers/2026_Li_ACE.pdf` (arXiv v3, 24 pp., sha256 5c471a8a…24de) | this agent |
| Code | github.com/escottrose01/ace-llm | PDF p.2 |
| Depth of reading | abstract, contributions, threat model; architecture and tables not transcribed | |

## Threat model (§II p.3)
Attacker controls one or more apps on the user's device, including their execution, schema, name and description; can cause indirect prompt injection via outputs.

## Mechanism
Planning split: an abstract plan from trusted information only, then mapping to concrete installed apps; static analysis of the structured plan against user-specified information-flow constraints; at execution, data and capability barriers between apps and conformance to the abstract plan (abstract; §IV p.6-10).

## Crypto / delegation / PoP / revocation
None found in the parts read (capability "barriers" are isolation, not tokens).

## Evaluation
Blocks all attacks from InjecAgent and Agent Security Bench plus the paper's new attacks; utility above 80% on the LangChain Tool Usage suite (§I contributions p.2). Shows new attacks against IsolateGPT (abstract; §III p.4-6).

## Relationship to CapAuth
Plan-level information-flow enforcement; complementary to per-call credentials. Its attacks on IsolateGPT are a reminder that isolation designs need independent evaluation. Uses InjecAgent, which supports the professor's benchmark suggestion.
