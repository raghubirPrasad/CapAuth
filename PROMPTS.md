# CapAuth prompt templates

These reusable prompts provide a consistent starting point for future project work. They do not override `CLAUDE.md`, the PRD/SPEC, course requirements, security constraints, or explicit user instructions. Start from the prompt that matches the task; do not paste private chat history or credentials into prompts.

- [Continue Phase II work](prompts/PHASE2_CONTINUATION.md) — implementation and project-state handover.
- [Reconcile experimental evidence](prompts/EVIDENCE_RECONCILIATION.md) — update findings without changing frozen results or mixing evidence classes.
- [Maintain the educational paper example](prompts/EDUCATIONAL_REFERENCE.md) — revise the clearly disclosed reference without treating it as submission text.

## Shared rules

1. Read `CLAUDE.md`, `docs/PROJECT_HANDOVER.md`, the relevant PRD/SPEC sections, and current Git status before changes.
2. Keep all claims tied to a source file, run identifier, and exact metric definition. Separate historical experiments, deterministic fixtures, regression tests, and human studies.
3. Do not expose secrets, raw recordings, private conversation exports, model weights, or copyrighted research PDFs in Git.
4. Never represent AI-generated prose as team-authored course work. Course submission prose and contribution statements must be independently written and verified by the team.
5. Do not commit or push unless the user explicitly asks in the current task. Before a commit, follow the repository-required Ponytail review.
