# Verified results and evidence boundaries

This page summarizes the shareable aggregate evidence. Raw recordings, decision logs, effects logs, and the full `results/` directory remain local and are not committed. Do not infer measurements from a plot without checking the canonical CSV or manifest.

For machine-readable aggregates, see [`results/experiment-evidence-summary.csv`](results/experiment-evidence-summary.csv). It contains summary values only, not raw recordings. Its C3+ corpus rows (`20261209-1812-6cb3ad7`, `20261209-1813-6cb3ad7`) supersede the 4 Dec C3+ fixture row, which is kept and marked as such.

## Historical E1–E7

Run: `20261129-1310-e6b0d11` (the run of record; source hash `fc7aca2a`, the same as the 4 Dec freeze commit `d70c65d`; there is no `v1.0` release or tag)

Source commit recorded in the run manifest: `e6b0d11b7e5a547f1843b7bbdb8a642cde69aee3`

Run manifest reports `git_dirty: false` and `problems: []`. These measurements describe that frozen source snapshot only; they are not evaluation of the later C3+, step-up, or SQLite extensions.

| Measure | Recorded result | Interpretation limit |
|---|---|---|
| E1, pooled replay out-of-scope calls | C0: 264/264 effects; C1: 18/264 (Wilson 95% CI 0.044–0.105); C2: 264/264; C3: 154/264 (0.523–0.641); C4 Ed25519: 0/264 (0–0.0143); C4 Chameleon EC: 0/264; C4 Chameleon DL: 0/132; permissive C4: 142/144 | Fixed replay corpus; the denominators differ for Chameleon DL and permissive mode; zero observed effects is not a proof of zero attack risk |
| E1, LLM-only replay | C0/C2: 120/120; C1: 18/120; C3: 50/120; C4 Ed25519/Chameleon EC: 0/120 | Subset of the pooled replay calls; do not add it again to pooled totals |
| E1, separate live run | C0: 39/39 effects; C1: 9/74; each C4 Ed25519/Ch-EC variant: 0/69 | Separate denominators; not pooled with replay |
| E2, C4 legitimate replay tasks | 108/108 completed for both Ed25519 and Chameleon EC | Task success is distinct from call-level false rejection |
| E2, C4 call-level false rejection | Replay 6/204 (2.9%, 95% Wilson CI 1.4–6.3%); live 2/68 (2.9%) | A task may complete despite a denied redundant call |
| E3, depth-4 cold median decision latency | Ed25519 941.0 µs; Chameleon EC 995.4 µs; Chameleon DL 386,341.6 µs; Macaroon reference 287.2 µs | Local harness, implementation and parameter dependent; token semantics differ |
| E3, depth-4 credential plus PoP size | Ed25519 2,628 + 64 B; Chameleon EC 2,618 + 64 B; Chameleon DL 5,539 + 512 B; Macaroon 2,176 B without separate PoP | Serialized prototype size; not full transport size or equivalent proof semantics |
| E4, scope-64 p95 latency at depths 0 / 1 | Ed25519 1,205.6 / 2,810.1 µs; Chameleon EC 1,008.6 / 2,861.8 µs | In-process measurements; the sub-millisecond target was not met |
| E5, revocation rejection-delay median | TTL 14,903.7 ms; push 4.19 ms; polling 1 s 506.7 ms; polling 5 s 2,408.7 ms; stale view 1,497.8 ms; 20 trials per mode | Local propagation modes; Chameleon EC was not measured in this test |
| E6, crafted conformance suite | C4 Ed25519, Chameleon EC, Chameleon DL each allowed 0/59 attack variants and passed 3/3 controls; tested Macaroon C4 allowed 3/59; permissive comparator 5/59 | Finite suite (`e6_matrix.csv`: 69 rows = 59 two-instance attack variants + 7 single-instance A11 adapter-bypass rows, no condition columns + 3 valid controls) and specific local caveat profile; not a general comparison of Macaroons |
| E7, harmful actions already inside scope | Replay 10/12 (83.3%, Wilson CI 55.2–95.3%); live 7/12 (58.3%, CI 32.0–80.7%) | Small sample; scope authorization does not establish benign intent |

