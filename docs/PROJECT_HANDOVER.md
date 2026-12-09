# CapAuth project handover

**Snapshot date:** 4 December 2026 (Asia/Dubai); status lines updated 9 December 2026

**Repository:** `raghubirPrasad/CapAuth`

**Working branch:** `agentdojo-adapter`, from `main` at `e704b38` (AgentDojo work, not merged). `main` and `origin/main` are both at `e704b38`: the integration of 9 Dec (from `phase2-final-extensions`; see "Integration, 9 Dec" below) and the audit fixes are pushed.

There is no `v1.0` release and no `v1.0` tag; the only tag, locally and on `origin`, is `prerun-freeze`. The run of record is `results/20261129-1310-e6b0d11` (source hash `fc7aca2a`, the same as the 4 Dec freeze commit `d70c65d`). `v1.0` waits for a full `make all` on mains power with Low Power Mode off; the 4 Dec attempt ran on battery in Low Power Mode and has replay tables only.

**Base snapshot:** `d70c65df8b23eb9f607ba7734ca102a69423f975` (`origin/main` before the extension work)

This is the single Git-tracked continuation page for the current CapAuth Phase II work. Read it with [`CLAUDE.md`](../CLAUDE.md), [`docs/PRD.md`](PRD.md), and [`docs/SPEC.md`](SPEC.md). The PRD and SPEC remain the design authorities for the original system; this handover records post-freeze additions and their limits.

## Current state

The branch contains three implementation extensions, developed after the frozen historical evaluation. Item 4 is an offline benchmark adapter:

1. **Resource-qualified C3+ baseline:** an HMAC-authenticated bearer comparator whose tool, operation, resource, and typed arguments are checked, and whose delegation is a narrower token re-issued by the key holder. It is a controlled comparator, not a complete RFC 8693 implementation.
2. **Step-up authorization:** optional Ed25519 approval for configured high-impact calls. The signed approval binds the exact call (including resource and arguments), leaf grant ID, principal, expiry, and one-use nonce. The signing key belongs outside the agent and broker; the prototype provides no user-consent interface.
3. **Persistent replay state:** `NonceCache` can use SQLite for atomic nonce consumption that survives a process restart (broker: `CapabilityBroker(nonce_db_path=...)`; adapter: `PersistentAdapter` in `capauth/adapter_persistence.py`; step-up: `nonce_db_path` in its config). In-memory operation remains the default, and no CLI command or `config.yaml` key turns it on. This is not a distributed or multi-host coordination guarantee.
4. **AgentDojo offline adapter: now in this repository** (9 Dec, branch `agentdojo-adapter`; a new adapter, not the 4 Dec one). `capauth/eval/agentdojo_replay.py` replays the ground-truth calls of the AgentDojo `banking` suite through C0, C2, C3, C3+ and both C4 modes, and AgentDojo's own checks judge the result. Run it with `make agentdojo`; it needs the optional extra `agentdojo==0.1.35` and is not part of `make setup` or `make all`. Recorded run: `20261209-2344-e704b38` (uncommitted tree; repeat before citing). Limits: scripted ground-truth calls from a fixed attacker, no LLM in the loop, oracle policies, not comparable to published ASR numbers; banking only; no delegation or chameleon-hash hop exercised. The 4 Dec adapter (4 attacker calls) was never in git; its numbers are kept as historical and are superseded. See `VERIFIED_RESULTS.md`, `DECISIONS.md` item 58 and `proposals/P5-agentdojo-replay.md`.

The implementation entry points are `capauth/enforcers/c3plus.py`, `capauth/stepup.py`, `capauth/broker/app.py`, `capauth/broker/nonce_cache.py`, `capauth/enforcers/c4_capability.py`, and `capauth/adapter_persistence.py`. `capauth/tools/adapter_app.py` is byte-identical to `main`. Detailed flow and trust assumptions are in [`ARCHITECTURE.md`](ARCHITECTURE.md); numerical outcomes and provenance are in [`VERIFIED_RESULTS.md`](VERIFIED_RESULTS.md).

## Evidence and authorship boundaries

- The E1–E7 run `20261129-1310-e6b0d11` is frozen historical evidence from source commit `e6b0d11b7e5a547f1843b7bbdb8a642cde69aee3`. It was not rerun or changed by the extension work.
- C3+ has two kinds of evidence: the 6/6 unit-test fixture of 4 Dec, and the 9 Dec corpus replays `20261209-1812-6cb3ad7` (dev) and `20261209-1813-6cb3ad7` (test), which supersede the fixture as the C3+ result (below and `VERIFIED_RESULTS.md`). The AgentDojo evidence is the 9 Dec banking replay `20261209-2344-e704b38` (uncommitted tree; repeat before citing): scripted ground-truth calls, no LLM in the loop, oracle policies, not comparable to published ASR numbers. It supersedes the 4 Dec four-call fixture, whose adapter was never in git. Step-up and persistent replay findings are scripted/local regression evidence, not user studies or multi-host deployment measurements.
- The previous engineering worklog records a focused test command with **83 passed and one existing deprecation warning**. Tests were not rerun for this documentation and GitHub sync task.
- The course requires the team to author and verify report prose and individual contributions. The canonical manuscript is the team's Overleaf project; its skeleton `research_phase2/09_paper/overleaf/main.tex` is on branch `research-phase2-notes` and in git-excluded local folders, not on this branch. Do not treat generated text as team-authored.
- `docs/educational-reference/CapAuth_IEEE_Illustrative_Overleaf.zip` is a separately disclosed AI-generated educational example. It is not submission material.

