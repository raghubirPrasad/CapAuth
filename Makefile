# The project path contains spaces, so every path here is relative.
PY := .venv/bin/python

.PHONY: setup test

# PyNaCl is built against the system libsodium: the macOS arm64 wheel is about 12x slower
# on point multiplication, which would distort every ch-ec number in E3 and E4.
setup:
	uv venv --allow-existing --python 3.12 .venv
	SODIUM_INSTALL=system CFLAGS=-I/opt/homebrew/include LDFLAGS=-L/opt/homebrew/lib uv pip install --python $(PY) --no-binary pynacl -e '.[dev,gmp]'
	ollama pull qwen3:8b
	.venv/bin/capauth init

test:
	$(PY) -m pytest -q
