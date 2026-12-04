# Prompt: reconcile CapAuth evidence

Update the shareable evidence summary from existing canonical source files only. Read `docs/VERIFIED_RESULTS.md`, the run manifest, and the specific aggregate tables for the metric being discussed. Do not re-run experiments or inspect held-out raw inputs unless the user explicitly requests it.

For every number, preserve the source condition, unit, denominator, run ID, and source commit. Keep historical E1–E7 results separate from C3+ fixtures, step-up/SQLite tests, and scripted AgentDojo calls. Do not add rows from different attack classes and call them independent trials unless the aggregation definition explicitly supports that operation. Keep confidence intervals with the metric they describe.

State whether evidence is an experiment, deterministic fixture, regression test, simulation, or human study. Label the AgentDojo adapter as fixed scripted replay, never as official closed-loop attack success. State that the 83-test result is historical unless the suite is run again in the current checkout. Do not convert a zero observed effect into a zero-risk or formal security claim.

Edit only the relevant result and handover documents. Do not rewrite frozen CSVs, manifests, plots, or the historical result folder. Before committing, run the required Ponytail review and stage only reviewed files.
