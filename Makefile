# The project path contains spaces, so every path here is relative.
PY := .venv/bin/python

.PHONY: setup test corpus record
SPLIT ?= dev

# PyNaCl is built against the system libsodium: the macOS arm64 wheel is about 12x slower
# on point multiplication, which would distort every ch-ec number in E3 and E4.
setup:
	SODIUM_INSTALL=system CFLAGS=-I/opt/homebrew/include LDFLAGS=-L/opt/homebrew/lib uv sync --locked --python 3.12 --all-extras --no-binary-package pynacl
	ollama pull $(shell awk '/^model:/ {print $$2}' config.yaml)
	.venv/bin/capauth init

test:
	$(PY) -m pytest -q

corpus:
	.venv/bin/capauth corpus --split $(SPLIT)

# calls the model
record:
	.venv/bin/capauth record --split $(SPLIT)
