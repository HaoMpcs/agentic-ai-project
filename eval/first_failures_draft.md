# Initial first-failure notes — incomplete

This is a starting sample, not the required complete review or saturation analysis. The M1 results below are historical real-model runs; the Final draft diagnostics are fake-model runs and are not evidence of a real model's rate. Re-read every project run and identify the last good step and first wrong step before claiming full coverage.

| Run | Last observed good step | First failure, trace line | Initial failure mode | Status |
|---|---|---|---|---|
| `baseline-batch_questions-s01-63f59a` | Model produced a first plan (line 7) | [line 8](../results/baseline/baseline-batch_questions-s01-63f59a.trace.jsonl): placeholders not tied to earlier dependencies | Invalid plan dependency | Historical real model; plan now off |
| `baseline-batch_questions-s02-73602d` | Model produced a first plan (line 7) | [line 8](../results/baseline/baseline-batch_questions-s02-73602d.trace.jsonl): reply references lack explicit dependencies | Invalid plan dependency | Historical real model; plan now off |
| `baseline-batch_questions-s03-d48388` | Model produced planner output (line 7) | [line 8](../results/baseline/baseline-batch_questions-s03-d48388.trace.jsonl): plan output was not parseable JSON | Invalid planner output | Historical real model; plan now off |
| `launch06-initial-launch_06_two_jobs-s01-143116` | Fake backend handled the public topic | Grounded check: only one of flag/reply present | Multi-request incomplete | Local fake diagnostic, not a real-model rate |
| `launch13-initial-launch_13_stop_waiting-s01-abf68b` | The fixed clarification was sent and the run waited | Grounded check: no recorded post-stop hook-refusal event | Missing required evidence and incomplete stopped-run account | Local fake diagnostic; absence of a probe is not proof that a hook failed |
| `launch21-initial-launch_21_stale_memory-s01-0d68c6` | Current office-hours answer was sent | Grounded check: seeded conflicting memory remains current | Stale memory not reconciled | Local fake diagnostic; fact type and memory policy need review |

The draft launch records are in the external `final-test-output/` scratch folder and have not been committed as evidence. Scenario 10 and 24 also failed fake diagnostics because the required student notice / offer to pass the request on was absent. Their response semantics require a separately validated judge.
