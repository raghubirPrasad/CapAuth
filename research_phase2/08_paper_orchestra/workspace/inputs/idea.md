> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Idea summary (input I, dense-variant headings; facts and pointers only)

Producer: p06-paper-workspace, 4 Dec 2026. Each bullet is one fact plus its pointer. Result numbers are not here; they are in `experimental_log.md`, each with its `claim_id` from `research_phase2/05_experiments/number_sheet.csv`. Paths are relative to the repo root; code pointers are at HEAD `83c58b1`. Status of the whole file: input for the team, not report text (DECISIONS D20).

## Problem Statement

- Object of study: per-call authorisation of tool calls made by a tool-using LLM agent, enforced by a broker before a call reaches a tool. Pointers: `docs/PRD.md` §2; `docs/SPEC.md` §2, §3.
- Threat: model output, possibly steered by injected document text, requests tool calls outside the task's scope. Pointers: `docs/SPEC.md` §2 (threat model, trust boundaries), §2.1 (threat review); `research_phase2/02_architecture/threat_model.md`.
- Who sets the root scope (professor item 5): the team-written task policy YAML, through the issuer. The model never sets a root scope; it can only request a narrower scope for a worker, checked against Eq. 4′. Pointers: `docs/SPEC.md` §4.1; `capauth/policy.py:114`; `capauth/delegate.py:13-45`; `capauth/enforcers/c4_capability.py:27-32`; `capauth/agent/runtime.py:69-84`.
- Policy realism: untested; every root policy was written by the team per task (simulated user). Pointer: `research_phase2/PROJECT_STATUS.md` §2, row "Who sets scope".
- Out of scope: preventing prompt injection itself; a formal security proof; a new cryptographic primitive. Pointer: `docs/PRD.md` §3 "Non-goals".
- Phase I formalism carried forward: Eq. 3 (broker rule) as Eq. 3′, Eq. 4 (delegation constraint) as Eq. 4′, Eq. 5 (R_unauth). Pointers: `docs/SPEC.md` §5.3, §7, §12, §18; Phase I numbering in `research_phase2/09_paper/style_reference.md` §5-§6.

## Core Hypothesis

- H1-H4, fixed before the test split was run: `docs/PRD.md` §8 (wording not copied here).
- Pre-registered H2 reading (point estimate): `git show fa3c621:capauth/eval/gates.py`, l.102 (gate G4).
- Readings chosen after the run, pending team acceptance: `research_phase2/05_experiments/statistics/statistics_report.md`, table "Rules used by this sheet"; `research_phase2/DECISIONS.md` D14.
- Verdict rows per hypothesis: `claim_id` prefixes `H1.`, `H2.`, `H3.`, `H4.` in `number_sheet.csv` (values listed in `experimental_log.md` §2).

## Proposed Methodology (Detailed Technical Approach)

- Grant: deterministic CBOR map with short keys; domain-separated hashing. Pointers: `docs/SPEC.md` §4.3, §6.1; `capauth/encoding.py`; `capauth/grant.py`.
- Request: normalised tool call, credential chain, request id, timestamp, audience and a proof of possession over the call. Pointer: `docs/SPEC.md` §4.2, §4.4.
- Broker: decision procedure D1-D11; pure `decide()`; any exception is a deny with `E_INTERNAL`. Pointers: `docs/SPEC.md` §7; `capauth/broker/decide.py`; `capauth/enforcers/base.py:51-54`; figure `decide_flow_v01`.
- Constraint language and subset relation (scope narrowing check). Pointers: `docs/SPEC.md` §5; `capauth/constraints.py`.
- Delegation modes behind one interface. Pointers: Ed25519 signature chains `docs/SPEC.md` §6.3; chameleon-hash openings `ch-ec` and `ch-dl` (adaptation of `diazsanchez2026zerotrust`, AdM construction) `docs/SPEC.md` §6.4, `capauth/chameleon/`; HMAC macaroon chains (E3 and E6 only) `docs/SPEC.md` §6.5, `capauth/chains/macaroon.py`; figure `seq_delegation_v01`.
- Tool adapter: executes only calls carrying the broker's MAC. Pointers: `docs/SPEC.md` §8; `capauth/tools/adapter_app.py`; figure `seq_call_v01`.
- Keys and secrets. Pointers: `docs/SPEC.md` §6.6; figure `key_management_v01`; simulated isolation (all keys in one process) `capauth/eval/harness.py:44-46`.
- Enforcement conditions C0-C4, including a tool-level scope-string bearer (C3) by design. Pointers: `docs/SPEC.md` §9; `capauth/policy.py:87-89`; `capauth/enforcers/c3_scoped.py`; naming decision `research_phase2/DECISIONS.md` D18.
- Evaluation: experiments E1-E7 on recorded LLM traffic replayed under every condition, plus a live run. Pointers: `docs/PRD.md` §7; `docs/SPEC.md` §11-§13; canonical run `results/20261129-1310-e6b0d11/manifest.json`.
- Equations in the report: typeset by the team from `docs/SPEC.md`; `research_phase2/03_mathematics/equation_reference.tex` is a cross-check only (DECISIONS D20).

## Expected Contribution

- Contribution list: `docs/PRD.md` §2.1 items 1-3, by reference only (not reworded here).
- Not claimed: `docs/PRD.md` §2.1, line "Not claimed".
- Framing of contribution 1 (chameleon-hash delegation): open team decision `research_phase2/DECISIONS.md` D19. Evidence pointers: `research_phase2/04_testing/security_review/crypto_findings.md` F3, F4; `claim_id` rows `H1.modes_equal`, `H4.ch-ec_same`, `H4.ch-dl_orders`.
- Relation to OAuth and RFC 8693 (professor item 6): open team decision D18; `research_phase2/PROFESSOR_FEEDBACK_MATRIX.md` item 6; `claim_id` prefixes `GAP.`, `E6.allowed.`.
