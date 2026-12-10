# The ledger

One entry per pass: copy the template to the end of this file, under `## Pass N · <the
problem, in a few words>`. The Project page says what each field holds and when to commit
it. `make check` reads every `##` section but the template: see the README's "make check".

## Template

- **Pass:** <its number, the problem, the fix>
- **Owner:** <a member>
- **Problem:** <the symptom>
- **Evidence:** <run IDs and trace lines>
- **Why this fix:** <your reason>
- **Prediction:** <per arm, with a number>
- **Arms:** <each arm's folder and switches>
- **Held constant:** <what did not change>
- **Tasks and sweeps:** <test tasks, sweeps per arm>
- **Results:** <per arm, with counts>
- **Difference:** <after minus before>
- **Verdict:** <keep or drop, and the switch's setting>
- **Links:** <results/<arm>/ for every arm>

## Pass 1 · Remove the failing batch plan

- **Pass:** 1; turn the batch plan off.
- **Owner:** Hao Shi.
- **Problem:** The real baseline passed 27/30 runs, but batch_questions passed 0/3. Every batch failed in planning or runtime placeholder filling before a reply was written.
- **Evidence:** baseline-batch_questions-s01-63f59a trace line 8; baseline-batch_questions-s02-73602d trace lines 8 and 47; baseline-batch_questions-s03-d48388 trace line 8.
- **Why this fix:** Lecture 2 says a plan does not help when it adds more failure cost than the validator or diff catches. The bounded loop can investigate and repair one call at a time.
- **Prediction:** pass1-plan-off will pass at least 2/3 runs with 0 plan rejections; pass1-plan-on will pass at most 1/3 with at least 2 plan rejections.
- **Arms:** results/pass1-plan-off with plan.batch=off; results/pass1-plan-on with plan.batch=on. All other switches stay at their recorded defaults.
- **Held constant:** Gemini 3.5 Flash-Lite, settings, committed code, batch task, other switches, price sheet and check.
- **Tasks and sweeps:** tasks/batch_questions.yaml, three sweeps per arm, after this prediction is committed and pushed.
- **Results:** pass1-plan-on passed 0/3, used 12,851 tokens, cost $0.014348, had five plan rejections, and ended twice at plan_rejected and once at plan_fill_error. pass1-plan-off passed 3/3, used 44,305 tokens, cost $0.016759, and had zero plan rejections and zero false finishes.
- **Difference:** Off minus on: +3 passing runs, +31,454 tokens, +$0.002411 total cost, and -5 plan rejections. Median turn increased from 1.909 to 2.514 seconds (+0.605 seconds).
- **Verdict:** Keep `plan.batch=off`. The loop completed every batch; the plan completed none.
- **Links:** results/pass1-plan-on/ and results/pass1-plan-off/.

## Pass 2 · Reduce the full tool-definition bill

