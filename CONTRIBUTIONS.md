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
