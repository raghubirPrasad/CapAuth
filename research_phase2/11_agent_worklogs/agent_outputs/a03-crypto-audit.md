> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: a03-crypto-audit (Round 1/2, 4 Dec 2026)

## Assigned task

- Read-only audit of CapAuth's cryptographic architecture against SPEC §6 (encoding, root grants, Ed25519, chameleon `ch-ec`/`ch-dl`, macaroon, keys), §7 (broker D1–D11, nonce cache, revocation) and §8 (broker→adapter MAC).
- Compare the holder proof (PoP) with RFC 9449 DPoP.
- Run the targeted tests and scratch checks; edit no code.
- Write:
  - `research_phase2/02_architecture/cryptographic_design.md`;
  - `research_phase2/04_testing/security_review/crypto_findings.md`;
  - this worklog.

## Inputs inspected

- Repo HEAD `83c58b1`, branch `main`.
- `docs/SPEC.md` §1–§8, §15–§19; `docs/PRD.md` §2.1; `docs/DECISIONS.md` (all); `CLAUDE.md` (from context).
- Library versions on this machine:
  - libsodium 1.0.22 (`/opt/homebrew/opt/libsodium`);
  - OpenSSL 4.0.3 (`cryptography` 50.0.2);
  - PyNaCl 1.6.2;
  - cbor2 6.3.0;
  - Python 3.12.13 (`.venv`).
- Aggregate results only: `results/20261129-1310-e6b0d11/tables/e3.csv`, `results/20261129-1310-e6b0d11/manifest.json` (env keys).
- External or literature sources:
  - [1] PDF `phase 1 data/New reports/Zero-trust token authorization with trapdoor hashes for scalable distributed firewalls.pdf` (sha256 `73a210db58f93092ffa8bc375cbcb9630a938f70fa930c7e74066dd56162a7fc`), text extracted to scratch, pages 5 and 14 read.
  - RFC 9449 local copy `research_phase2/01_literature/papers/2023_Fett_DPoP_RFC9449.txt` (sha256 `3842c58e1f6043389416023b9bb8d765048266024982fbbd90640e05943f4e13`), from the literature agent; §4.2, §4.3, §6, §6.1, §11.1–§11.11 read.
  - Web: IACR ePrint 2004/243 abstract page (AdM title, authors and DL scheme confirmed); `https://eprint.iacr.org/2004/243.pdf` returned **HTTP 403** (inaccessible).
  - A web search surfaced the Springer record (LNCS 3352 / SCN 2004); not opened.

## Files read

- Crypto, broker and adapter code:
  - `capauth/encoding.py`;
  - `capauth/chameleon/{base,ec,dl}.py`;
  - `capauth/chains/{__init__,ed25519,chameleon,macaroon}.py`;
  - `capauth/keys.py`, `capauth/issuer.py`, `capauth/delegate.py`, `capauth/grant.py`;
  - `capauth/broker/{decide,app,nonce_cache,revocation}.py`;
  - `capauth/tools/{adapter_app,registry}.py`, `capauth/tools/impl/files.py`.
- Enforcers, agent and harness:
  - `capauth/enforcers/{base,c4_capability}.py`;
  - `capauth/agent/{delegation,runtime}.py`;
  - `capauth/eval/harness.py`;
  - parts of `capauth/eval/gen_crafted.py` (`identifiers`, `PROTOCOL`, `bypass_cases`), `capauth/eval/gates.py` (`_bypass`) and `capauth/bench/e5_revocation.py` (`IssuerService`).
- Tests:
  - `tests/unit/{test_chameleon,test_chains,test_vectors,test_encoding,test_broker,test_tools}.py`;
  - `tests/property/test_decisions.py`;
  - `tests/vectors/make_vectors.py`.
- Config and build: `pyproject.toml` (pins, pytest config), `Makefile` (PyNaCl build lines), `config.yaml` (lines 1–18), `.gitignore`.
- No test-split corpus files or recordings were opened.
- `secrets/` was listed (permissions only); no key bytes were read.

## Files written

- `research_phase2/02_architecture/cryptographic_design.md`
- `research_phase2/04_testing/security_review/crypto_findings.md`
- `research_phase2/11_agent_worklogs/agent_outputs/a03-crypto-audit.md` (this file)
- Scratch only, outside the repo: `<scratchpad>/phase2/a03/`:
  - `checks.py` and `checks.out`;
  - `property.log`;
  - `pdf/p1_pageNN.txt`;
  - throwaway `secrets/` and sandbox under a temp dir.
- Side effect: the property-test run may have updated Hypothesis's example database in `.hypothesis/`. That directory already existed (dated 25 Nov) and is gitignored (`.gitignore:20`). `git status` shows no other change apart from `research_phase2/`.

## Commands run (no LLM, no installs, no repo edits)