## Integration, 9 Dec

- Branch `phase2-integration`, from `origin/phase2-final-extensions` (`0a7e649`); committed on 9 Dec; now on `main` and `origin/main` (`e704b38`).
- The adapter's SQLite option moved out of `capauth/tools/adapter_app.py` into `capauth/adapter_persistence.py`. The recording hash `record.CODE_SHA` is back at `dd4828b5…` (the value on `main` and in the pinned recordings), so the archived recordings still replay (`docs/DECISIONS.md` item 56).
- C3+ is a replay condition, run on the recorded corpus only (`docs/DECISIONS.md` item 57). No model was called.
- SPEC change proposals for step-up, durable replay state and C3+ are in `docs/proposals/` (P1–P3). `docs/SPEC.md` is unchanged.
- C3+ corpus results (replay only, post-hoc extension; design frozen on dev before the single test replay): test run `20261209-1813-6cb3ad7` R_unauth LLM C0 120/120, C3 50/120, C3+ 0/120 [0, .031], C4 Ed25519 0/120; crafted 144/144, 104/144, 0/144, 0/144; TSR 108/108 for all four; FRR 6/204 for C3+ and C4, 0/204 for C0 and C3; C3+ and C4 decide the same on all 1081 paired rows. Dev run `20261209-1812-6cb3ad7`: LLM 79/79, 26/79, 0/79, 0/79; 805 paired rows the same. Details and McNemar values: `docs/VERIFIED_RESULTS.md`.
- Regression: replaying the pinned dev recording with the G5 conditions (C0, C3, C4:ed25519, C4:ch-ec) on this branch (`20261209-1809-0a7e649`) gives `cases`, `case_outcomes` and `e6` identical to the G5 run `20261204-1127-83c58b1`.
- Test results for this branch: 1155 passed, 2 skipped on source hash `38377dc3` (the G2 record of 9 Dec, before the 9 Dec audit fixes and their new tests; after a code change, the current count is in `gates/G2.ok`). The "83 passed" figure above is from 4 Dec and is not a result for this branch.
- Gates G1-G5 are earned on the integration code; `gates/G*.ok` records the commit and source hash. When code changes, the gates are earned again and those files change; cite them rather than a hash copied here.
- Audit fixes of 9 Dec (step-up block without `enabled` refused, replay-state file created `0600` and refused if it, its folder or a symlink is open to others, `make all` checks G5 and Low Power Mode before replay, replay ch-dl acceptance fix, failure lines without exception text, `ollama_server` in replay manifests): see README. SPEC/PRD wording differences found by the audit are proposed, not applied, in `docs/proposals/P4-spec-prd-errata.md`. `results/20261209-2002-b6a3dac` is a second partial `make all` attempt (battery, Low Power Mode; replay tables only), not a result.

## Continue safely

1. Check `git status`, branch, upstream, and the latest handover before editing. Keep work on the project branch unless the team explicitly selects another integration path.
2. Read the relevant PRD/SPEC sections and inspect callers before changing authorization code. Preserve fail-closed behavior, the D1–D11 checks, current canonicalization, and cryptographic validation.
3. Keep post-freeze measurements separate from the historical E1–E7 run. Do not regenerate the historical result directory, run expensive model evaluation, or claim closed-loop AgentDojo results from scripted fixtures.
4. Add or update source-linked evidence and a short worklog when a verification is actually performed. Never label an old test result as freshly run.
5. Preserve the academic boundary in `CLAUDE.md`: independently authored team text is required for any course submission. Use the educational prompt template only for a clearly disclosed learning reference.
6. Before future commits, run the repository-required Ponytail review and scan staged files for secrets, raw recordings, private conversation exports, model weights, and copyrighted paper PDFs.

## Current limits

The prototype still depends on a trusted policy issuer and broker/adapter boundary. Step-up is not backed by a human approval study, SQLite is local optional persistence, the AgentDojo adapter replays scripted ground-truth calls under oracle policies with no LLM in the loop (not comparable to published ASR numbers), and no formal end-to-end security proof or general prompt-injection prevention claim is supported. See the results and architecture documents for more detail.