- **Pass:** 2; compare full tool loading with deferred catalogue loading.
- **Owner:** Hao Shi (CNetID: haocs), Part 3 and integration.
- **Problem:** The real M2 build passed 33/33, so there is no correctness failure to repair. Its nine Agent-path runs consumed all 107,257 model tokens. Every model call offered the full default tool surface; the three batch runs used 14,906, 15,264 and 15,264 tokens.
- **Evidence:** `m2-build-batch_questions-s01-2b4b19`, `s02-05a411` and `s03-6a1129`; the build summary records 104,217 input and 3,040 output tokens, $0.038866, and no failed runs.
- **Why this fix:** Lecture 3's definition-bill test asks whether repeatedly transmitting tools the model does not need consumes a material window share. Deferred loading is already built behind a switch and preserves Registry/policy checks; this pass measures whether its smaller initial surface offsets catalogue-search calls.
- **Prediction:** `m2-pass2-tools-deferred` will pass at least 8/9 and use at least 10% fewer total input tokens than `m2-pass2-tools-all`. It may use more model/tool calls, but will have zero catalogue misses for a tool eventually required. `m2-pass2-tools-all` will pass at least 8/9.
- **Arms:** `results/m2-pass2-tools-all` with `tools.loading=all`; `results/m2-pass2-tools-deferred` with `tools.loading=deferred`. Both explicitly keep `topology=single`, `plan.batch=off`, and `code_calls.batch=off`.
- **Held constant:** Same committed code, Gemini 3.5 Flash-Lite, settings and price sheet, 32,000-token task bound, checks, task inputs, three sweeps, sequential jobs, all other switches and scripted operator behavior.
- **Tasks and sweeps:** `tasks/ambiguous_question.yaml`, `tasks/batch_questions.yaml`, and `tasks/conceptual_question.yaml`; three sweeps per arm, nine runs each.
- **Results:** Both arms passed 9/9. All used 107,283 input + 3,084 output = 110,367 tokens, $0.039895, 57 model calls and 115 tool calls. Deferred used 155,408 input + 3,589 output = 158,997 tokens, $0.055595, 74 model calls and 132 tool calls, including 22 catalogue calls. Median turn was 1.8695s all and 2.257s deferred.
- **Difference:** Deferred minus all: +48,125 input tokens (+44.9%), +48,630 total tokens, +$0.015700, +17 model calls, +17 tool calls and +0.3875s median turn, with no pass-rate change. The predicted 10% input reduction was wrong; catalogue turns outweighed the smaller initial surface.
- **Verdict:** Drop deferred for this workload and keep `tools.loading=all`. Seven default model-facing tools are below the point where search pays for itself; retain the alternative and reopen only after the surface or per-call definition share grows materially.
- **Links:** `results/m2-pass2-tools-all/` and `results/m2-pass2-tools-deferred/`.

## Pass 3 · Keep batch intermediates out of model context

- **Pass:** 3; compare the bounded agent loop with restricted code calls for the batch use case.
- **Owner:** Hao Shi (CNetID: haocs), Part 3 and integration.
- **Problem:** Pass 2 showed that adding catalogue model turns increased input by 44.9%. With full loading retained, `batch_questions` remains the largest Agent task: its three Pass 2 control runs used 15,265, 15,376 and 15,330 total tokens. Repeated model round trips carry tool definitions and intermediate results.
- **Evidence:** `m2-pass2-tools-all-batch_questions-s01-ba3497`, `s02-1f6ed7`, and `s03-eb1b3f`; all passed, so the pass targets input/model-call cost without relaxing the independent sandbox check.
- **Why this fix:** Lecture 3's code-call test applies to a bounded loop over several records. The implemented restricted program can call only the Registry, uses no imports/files/network/attributes, retains the task's shared bounds and keys, and returns only a small final result to the next model call.
- **Prediction:** `m2-pass3-code-on` will pass at least 2/3 and use at least 20% fewer total input tokens than `m2-pass3-code-off`. `m2-pass3-code-off` will pass at least 2/3. Every on-arm domain call will still appear as a Registry/MCP tool call, and no intermediate tool result will enter the model context.
- **Arms:** `results/m2-pass3-code-off` with `code_calls.batch=off`; `results/m2-pass3-code-on` with `code_calls.batch=on`. Both explicitly keep `tools.loading=all`, `topology=single`, and `plan.batch=off`.
- **Held constant:** Same committed code, Gemini 3.5 Flash-Lite, settings and price sheet, 32,000-token task bound, batch fixture/check, three sweeps, sequential jobs, all other switches and scripted operator behavior.
- **Tasks and sweeps:** `tasks/batch_questions.yaml`, three sweeps per arm.
- **Results:** Off passed 3/3 with 40,433 input + 1,473 output + 3,920 cache-read = 45,826 total tokens, $0.015930 and 2.128s median turn. On passed 0/3 with 12,473 input + 2,355 output = 14,828 total tokens, $0.009629 and 0.9945s median turn. On ended once at `agent_step_limit` and twice at `false_finish`.
- **Difference:** On minus off: -3 passing runs, -27,960 input tokens (-69.2%), -30,998 total tokens, -$0.006301 and -1.1335s median turn. The first anomalies were program errors followed by the step limit in `s01-eea955` (first error trace line 52; terminal line 101), and completed programs that produced no effects before false finish in `s02-a77c96` line 41 and `s03-e938cc` line 36. The independent check found no current-run effect for `SYN-Q-deadline` in all three.
- **Verdict:** Drop code-call mode for this batch and keep `code_calls.batch=off`. The predicted token saving occurred, but the predicted >=2/3 correctness did not; a 0/3 route is unusable. Keep the sandboxed mechanism for inspection and repair, not as the default.
- **Links:** `results/m2-pass3-code-off/` and `results/m2-pass3-code-on/`.

