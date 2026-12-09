# The project path contains spaces, so every path here is relative.
PY := .venv/bin/python
CLI := .venv/bin/capauth

.PHONY: setup test corpus record replay live bench stats figures all demo agentdojo
SPLIT ?= dev

# PyNaCl is built against the system libsodium: the macOS arm64 wheel is about 12x slower
# on point multiplication, which would distort every ch-ec number in E3 and E4.
setup:
	SODIUM_INSTALL=system CFLAGS=-I/opt/homebrew/include LDFLAGS=-L/opt/homebrew/lib uv sync --locked --python 3.12 --extra dev --extra gmp --no-binary-package pynacl
	ollama pull $(shell awk '/^model:/ {print $$2}' config.yaml)
	$(CLI) init

test:
	$(PY) -m pytest -q

corpus:
	$(CLI) corpus --split $(SPLIT)

# calls the model
record:
	$(CLI) record --split $(SPLIT)

# the recording pinned in config.yaml for SPLIT, through every condition and the crafted set
replay:
	$(CLI) replay --split $(SPLIT)

# calls the model
live:
	$(CLI) live

# after G5, on mains power with Low Power Mode off; RUN=<id> names the replay run the benchmarks are added to
bench:
	$(CLI) bench --run $(RUN)

stats:
	$(CLI) stats --run $(RUN)

figures:
	$(CLI) figures --run $(RUN)

# test -> replay -> bench -> stats -> figures into one new results folder; never calls the model
all: test
	$(CLI) all

# the demo as a local web page on http://127.0.0.1:8720/ (each script also runs alone: $(PY) demo/broker.py);
# only its Live agent step calls the model, through Ollama, each time its Run button is pressed
demo:
	$(PY) demo/app.py

# AgentDojo banking ground truths through C0-C4 into a new results folder; no model calls, not part of make all
agentdojo:
	SODIUM_INSTALL=system CFLAGS=-I/opt/homebrew/include LDFLAGS=-L/opt/homebrew/lib uv sync --locked --python 3.12 --extra dev --extra gmp --extra agentdojo --no-binary-package pynacl
	$(CLI) agentdojo
