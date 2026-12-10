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
- **Results:** pending
- **Difference:** pending
- **Verdict:** pending
- **Links:** results/pass4-grounded-off/ and results/pass4-grounded-on/.