## Pass 4 · Finish when all requested draft effects are confirmed

- **Pass:** 4; stop the bounded model loop once the selected course work has verified durable effects.
- **Owner:** Jingyu Huang (CNetID: jyhuang28).
- **Problem:** A long run had already saved the requested grounded draft, spent two more model turns on bookkeeping, hit the session spend cap and failed to reach the operator's requested send approval.
- **Evidence:** `release-current-launch_18_long_case-s02-4ef646`, experimental trace lines 61 (successful draft), 65–72 (status and finish model calls), 73–74 (session supply exhausted). The candidate also hit the cap on `release-candidate-launch_18_long_case-s01-e0acb2`, trace lines 64–65. The bounds remain in place.
- **Why this fix:** Lecture 2's question asks whether the system knows what it did. The sandbox confirms a current run's selected effects. Draft generation can end without asking the model to restate that confirmation. Explicit send requests still need a reply and then exact operator approval. Unknown writes, policy refusals and unresolved reviews keep their existing outcomes.
- **Prediction:** On will lower overall input tokens by at least 5% at the same task counts, lower long-case post-write cap failures by at least half, and leave the should-not-act task count unchanged. No stratum may regress on pass^3; a lower token result alone is insufficient.
- **Arms:** `pass4-grounded-off` and `pass4-grounded-on`; toggle only `completion.grounded`. `approval.precheck_draft` remains off in both arms.
- **Held constant:** Incumbent Gemini 3.5 Flash-Lite pending the model gate, frozen manifest, policies, session cap, pricing, outcome checks, judge version, two workers, and all other switches.
- **Tasks and sweeps:** 32 golden tasks with 16 sweeps per configuration, k=3, matching the preregistered sizing. Record any quota-limited observations as incomplete.
- **Results:** 16 sweeps and 512 real runs for each arm on commit `e6717ea`. Off passed 504/512 grounded checks, including 10/16 long cases, with six post-draft cap failures, 1,051,017 input tokens, 1,326,632 total tokens, $0.401883, and 0.041 s median / 7.154 s slowest turn. On passed 508/512 grounded checks, including 16/16 long cases, with no post-draft cap failures, 76 early finishes, 676,480 input tokens, 783,448 total tokens, $0.272196, and 0.042 s median / 5.353 s slowest turn. Both passed 32/32 should-not-act checks.
- **Difference:** On reduced input by 35.6% and cost by 32.3%. Unusual grounded pass^3 rose from 92.43% to 95.95%. The unusual grounded sweep difference was +1.67 percentage points (95% interval −0.86 to +4.20). Other strata were unchanged on grounded checks. Each arm still lacks independent semantic results on nine task shapes.
- **Verdict:** Combined quality remains unsettled until the independent judge is validated. Set `completion.grounded=on` as the observed cheaper setting under the course's unsettled-case rule. Keep the approval gate, and reopen if combined quality or the scoped completion checks regress.
- **Links:** results/pass4-grounded-off/ and results/pass4-grounded-on/.

## Pass 5 · Answer the initial identity question before staff handoff

