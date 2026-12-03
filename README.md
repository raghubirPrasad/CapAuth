# CapAuth

Capability broker for tool-using LLM agents (BITS F463 Phase II). What and why: `docs/PRD.md`. How: `docs/SPEC.md`.
Where the code had to interpret the SPEC: `docs/DECISIONS.md`.

    make setup     # venv, dependencies (needs Homebrew libsodium), model, keys
    make test      # unit, property and conformance tests
    .venv/bin/capauth corpus --split dev
    .venv/bin/capauth record --split dev          # calls the model; resume with --run <id>
    .venv/bin/capauth replay <recordings run id>  # never calls the model
    .venv/bin/capauth spotcheck                   # draws the labels a person checks before G5
    .venv/bin/capauth spotcheck --check NAME      # checks them blind: label hidden, answer i or o
    .venv/bin/capauth gate 4                      # earns G1..G4 on the committed code
    make live                                     # closed-loop runs on the test split; calls the model, pin the run in config.yaml
    make bench RUN=<replay run id>                # E3-E5 timing into that run, after G5 and with Low Power Mode off
    make all                                      # test, replay, bench, stats, figures into one results folder; never calls the model
    make demo                                     # the demo as a local web page on http://127.0.0.1:8720/; only its Live agent step calls the model, on Run

Shortcut debt (`/ponytail-debt`, 28 Nov): none. No `shortcut:` marker is left in the code.
