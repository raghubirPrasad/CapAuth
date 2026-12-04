> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a05-security (Round 1/2, agents 04+05: implementation trace and independent security review)

## Assigned task

1. Trace the real path from user task to evaluation logs, and the delegation path, with file:function pointers. Correct the conceptual flow where it differs.
2. Verify the scope-origin, no-widening, worker-attenuation, fail-closed and key-isolation invariants. Separate the library's maximum delegation depth from the runtime's. Map tests and list untested invariants.
3. Review replay across restarts, concurrent nonce use, revocation freshness, path canonicalisation, resource identity, the broker-adapter boundary, size limits and DoS, error handling, unknown algs, expired or revoked credentials, malformed chains, and E7.
4. Extract prior ponytail-audit findings 10-19 from the session transcript and re-check them.

## Inputs inspected / files read

- `CLAUDE.md` (given), `docs/SPEC.md` (full), `docs/PRD.md` (grep), `docs/DECISIONS.md` (items 13-24, 46-50).
- Code (full read):
  - `capauth/{encoding,constraints,grant,delegate,issuer,keys,config,policy,cli}.py`
  - `capauth/broker/{decide,app,nonce_cache,revocation}.py`
  - `capauth/chains/{ed25519,chameleon,macaroon,__init__}.py`
  - `capauth/chameleon/{base,ec,dl}.py`
  - `capauth/enforcers/*.py`
  - `capauth/tools/{registry,adapter_app}.py`, `capauth/tools/impl/*.py`
  - `capauth/agent/{runtime,functions,delegation}.py`, `capauth/agent/prompts/agent_p1.txt`
  - `capauth/eval/{harness,sandbox,record,live,replay,labeler,llm,jsonl,gates}.py`
  - `capauth/bench/{e3_delegation,e4_latency,e5_revocation}.py`
- Code (partial): `capauth/eval/gen_crafted.py` (Env, Protocol table, run_protocol, bypass_cases), `capauth/eval/gen_corpus.py` (load/write/manifest lines), `demo/playground.py` (header, `policy_from`), `.claude/launch.json`.
- Tests read: `tests/unit/test_broker.py`, `test_agent.py`, `test_tools.py`, parts of `test_constraints.py`, `test_policy.py`, `test_chains.py`, `tests/conformance/conftest.py`. Test names listed for the rest (grep).
- Results (aggregate only): `results/20261129-1310-e6b0d11/tables/e7.csv`; one manifest's keys (`kind`, `git_commit`, `problems`); a directory listing of `results/` and of one run's `tables/`. No recordings, no test-split corpus files and no per-case prompts were opened.
- Session transcript: `~/.claude/projects/...-crypto-project/db60b33e-4e17-4190-a4ae-aebb4a49be16.jsonl`. I grepped it and extracted the audit report text (lines 5248, 5266, 5272) into the scratchpad `.../scratchpad/phase2/audit_extract.txt`.

## Files written

- `research_phase2/02_architecture/system_architecture.md`
- `research_phase2/02_architecture/threat_model.md`
- `research_phase2/02_architecture/security_invariants.md`
- `research_phase2/04_testing/security_review/round1_findings.md`
- `research_phase2/11_agent_worklogs/agent_outputs/a05-security.md` (this file)
- Scratch only (session scratchpad, not the repo): `phase2/audit_extract.txt`, `phase2/a05/probe1.py` to `probe4.py`

## Commands run (all read-only for the repo)

