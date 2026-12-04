> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Worklog: p03-proposed-tests (plan R3-03, DECISIONS D05), 2026-12-04

## Outputs

- `research_phase2/07_proposals/proposed_tests.md`
- `research_phase2/07_proposals/tests/test_broker_extra.py`, `test_encoding_extra.py`, `test_tools_extra.py`, `test_agent_extra.py` (each names its target path under `tests/unit/` in line 1)

## What I did

1. Read `PROJECT_STATUS.md` (head), `DECISIONS.md` D05, `04_testing/test_plan.md` §6, `04_testing/security_review/round1_findings.md` (smallest-change list), plan rows R3-03 / R4-02, `02_architecture/security_invariants.md` B13.
2. Read in a scratch copy of HEAD `83c58b1`: `tests/unit/test_broker.py`, `test_encoding.py`, `test_tools.py`, `test_agent.py`, `tests/conformance/{conftest,test_conformance}.py` (a11 part), `capauth/broker/{app,decide}.py`, `capauth/encoding.py`, `capauth/tools/{adapter_app,registry}.py`, `capauth/grant.py`, `capauth/delegate.py`, `capauth/agent/runtime.py`, `capauth/eval/gen_crafted.py` (Env, PROTOCOL), `capauth/eval/gates.py` (`src_hash`), `capauth/eval/record.py` (`CODE_SHA`), `docs/SPEC.md` §6.1, §7, §8, §10.
3. There is no `tests/conftest.py` at HEAD (only `tests/conformance/conftest.py`). Each unit file has its own fixture; two files already import from sibling test modules (`test_gates.py` from `test_replay`, `test_policy.py` from `test_constraints`). The proposals follow that pattern instead of adding another fixture copy (audit item 19).
4. Wrote 4 test files (9 test functions, 22 test ids). Ran them in a copy, ran the full suite in the copy, and ran 22 mutants (21 in one batch plus M7c) in a second copy.
5. The archive copy's full suite had 22 failures, all `git rev-parse` exit 128, because the copy is not a git repository. I re-ran the full suite in a `git clone --no-hardlinks` of HEAD in scratch, with the 4 files placed. That clone is a separate repository; the real `.git` was only read.

## Commands (scratch = `<scratchpad>/phase2/r3/p03-proposed-tests`)

```sh
git -C "<repo>" archive HEAD | tar -x -C "<scratch>/tree"        # run copy
git -C "<repo>" archive HEAD | tar -x -C "<scratch>/tree_mut"    # mutation copy
cp research_phase2/07_proposals/tests/test_*_extra.py <copy>/tests/unit/
cd <copy> && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<copy> .venv/bin/python <scratch>/run.py <copy> [pytest args]
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<copy> .venv/bin/python <scratch>/hashes.py <copy>   # src_hash, CODE_SHA
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python <scratch>/mutate.py                          # mutants, tree_mut only
```

- Import resolution: the venv has an editable install (`__editable__.capauth-0.1.0.pth`). With `PYTHONPATH=<copy>` and cwd in the copy, `capauth.__file__` resolved to the copy (checked: plain `python -c` gives the copy, `python -I` gives the real checkout). `run.py` asserts `capauth.__file__` starts with the copy path before calling `pytest.main(["-p", "no:cacheprovider", ...])`, so a run that imported the real checkout would abort. `hashes.py` asserts the same.
- `mutate.py` asserts its tree is under `/private/tmp/`, applies each edit only if the old text occurs exactly once, runs pytest in a subprocess, and writes the original bytes back in a `finally`. `src_hash`/`CODE_SHA` of `tree_mut` were recomputed after the run.

## Results

Details are in `proposed_tests.md`. The raw files are in scratch: `new_tests_pass.txt`, `full_suite.txt`, `full_suite_clone.txt`, `full_suite_failed_map.txt`, `mutation_results.txt`, `mutation_results_m7c.txt`, `hashes_*.txt`.

- New tests: 22 passed (1.28 s and 1.42 s).
- Full suite:
  - Clone + 4 files: 1131 passed, 3 skipped, 0 failed (317 s).
  - Archive copy: 1109 passed, 22 failed, 3 skipped. The 22 failures are all `git rev-parse`, not the new tests.
- Hashes: `src_hash` `fc7aca2a64b9…` and `CODE_SHA` `dd4828b58c8d…` were identical before and after placing the files (archive copy, clone) and after every mutant was restored (mutation copy).
- Mutants: every proposed test catches at least one single-edit mutant, except two encoding params, `c34101` and `c249010000000000000000`. Those are defence in depth, and only two-edit mutants are caught for them. 13 of the 22 mutants were caught only by the new tests and by none of the related existing files: M1, M1b, M2, M3, M4, M5a, M5b, M5c, M5d, M5e, M6, M7c, M8.
- M3 probe (D2 checks request and root only): the child-aud request gives `E_WIDEN` instead of `E_AUD`, so it is still denied, by D5.

## Not done / UNVERIFIED

- Not in my candidate list, so not written: provision-before-chat (A2), no key bytes in model messages (A4), `eq`/`in` on an argument value (test_plan gap 2), decide-purity test strengthening (audit 16).
- `/ponytail-review` was not run on these files (CLAUDE.md asks for it before a commit; it is part of R4-02).
- Full suite was run once, in the copy, on this machine under other agents' load; the duration is not a benchmark.
- The real checkout was not modified: `git status --short` showed only `?? research_phase2/` before and after.