- `git log`, `ls`, `wc`, `grep`, `sed`, `cat -n` over the files above.
- `.venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_chameleon.py tests/unit/test_chains.py tests/unit/test_vectors.py tests/unit/test_encoding.py tests/unit/test_grant.py tests/unit/test_broker.py tests/unit/test_tools.py tests/conformance` → **622 passed, 2 skipped, 47.8 s**.
- `.venv/bin/python -m pytest -q -p no:cacheprovider tests/property/test_decisions.py tests/property/test_subset.py` (default N = 10 000) → **71 passed, 294 s**.
- `.venv/bin/python -m pytest -q -rs tests/unit/test_chains.py` → 83 passed, 2 skipped. Skip reason: "macaroon links before the leaf carry an empty auth" (`test_chains.py:60`).
- `.venv/bin/python <scratch>/checks.py <scratch>`:
  - Ed25519 strictness;
  - torsion points;
  - opening malleability;
  - cross-group decode;
  - restart replay (broker, adapter);
  - clock step-back;
  - revocation `seq` reset;
  - macaroon extension with `sk=None`.
- Inline Python:
  - request sizes from `tests/vectors/*.json`;
  - domain-tag prefix-freeness;
  - libsodium version via ctypes, OpenSSL version.
- `/opt/anaconda3/bin/python` (pypdf) to extract the text of [1] into the scratch dir.
- `awk` over `results/20261129-1310-e6b0d11/tables/e3.csv` for medians.

## Verified findings (details and evidence in crypto_findings.md)

- **Construction.** Code matches SPEC §6.4 equation by equation:
  - `chameleon/base.py:16-58`;
  - `chains/chameleon.py:14-31`;
  - cross-checked by an independent implementation: `tests/vectors/make_vectors.py` and `tests/unit/test_vectors.py:18-68`.
- **[1] alignment.** [1] §3.2.1 (PDF p.5) has the same AdM algebra; its ref. [36] is AdM (PDF p.14).
- **Key validation.**
  - ch-ec rejects identity, small-order and mixed-order points (session check: orders 2, 4, 8). An import guard refuses weak libsodium (`ec.py:37-39`).
  - ch-dl checks range and subgroup (`dl.py:40-42`).
  - Ed25519 agent keys get the same point check, which is load-bearing because `cryptography` accepts the identity-key universal signature (session check) (F9).
- **Randomness.** `secrets` is used for every scalar and id. The fixed-k helper is reachable only from tests. k reuse would expose `x` (F4).
- **Fail-closed paths.** `enforcers/base.py:49-56`, `broker/app.py:49-53`, `decide.py:30-33`.
- **Revocation snapshots.** Signed, monotonic and freshness-checked (F19).
- **Adapter MAC.** Correct; uses `compare_digest` (`adapter_app.py:24-60`).
- **Replay protection is per process lifetime.** A restart re-admits captures within the skew window (F1, session-verified).
- **SPEC/code disagreements** to report: F6 a–d. The code is the safer side in each case.
- **DPoP comparison table:** `cryptographic_design.md` §6.

## Remaining uncertainty

- The AdM theorem and model (ROM or other assumptions), and whether its DL argument covers the non-injective `F(z) = z mod q`, are **UNVERIFIED**: the ePrint PDF returned 403.
- The ch-ec security argument is informal by SPEC design.
- The MODP-2048 vs edwards25519 security-level figures (112 vs 128 bits) come from memory of NIST SP 800-57 Part 1 and are **UNVERIFIED** in this session (F15).
- I did not audit `constraints.py` and `ScopeMatch` / `⊑` beyond seeing that P1, P2 and P4 pass. Constraint soundness is another agent's area.
- I did not run the full suite (1110 tests), only the crypto-relevant files listed above.
- The OpenSSL Ed25519 behaviour was observed empirically. I did not read OpenSSL source.

## Recommendations (smallest first)

1. Report wording, no code:
   - F3: chameleon framing and the informal security claim;
   - F4: nonce-freshness dependency;
   - F5: macaroon non-guarantees for E6;
   - F8: PoP is possession, not intent; who sets scope;
   - F10: simulated isolation;
   - F14 and F15: no constant-time claim; unequal security levels.
2. Send the F6 SPEC wording proposals (a–d) to the team. Do not edit the SPEC unasked.
3. F1: either state "replay protection per broker/adapter lifetime" in the report, or add a startup quarantine (`ts ≤ t_start + skew` denied) in the app layer with one test. Given tomorrow's freeze, wording alone is enough.
4. Post-freeze optional: F2 monotonic HTTP clocks; F7 `seq` from `time_ns`; F11 adapter id in the MAC; F12 `valid_pk` at mint; F18 tests.

## Dependencies on other agents

- **Literature agent:**
  - obtain the AdM paper (ePrint 2004/243 or Springer LNCS 3352, pp. 165–179) to confirm the theorem and model behind F3 and F4;
  - confirm the NIST SP 800-57 security-level table for F15.
- **Threat-model and architecture agents** (`02_architecture/threat_model.md`, `system_architecture.md` exist; not read by me): align with F1, F8 and F10.
- **Experiments and E6 agent:** use F5 to interpret the macaroon rows.

## Completion status

- Complete for the assigned scope.
- No code, SPEC, PRD, config, gates or results were modified.
- No LLM calls were made, and no test-split content was read.
