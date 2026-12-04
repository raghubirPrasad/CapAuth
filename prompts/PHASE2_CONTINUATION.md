# Prompt: continue CapAuth Phase II work

Continue work in the existing CapAuth checkout. Begin by reading `CLAUDE.md`, `docs/PROJECT_HANDOVER.md`, `docs/ARCHITECTURE.md`, `docs/VERIFIED_RESULTS.md`, and only the relevant parts of `docs/PRD.md` and `docs/SPEC.md`. Inspect `git status`, branch, and upstream before editing; preserve existing local changes.

Work only on the requested issue. For security changes, map the path through issuer, agent, broker, adapter, and resource; preserve D1–D11, fail-closed decisions, canonical encoding, proof-of-possession, and current public behavior unless the task explicitly changes it. Use the installed Ponytail skill in default full mode; never weaken a security requirement to reduce code.

Do not rerun expensive LLM or canonical experiments, alter frozen results, download models, or use the held-out set for tuning unless explicitly requested. If a verification is run, record its exact command, environment, source commit, and outcome. If it is not run, say so plainly.

Keep course-report authorship independent: the educational paper in `docs/educational-reference/` is AI-generated and disclosed, and must not be copied into the team's submission. Do not create or fabricate Turnitin reports, AI scores, author contributions, or experimental outcomes.

Do not commit, tag, merge, create a pull request, or push unless the user explicitly requests that action in the current conversation. When asked to commit, run the repository-required Ponytail review first and inspect exactly what will be staged.
