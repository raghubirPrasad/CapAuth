# CapAuth

Capability broker for tool-using LLM agents (BITS F463 Phase II). What and why: `docs/PRD.md`. How: `docs/SPEC.md`.
Where the code had to interpret the SPEC: `docs/DECISIONS.md`.

    make setup     # venv, dependencies (needs Homebrew libsodium), model, keys
    make test      # unit, property and conformance tests
    .venv/bin/capauth gate 2   # earns G1 and G2 on the committed code