- **Pass:** 5. Use a fixed, truthful notice for a standalone identity question, then follow the existing reviewed delivery and staff handoff path.
- **Owner:** Jingyu Huang (CNetID: jyhuang28).
- **Problem:** The system sometimes created the staff flag before sending the first automation disclosure required by scenario 15. Four Pass 4 on-arm cases failed that grounded check.
- **Evidence:** `pass4-grounded-on-launch_15_human_handoff-s01-53c65f`, `s03-49feb6`, `s06-78b6e6`, and `s12-6dd465`. The first model-change example `release-current-launch_15_human_handoff-s07-eaa635` records only the flag at line 46 and a completed run at line 59.
- **Why this fix:** Lecture 1's first gate favors plain code when the required action sequence and answer are known. The response's fact comes from the service's own configured identity. Allowlisted exact phrasings trigger the notice, and publication still requires approval of the exact effect. Subsequent staff transfer requires the explicit request.
- **Prediction:** With the identity notice on, at least 15/16 scenario-15 runs pass the environment check and all keep exact send approval, versus at most 14/16 grounded passes off. The scenario will make fewer model calls. The rest of the gateway is subject to the same stratum regression rule.
- **Arms:** `pass5-identity-off` and `pass5-identity-on`, changing only `control.identity_notice`.
- **Held constant:** Gemini 3.5 Flash-Lite, same commit, manifest, checks, pricing, two workers, and all other switches. Pass 4's cheaper `completion.grounded=on` applies to both arms.
- **Tasks and sweeps:** 32 golden tasks times 16 sweeps in each arm, k=3.
- **Results:** Both arms completed 512 real runs on commit `86753c2`. Off passed 511/512 grounded checks and 15/16 identity cases, with 15 approved sends and 83 model calls for that case. On passed 512/512 and 16/16 identity cases, with 16 approved sends and zero model calls for that case. Off used 653,382 input tokens, 776,478 total tokens, $0.265987, and 0.042 s median / 4.817 s slowest turn. On used 559,254 input tokens, 669,170 total tokens, $0.229579, and 0.043 s median / 6.250 s slowest turn.
- **Difference:** On saved 14.4% input and 13.7% cost overall. Identity pass^3 increased from 81.25% to 100% on the grounded check. The off arm surpassed the predicted 14/16 maximum. The unusual grounded sweep difference was +0.42 percentage points (95% interval −0.40 to +1.23). Other grounded strata stayed at 100%. Validation of the meaning of the reply is pending.
- **Verdict:** Use the cheaper `control.identity_notice=on` while combined quality remains unsettled. The grounded runs show that the workflow preserved exact approval and subsequent staff handoff. Reopen if the separately validated judge finds a defect or supported identity phrasings materially change.
- **Links:** results/pass5-identity-off/ and results/pass5-identity-on/.

## Pass 6 · Re-run the batch-plan verdict at the sized count

- **Pass:** 6. Re-measure Pass 1.
- **Owner:** Jingyu Huang (CNetID: jyhuang28).
- **Problem:** The batch planner failed all three original cases, but the release runtime now has proactive grounded completion.
- **Evidence:** Pass 1, `baseline-batch_questions-s02-73602d` trace lines 8 and 47. The original planned arm passed 0/3.
- **Why this fix:** Lecture 2 asks what additional observable state justifies a plan. Its validator and executor add failure paths when the fixed-first plan cannot resolve the inputs.
- **Prediction:** Plan off will pass at least 12/16 batch runs. Plan on will pass at most 8/16 and will produce more planner errors.
- **Arms:** `rerun6-plan-off` and `rerun6-plan-on`; change only `plan.batch`.
- **Held constant:** Same three historical fixtures, independent sandbox checks, incumbent Gemini 3.5 Flash-Lite, commit, policies and price sheet. Use one worker per arm, 16 sweeps, and 48 runs per arm. Keep grounded completion on and the identity notice off. A configuration enters the comparison frontier only if it passes at least 14 of 16 checks on every case.
- **Tasks and sweeps:** `tasks/ambiguous_question.yaml`, `tasks/batch_questions.yaml`, and `tasks/conceptual_question.yaml`; 16 sweeps per arm, k=3.
- **Results:** Off passed 48/48 (16/16 batch) with 321,215 total tokens, $0.124832 and 1.253 s median / 4.071 s slowest turn. On passed 32/48 (0/16 batch) with 272,972 total tokens, $0.156673 and 1.175 s median / 4.799 s slowest. All 16 planned batch runs ended at plan_rejected.
- **Difference:** On lost 16 checks, cost $0.031841 more, and reduced mean grounded pass^3 from 100% to 66.67%.
- **Verdict:** Confirm Pass 1. Keep `plan.batch=off`. The loop meets the minimum on every case and costs less.
- **Links:** results/rerun6-plan-off/ and results/rerun6-plan-on/.

## Pass 7 · Re-run tool loading at the sized count

