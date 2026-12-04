# Contributions

Workstreams are defined in `docs/PRD.md` §11. Owners are not assigned yet.

| Date (2026) | Task | Workstream | Asked for by |
|---|---|---|---|
| 25 Nov | Repo scaffold, encoding, constraints, chain modes, test vectors (gate G1) | WS-A | Raghubir |
| 25 Nov | Broker decision procedure, adapter, stub tools, C0-C4 enforcers, revocation and replay state, labeler, crafted attacks, conformance and property tests (gate G2) | WS-B (labeler and crafted set: WS-C; P3 and conformance: WS-A) | Raghubir |
| 25 Nov | Agent runtime, delegation meta-tool, corpus generator, recorder, judge archive, replayer, metrics, spot check, gates G3-G5 | WS-C | Raghubir |
| 28 Nov | Blind spot-check command (`capauth spotcheck --check NAME`); sheet redrawn without labels | WS-C | Raghubir |
| 28 Nov | Hand check of 61 of 601 dev labels for G5 (SPEC §12), all agree: rows 2-61 by Raghubir Prasad; row 1 by Tanishq Gupta, redone because the AI had answered it as a worked example | WS-C | Raghubir |
| 28 Nov | Pre-run freeze: test split generated, frozen and tagged `prerun-freeze`; test split recorded and replayed | WS-C | Raghubir |
| 28 Nov | Closed-loop live runs (`capauth live`), statistics and figures (`capauth stats`, `capauth figures`), `make all` | WS-C | Raghubir |
| 28 Nov | Benchmarks: E3 delegation mechanism (WS-A), E4 broker overhead and E5 revocation delay (WS-B), `capauth bench` | WS-A, WS-B | Raghubir |
| 28 Nov | Pre-v1.0 audit fixes: hidden files outside the test-split freeze hash, gate G3 server with a start deadline, `--run` checked for kind and code, McNemar pairs without in-scope crafted controls, `bench` only into a replay run; tests for crafted A10 replay rows, each acceptance check and the blind spot check | WS-C (bench: WS-A, WS-B) | Raghubir |
| 29 Nov | Demo: four scripts in `demo/` (agent replay, broker checks D1-D11, delegation in three modes, adapter MAC) and a local web page, `make demo` | WS-C | Raghubir |
| 2 Dec | Demo, Live agent step: a typed command runs through the agent runtime with qwen3:8b under C0-C4, on an editable policy, with every call streamed to the page (`demo/playground.py`, `demo/scenarios.yaml`, `/api/live`); CLAUDE.md LLM-call rule updated to allow it | WS-C | Raghubir |
| 3 Dec | Demo review fixes: policies the broker's decoder would refuse are refused up front, `!!` tags give a reason, the live form is locked during a run, keyboard and label fixes on the page; tests for stopping a run, the busy lock, a model failing mid-run and C1 | WS-C | Raghubir |
| 4 Dec | `v1.0` release: `/ponytail-debt` re-run and known open items listed in README, gates G1-G5 re-earned on the release commit, `make all` run of record, tag `v1.0` | WS-C (gates and `make all`) | Raghubir |