- `git log`, `git show --stat e6b0d11`, `git diff --stat e6b0d11 HEAD`, `git status --porcelain` (only `research_phase2/` untracked)
- `cat -n` / `sed -n` / `grep -n` over `capauth/`, `tests/`, `docs/`
- `grep` plus a `python3 -I` JSON walker over the transcript JSONL
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider -W ignore` on test_broker, test_chains, test_agent, test_tools, test_constraints, test_grant, test_policy, test_encoding, test_chameleon, test_vectors and `tests/conformance`: **919 passed, 2 skipped, 27.6 s**
- `.venv/bin/python probe1.py` to `probe4.py` from the scratchpad: throwaway keys via `init_secrets(tmpdir)`, no network, no LLM, no `results/`
- No installs, no `make`, no `capauth record/live/demo`, no Ollama calls, no git writes

## Verified findings (details and evidence in round1_findings.md)

- No High finding. No path found from model output to the root grant. Root grant minted before the first chat turn (`runtime.py:36-37`; probe order `['provision', 'chat']`).
- Worker attenuation holds for scope, nbf/exp, dmax/depth, sub, aud, par, alg mixing, revoked ancestors and argument bounds. Library and broker share `delegate.chain_error`. Each property is tested by crafted protocol rows per C4 mode plus unit and property tests.
- Model-visible messages contain no key or grant bytes (probe Q5). Every key is in the one runtime process (F8, simulated isolation).
- Runtime delegation depth is 1 (`runtime.py:84`). The library allows 4 hops / 5 links (`policy.py:59`, `grant.py:8`).
- F1 Medium: replay is accepted again after a broker or adapter restart, within 30 s.
- F2: no nonce sharing across instances.
- F3: pre-auth quadratic D5 cost, 13.46 s for a 62 682-byte forged request.
- F4: the adapter decodes the body before the MAC check, with no size cap.
- F5: lexical authorisation vs symlink resolution (not reachable as built).
- F6: revocation snapshot rollback after a restart, within the staleness limit.
- F7: DECISIONS item 18 vs E5 `seq` counter.
- F9: replay and live views are always fresh.
- F11: non-canonical `eq` file paths accepted in trusted policies.
- Prior audit items 10-19: all still open, none of them security defects.

## Remaining uncertainty

- Property tests (P1-P5 at 10 000 examples) and the full 1110-test suite were not re-run this round. The claim "1110 passed, 2 skipped" is not re-verified.
- The demo path (`demo/*.py`, 2 000+ lines) was not reviewed beyond `policy_from`.
- Generated policies were not checked for non-canonical file paths (F11). Test-split policies are off-limits; the dev split was not inspected either.
- Constant-time behaviour of libsodium and `cryptography` was not checked (side channels are out of scope).
- The F3 timings are from one run on this M3 Max with other agents possibly active. The O(n^2) shape is clear; the absolute numbers are indicative.
- The audit-extraction text is the summary the earlier session produced, not each auditor's raw output.

## Recommendations (team decides; proposals only)

1. Before freeze, either add the one-line body cap (F4) and the boot-epoch rule (F1/F6), or state both limitations in the report. Any change under `capauth/broker`, `adapter_app.py` or `constraints.py` changes `src_hash` and means re-earning the gates.
2. Add tests that need no code change: provision before chat; no key bytes in model messages; a worker-sent `delegate` is refused; adapter `TOOLS` equals `registry.OPS`.
3. Report accuracy: simulated process isolation (F8); always-fresh revocation view in E1/E2 (F9); check order and the meaning of E6 reason codes (F10); runtime depth 1 vs library depth 4 (F13); E7 residual numbers (F14).
4. Decide whether F11 (canonical policy paths) belongs in policy validation.

## Dependencies on other agents

- Literature and threat-model agents: the claims in `threat_model.md` §5 ("who sets scope") and §7 should line up with the related-work positioning (OAuth / RFC 8693 / macaroons).
- Experiments and statistics agents: F9, F13 and F14 affect how E1, E2, E6 and E7 are described. The E7 numbers quoted come from `results/20261129-1310-e6b0d11/tables/e7.csv`; that agent should confirm which run is the v1.0 run of record (this run vs `20261128-1232-5646b36`).
- Release / testing agents: the untested-invariant list in `security_invariants.md` and the prior audit status table.

## Completion status

Complete for round 1. All four assigned files and this worklog are written. No repo file outside `research_phase2/` was touched.
