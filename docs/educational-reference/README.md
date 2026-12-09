# Educational IEEE reference

`CapAuth_IEEE_Illustrative_Overleaf.zip` is a self-contained Overleaf upload containing `main.tex`, modular sections, `refs.bib`, and the referenced vector figures. The ZIP was verified for integrity and has `main.tex` at its root.

The example is AI-generated and visibly discloses that status after its abstract and each major section. It is a 13-page educational reference, not a course submission or team-authored manuscript. The local source and compiled PDF live in the separate `illustrative_ieee_reference` workspace; the Git-tracked ZIP is provided for portability and study.

ZIP SHA-256: `7cbf864c93533fbcab5872413226cf26f1d5378fabb2e602885556a181bc5777`.

## Superseded or unreproducible content in the ZIP

The ZIP was built on 4 Dec and is not edited. Read these parts of it as out of date:

- **C3+.** The abstract (`main.tex`) and sections 02, 07, 08, 09 and 11 describe C3+ only through its six-call deterministic fixture, the 4 Dec unit-test result. The C3+ evidence now is the replay-only corpus runs `20261209-1812-6cb3ad7` (dev) and `20261209-1813-6cb3ad7` (test), reported in `docs/VERIFIED_RESULTS.md` and `docs/proposals/P3-c3plus-comparator.md`.
- **AgentDojo.** The abstract (`main.tex`) and sections 02, 07, 08, 09 and 11 report an offline AgentDojo banking subset ("rejected 0/4" means C3+ and C4 allowed 0 of 4 attacker calls). The adapter and its reproducer were never in this repository, so these numbers cannot be reproduced from it. They are superseded by the 9 Dec banking replay (`make agentdojo`, [verified results](../VERIFIED_RESULTS.md)), which the ZIP does not contain: scripted ground-truth calls, no LLM in the loop, oracle policies, not comparable to published ASR numbers.
- **Test count.** Section 09's "83-test suite" (`sections/09_experimental_results_and_discussion.tex`, line 112) is the 4 Dec focused run, not the current suite (see `gates/G2.ok`).