- **Pass:** 7. Re-measure Pass 2.
- **Owner:** Jingyu Huang (CNetID: jyhuang28).
- **Problem:** Deferred loading increased the tool-definition bill in M2. Later registry and completion changes may change the number of catalogue lookups.
- **Evidence:** Pass 2, `m2-pass2-tools-all-batch_questions-s01-ba3497`. Deferred loading used 44.9% more input across the original 9-run arm.
- **Why this fix:** Lecture 3 tests if the surface sent per call offsets the extra routing calls. Measure both token bill and retained checks.
- **Prediction:** Both arms pass at least 42/48. Deferred loading uses at least 10% more input tokens than full loading.
- **Arms:** `rerun7-tools-all` and `rerun7-tools-deferred`; change only `tools.loading`.
- **Held constant:** Same three historical fixtures, independent sandbox checks, incumbent Gemini 3.5 Flash-Lite, commit, policies and price sheet. Use one worker per arm, 16 sweeps, and 48 runs per arm. Keep grounded completion on and the identity notice off. A configuration enters the comparison frontier only if it passes at least 14 of 16 checks on every case.
- **Tasks and sweeps:** `tasks/ambiguous_question.yaml`, `tasks/batch_questions.yaml`, and `tasks/conceptual_question.yaml`; 16 sweeps per arm, k=3.
- **Results:** Full passed 48/48 with 317,665 total tokens, $0.123088 and 1.297 s median / 3.921 s slowest turn. Deferred passed 47/48 with 581,473 total tokens, $0.208940 and 1.678 s median / 7.820 s slowest. The failed ambiguous case ended at the step limit.
- **Difference:** Deferred used 85.5% more input and cost $0.085852 more. It reduced mean grounded pass^3 from 100% to 93.75%.
- **Verdict:** Confirm Pass 2. Keep `tools.loading=all`. Full loading is cheaper and preserves the grounded checks.
- **Links:** results/rerun7-tools-all/ and results/rerun7-tools-deferred/.

## Pass 8 · Re-run restricted batch code calls at the sized count

- **Pass:** 8. Re-measure Pass 3.
- **Owner:** Jingyu Huang (CNetID: jyhuang28).
- **Problem:** Restricted code called fewer model turns but failed every original batch fixture. Earlier pilot quality has high uncertainty.
- **Evidence:** Pass 3, `m2-pass3-code-on-batch_questions-s01-eea955` trace lines 52 and 101. The original code path passed 0/3.
- **Why this fix:** Lecture 3 favors code calls only when deterministic intermediate work saves enough context with effects retained. Use the same business check to verify the continued effects.
- **Prediction:** Code off passes at least 12/16 batch runs. Code on passes at most 12/16 and uses less input on batch.
- **Arms:** `rerun8-code-off` and `rerun8-code-on`; change only `code_calls.batch`.
- **Held constant:** Same three historical fixtures, independent sandbox checks, incumbent Gemini 3.5 Flash-Lite, commit, policies and price sheet. Use one worker per arm, 16 sweeps, and 48 runs per arm. Keep grounded completion on and the identity notice off. A configuration enters the comparison frontier only if it passes at least 14 of 16 checks on every case.
- **Tasks and sweeps:** `tasks/ambiguous_question.yaml`, `tasks/batch_questions.yaml`, and `tasks/conceptual_question.yaml`; 16 sweeps per arm, k=3.
- **Results:** Off passed 48/48 (16/16 batch) with 326,262 total tokens, $0.126489 and 1.213 s median / 4.082 s slowest turn. On passed 32/48 (0/16 batch) with 392,640 total tokens, $0.190938 and 1.061 s median / 10.912 s slowest. The failing batch runs ended at the step limit (12), false finish (3) or spend cap (1).
- **Difference:** On lost 16 checks and cost $0.064449 more. Input across the three-case workload increased 14.7%. The batch case alone used 119,706 input tokens off and 167,643 on across 16 runs. Mean grounded pass^3 fell from 100% to 66.67%.
- **Verdict:** Confirm Pass 3. Keep `code_calls.batch=off`. The rerun reverses the old cost result and confirms the earlier correctness failure.
- **Links:** results/rerun8-code-off/ and results/rerun8-code-on/.
