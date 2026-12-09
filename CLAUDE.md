# CLAUDE.md: CapAuth (Cryptography course project, Phase II)

<!-- If the team keeps a standard base CLAUDE.md (general behaviour rules), paste it above this line. The sections below are project-specific. -->

CapAuth is a capability broker for tool-using LLM agents. An issuer signs short-lived grants; a broker checks each tool call against Eq. 3′ before the call can reach a tool; and agents delegate through either Ed25519 signature chains or chameleon-hash openings (the adaptation of [1]).

- `docs/PRD.md` says what to build and why. Read it first.
- `docs/SPEC.md` says how to build it. It is the source of truth for every format, check, reason code and test. When this file and the SPEC disagree, the SPEC wins. Report the disagreement.

---

## Step 0: install and turn on ponytail before writing any code

This repo uses the **ponytail** skill (https://github.com/DietrichGebert/ponytail, MIT). It makes the agent write the least new code a task needs, reuse the standard library and existing code, and end each reply with what it skipped or did not check.

At the start of every session, before you write or edit any code:

1. **Check that ponytail is active.** You can tell because its skills and commands are available: `/ponytail`, `/ponytail-review`, `/ponytail-audit`, `/ponytail-debt`, `/ponytail-help`.
2. **If it is not active, stop and ask the user to install it.** You cannot run `/plugin` commands yourself. Ask the user to type these in Claude Code as two separate prompts:
   ```
   /plugin marketplace add DietrichGebert/ponytail
   ```
   ```
   /plugin install ponytail@ponytail
   ```
   Then `/reload-plugins` (or restart Claude Code). From a terminal, `claude plugin install ponytail@ponytail` also works once the marketplace is added.

   The repo's `.claude/settings.json` already registers the ponytail marketplace and enables the plugin. Even so, some Claude Code versions do not prompt to install it. Do not assume it is loaded; check.
3. **Do not write or edit code until ponytail is confirmed active.** Reading files, planning and answering questions are fine before that.
4. **Use the default level (`full`).** Do not switch to `ultra`.

### How ponytail and the SPEC fit together

Ponytail decides **how much** code to write. The SPEC decides **what** has to exist. Ponytail never removes a requirement.

- Every P0 requirement in PRD §6, every broker check D1–D11 (SPEC §7) and every test in SPEC §16 is mandatory. "Smaller" means a simpler implementation of the same requirement, not leaving it out.
- These areas are security code, where nothing is cut and no `shortcut:` comment is allowed:
  - `capauth/chameleon/`;
  - `capauth/chains/`;
  - `capauth/broker/`;
  - `capauth/encoding.py`;
  - `capauth/constraints.py`;
  - `capauth/tools/adapter_app.py`;
  - `capauth/eval/labeler.py`.

  Ponytail's own rules already say that trust-boundary validation and security are never cut.
- Elsewhere, `shortcut:` comments are fine. Each one says what was deferred and when to revisit it. Run `/ponytail-debt` before the code freeze (5 Dec) and list what is left in `README.md`.
- Before every commit, run `/ponytail-review` on the diff and fix what it finds. Before the `v1.0` tag, run `/ponytail-audit` once across the repo.

---

## Build order

Follow the milestones in PRD §10 and the stage gates in PRD §10.1 and SPEC §12, in order:

| Gate | What it checks |
|---|---|
| G1 | Signatures, serialization and test vectors |
| G2 | The conformance suite |
| G3 | The permissive-grant sanity check and the bypass test |
| G4 | Benign utility on the dev split |
| G5 | Dev-split injection runs |

Do not start the next stage until the current gate's `gates/G<n>.ok` exists. Do not write timing or benchmark code paths ahead of G5.

For crypto, write the test first:

- the test vectors in `tests/vectors/`;
- then the AdM correctness and tamper tests (SPEC §16);
- then the implementation.

`ch-ec`, `ch-dl` and Ed25519 must make the same decisions; property test P3 checks this.

## Rules (from SPEC §17)

- **Pure `decide()`.** Keep `capauth/broker/decide.py` pure: no I/O, an injected clock, injected stores. The app layer does the I/O.
- **Fail closed.** Any exception is a deny with `E_INTERNAL`. No code path allows a call because of an error, a missing revocation view (`E_REVOCATION_STALE`) or an unknown algorithm (`E_ALG`).
- **Library crypto only, with one exception.** Use libraries for Ed25519 (`cryptography`), HMAC and hashing (`hmac`, `hashlib`), and edwards25519 group operations (`nacl.bindings`). The only hand-written crypto is the AdM chameleon hash in `capauth/chameleon/`, implemented exactly as SPEC §6.4 writes it, with hash-derived anchors. Sample scalars with `secrets`, never `random`.
- **Comparisons.** Compare MACs and signatures only through library verify functions or `hmac.compare_digest`.
- **Logging.** Never log prompts, document text, argument values, keys or full grants. Log reason codes and the first 8 hex characters of grant ids.
- **Labeler independence.** The reference labeler (`capauth/eval/labeler.py`) must not import anything from `capauth.constraints` or `capauth.broker`.
- **Test split.** Never read, print or tune on test-split files. The runner checks `corpus/MANIFEST.sha256`.
- **LLM calls.** Only `make record`, `make live` and the Live agent step of `make demo` (only when its Run button is pressed; nothing written to `results/`) call the LLM. `make all` must reproduce every table and figure from the archived recordings without calling the model.
- **Figures.**
  - Grayscale by default; colour only for multi-curve line plots (with distinct markers and line styles as well).
  - Serif font.
  - Versioned file names `<name>_vNN.pdf/png`, through `next_version()`. Never overwrite an existing figure.
- **Manifests.** Every `results/<run_id>/` folder gets a `manifest.json`: git commit, config hash, corpus hash, model and digest, seeds, environment, and the gmpy2 setting.
- **Tests.** No sleeps; use the injected clock. No network access in unit tests.

## Environment

- Python ≥ 3.11.
- Dependencies are listed in SPEC §15. Do not add a new dependency without updating `pyproject.toml` and saying why.
- Ollama runs locally at `127.0.0.1:11434`. Pin the model in `config.yaml` and record its digest.
- Services bind to `127.0.0.1` only. Ports: issuer 8700, adapter 8701, broker 8710.
- `secrets/` (issuer key, broker–adapter MAC key) must be in `.gitignore`. Never commit keys or `.env` files.

## Team and contributions

- Workstreams WS-A, WS-B and WS-C are described in PRD §11.
- When you finish a task, note in `CONTRIBUTIONS.md` which workstream it belonged to and who asked for it. The course requires each member's contribution to be stated.

## What not to do

- Do not write report text. The Phase II report is written by the team. The course will not evaluate AI-generated content.
- Do not claim novelty in comments or docs beyond PRD §2.1.
- Do not edit `docs/PRD.md` or `docs/SPEC.md` without being asked. Propose changes instead.

## Phase II paper workflow

- The sole canonical manuscript is the team's Overleaf project, with its section files, bibliography, figures and tables. Its skeleton, `research_phase2/09_paper/overleaf/main.tex`, is on branch `research-phase2-notes` and in git-excluded local `research_phase2/` folders; it is not on this branch.
- Do not create additional standalone research-reference PDFs, authoring-workspace PDFs, duplicate reports, or handover packages for paper preparation unless the team explicitly asks for them. Existing historical research material remains an input, not another deliverable.
- PaperOrchestra is not installed, and must not be installed or run. Only its file contract (outline, citation pool, claim-evidence audit, provenance) is reproduced natively under `research_phase2/08_paper_orchestra/`. Use that for evidence selection, outline reconciliation, citation checks, claim-evidence checks, consistency review and deterministic LaTeX validation. Never use it, or anything else, to draft or rewrite submission prose, abstracts, captions, conclusions or author contributions.
- All manuscript prose, figure captions, interpretations, and individual contribution statements must be supplied or independently authored and verified by the team. Structural editing and LaTeX formatting do not authorize invented authorship.
- Page limit: no course document on this machine confirms a 20-page limit (it appears only in the PRD and an AI chat); check the current brief. Keep the IEEE two-column 10-point Times-compatible style and do not pad. If required team text is absent, keep that absence explicit and do not claim the compiled workspace is submission-ready.
- Do not rerun canonical experiments or alter frozen historical results to fill manuscript sections. Report only verified measurements and retain their original denominators and limitations.
- `docs/educational-reference/` is a separate AI-generated learning example, visibly disclosed as such. It is not the canonical manuscript and must never be copied into or represented as team-authored submission prose.
- Use `docs/PROJECT_HANDOVER.md`, `docs/ARCHITECTURE.md`, `docs/VERIFIED_RESULTS.md`, and `PROMPTS.md` as the shared Git-tracked continuation set. Keep secrets, raw recordings, model data, private conversation exports, and copyrighted research PDFs out of commits.