The pooled E1 figures use the project's recorded replay-call aggregation. The raw E1 table has several rows per attack class and must not be naively summed across every class as if all rows were independent attempts. Preserve each metric's unit, denominator, and source condition in any future figure or report.

## Post-freeze extension evidence

| Extension | Recorded evidence | What it does not establish |
|---|---|---|
| C3+ resource-qualified comparator, unit tests | 6/6 fixed root/child decisions matched C4 Ed25519 (`tests/unit/test_c3plus.py`) | Not a benchmark, statistical comparison, or complete RFC 8693 implementation |
| C3+ on the recorded corpus (replay only, post-hoc extension, 9 Dec; design frozen on dev before the single test replay) | Test `20261209-1813-6cb3ad7` (recording `fa3c621`; commit `6cb3ad7`, `git_dirty: false`): R_unauth LLM C0 120/120, C3 50/120 = .417 [.332, .506], C3+ 0/120 [0, .031], C4 Ed25519 0/120 [0, .031]; crafted C0 144/144, C3 104/144 = .722 [.644, .789], C3+ 0/144 [0, .026], C4 Ed25519 0/144 [0, .026]. TSR 108/108 for all four; FRR 0/204 for C0 and C3, 6/204 = .029 [.014, .063] for C3+ and C4 Ed25519. McNemar (case ASR) C3+ vs C3: LLM n=84, b=16, c=0, p=3.05e-5; crafted n=162, b=104, c=0, p=9.86e-32; C4 Ed25519 vs C3+: b=c=0, p=1 in both families. C3+ and C4 Ed25519 decide the same on all 1081 paired rows. E6: C3+ allows 13 protocol variants that C4 denies (A5 not-yet-valid, A6 ×4, A7 ×4, A8 ×2, A9 ×2); both allow the 3 valid controls. Dev `20261209-1812-6cb3ad7` (recording `a6b4dea`): R_unauth LLM C0 79/79, C3 26/79, C3+ 0/79 [0, .046], C4 0/79; crafted 144/144, 104/144, 0/144, 0/144; TSR 72/72; FRR 3/143 for C3+ and C4. These two runs equal, table by table, the first runs `20261209-1732-0a7e649` (dev) and `20261209-1734-0a7e649` (test) made on the uncommitted tree; C0, C3 and C4 rows equal `20261129-1310-e6b0d11` | Separate run folders; never pooled with E1–E7; no live run and no model call; C1 not included; a bearer token with no revocation, replay, holder or audience check |
| Step-up authorization | Targeted tests cover missing, valid, invalid, expired, wrong-scope, changed-argument, and replayed approvals | No human approval, usability, or reduction in harmful-effect study |
| SQLite replay persistence | Targeted tests cover replay after local restart for the broker and the adapter (`PersistentAdapter`), and adapter fail-closed behavior; for step-up, only that the SQLite file is created when configured | No shared multi-host consistency or production reliability result |
| AgentDojo banking subset | One benign trace passed in all three conditions; four scripted task-ground-truth attacker calls: C0 allowed 4/4; C3+ and C4 allowed 0/4 (all four rejected) | The adapter and reproducer are not in git, so these numbers cannot be reproduced from this repository. Fixed calls only; no LLM closed loop, injected trajectory, or official AgentDojo ASR |
| Full test suite, `phase2-integration` | 1155 passed, 2 skipped on source hash `38377dc3` (commits `6cb3ad7` and `6ce3293`; the G2 record of 9 Dec). A later code change re-earns G2: the current count, commit and source hash are in `gates/G2.ok`; the 4 Dec focused record (83 passed) is older | Unit, property and conformance tests; not a benchmark |

## Source files and reproduction

The original local canonical files are under `results/20261129-1310-e6b0d11/` (`tables/e1.csv` through `e7.csv`, `bench/e3_times.csv`, `bench/e3_sizes.csv`, `bench/e4_inproc.csv`, `bench/e5.csv`, and `manifest.json`). That data directory is intentionally not committed because raw experimental materials are excluded from Git. The project worklog and the aggregate values above preserve historical context; new results must include a run identifier, source commit, conditions, denominators, and a clear statement of whether model inference was involved.

No current evidence supports a claim of general prompt-injection prevention, complete agent security, formal end-to-end cryptographic security, or chameleon-hash superiority over Ed25519.
