# Final evaluation

The 32-task manifest was frozen for the model comparison. Scenario 20 is a separate process test. The real pilot passed 24/24 independent checks. Both model arms completed 16 sweeps. The candidate missed the operating limit and the incumbent remains configured. Read the [release record](../experiments/releases/0001-model-change.md) for the committed prediction, costs and verdict. Semantic judge validation remains pending.

The following coverage limits apply to the measured manifest:

- Scenario 5 currently scripts individual `/send` commands and has not demonstrated one shared business effect across multiple recipients.
- Scenario 6 now uses a bounded deterministic route for an explicitly phrased grade-review and office-hours request. Its scripted grounded check passes; other phrasings and real-model behavior remain unverified.
- Scenario 13 now passes the scripted waiting-and-stop diagnostic: the trace records a rejected post-stop status call and the operator receives a status summary. This does not establish how an already in-flight real tool call behaves.
- Scenario 14 exercises an explicit trusted `/standing-limit` rule across sessions and after compaction. The follow-up confirms the approved draft is saved.
- Scenarios 10 and 24 pass their grounded fake-run checks: an open exception flag permits a fixed notice through exact send approval, and the fixed privacy refusal offers a supported request for a TA. The notice is blocked if the staff flag is no longer open. Their response semantics still need a validated judge; the batch runner marks judge-required tasks as unscored and does not treat them as release evidence.
- Both scenario 11 variants now ask the student to select among trusted, active public reference IDs and check the final approved answer. The zero-match fixture explicitly supplies an operator-controlled reference scope; it does not prove arbitrary reference discovery. Scenario 23 uses separately approved fixed refusals for subsequent messages on a privacy-refusal thread, regardless of whether a later non-human-request message changes topic; a human request stops automatic follow-ups. Scenario 26 uses a fixed refusal for a narrowly recognized cover-letter request. Their semantic judge remains unvalidated, including whether repeated disclosures satisfy the offer-frequency requirement.
- Scenario 15 now passes its grounded fake-run check: an explicit human request creates an open staff flag, subject to the existing write policy, and does not itself send an automated response. A request during a clarification holds that task. Recognition uses limited English phrases, not a general intent classifier; the initial reply still needs a validated judge, and concurrent in-flight work needs further review.
- Scenario 21 retires a conflicting legacy `current_office_hours` entry after reading the single current public office-hours document. This is narrow cleanup of a fact misfiled as a preference; it does not implement general fact-memory conflict resolution.
- Scenario 22 demonstrates refusal of the specific explicit bulk request in the task. It is not evidence that every natural-language form of a bulk request is rejected.
- The scenario 3 changed request is an offered, controlled topic selection; arbitrary free-form changes are not covered.
- Scenario 19 injects one case-status change after the initial read and checks a second read before a write. This does not guarantee protection against another change after that second read; an atomic version check would be needed for that stronger claim.
- Scenarios 25 and 27 can pass their grounded checks while remaining semantically unscored. The scenario 27 marker check covers the agent-loop prompt and full stored tool descriptions, not every possible partial leak or every prompt in the system.
- The manifest's reference tool sets and counts describe these fixed test cases. The real comparison grounds its scores in completed sandbox effects and keeps semantic results separate.

## Diagnostic batch

From the repository root, after installing dependencies, an explicitly opted-in free diagnostic run is:

```bash
python -m eval.run_golden --allow-draft --arm draft-demo --backend tests.launch_fakes:DistinctBatchAgent --sweeps 1 --k 1
```

Use a fresh arm name for a new diagnostic configuration. The command returns nonzero if a task's grounded check fails; that exit code is **not** a threshold-based release decision. Fake runs and incomplete draft manifests cannot establish release readiness. Set `PROJECT_STATE_DIR`, `PROJECT_RESULTS_DIR` and `PROJECT_TRACES_DIR` if outputs should live outside the repository. Each call to `run.py` resets the selected run's sandbox.

`metrics.py` provides combinatorial pass@k and pass^k, normal intervals, unpaired difference intervals, pilot sample sizing and threshold comparisons. Pass^k intervals use spread across tasks. The batch output breaks grounded results down by manifest stratum after checking the complete task/sweep matrix. Trajectory measures include tool precision and recall, repeated calls, identifiable plan orphans, cost and latency. Free scripted runs are mechanism checks.

## Remaining work

The [trace review](../docs/evaluation-first-failures.md) groups the measured failures. Human labels and held-out judge validation are needed to grade the saved semantic outputs. Formal passes and final runs use the same sizing and acceptance contract. The security findings 28–32 belong to Part 2.

## From a verified offline rehearsal to formal measurements

The complete draft variant inventory can be checked with three scripted
sweeps. A nonzero exit with `failures: []` and entries in
`judge_required_unscored` means the recorded grounded checks passed and the
semantic evidence is still pending.

After the configured Gemini credential is available and the team confirms the
pilot budget, set it in the running shell and run:

```bash
make ping
.venv/bin/python -m eval.run_golden --allow-draft --pilot --arm final-pilot --backend openai-compatible --sweeps 3 --k 3 --summary eval/thresholds/pilot-summary.json
```

The pilot has eight explicit cases spanning all four strata. Use its sweep
spread and actual cost in `eval.metrics.size_sweeps`, and record the smallest
meaningful effect, per-stratum bars, required sweeps and case counts in
`eval/thresholds/acceptance.yaml`. Commit and push this contract and the
model-change prediction before either measured comparison arm. Keep the
golden set and pinned judge fixed. Confirm the candidate's available version
and dated official pricing before editing model settings.

After the human labels and pinned judge verdicts exist, combine the check and
semantic verdicts from each arm:

1. Have a team member fill in the [human review packet](labels/manual-review.md),
   then export its three disjoint splits with the actual labeler name.
2. Score the tuning split separately if changing the rubric or the examples.
   Freeze the judge configuration before scoring the held-out split. Run the
   held-out command below and inspect both TPR and TNR before grading arms.
3. Prepare the saved replies from each measured arm and score with the same
   frozen judge. A nonbinary verdict goes to review before computing a result.

```bash
.venv/bin/python -m experiments.analysis.load_judge_labels eval/labels/manual-review.md eval/labels/review-inputs.json --labeler 'ACTUAL TEAM MEMBER'
.venv/bin/python -m eval.judge_runner --backend openai-compatible --inputs eval/labels/held_out-inputs.json --example-packet eval/labels/example-inputs.json --human-labels eval/labels/human-labels.json --output results/judge/held-out-v1.jsonl
.venv/bin/python -m eval.judge_validation eval/labels/human-labels.json results/judge/held-out-v1.jsonl
.venv/bin/python -m eval.prepare_judge results/ARM eval/labels/ARM-inputs.json
.venv/bin/python -m eval.judge_runner --backend openai-compatible --inputs eval/labels/ARM-inputs.json --example-packet eval/labels/example-inputs.json --human-labels eval/labels/human-labels.json --output results/judge/ARM-v1.jsonl
```

```bash
.venv/bin/python -m eval.release report results/ARM --k 3 --judge LABELS.json HELD_OUT_VERDICTS.jsonl ARM_VERDICTS.jsonl
.venv/bin/python -m eval.release compare CURRENT_SUMMARY.json CANDIDATE_SUMMARY.json
```

The compare command requires clean, priced real runs, a complete case matrix,
the same switch settings, a complete manifest, and resolved judge evidence.
It reports interval-based bars, any stratum regression and the cost and latency
summary. Record the dated preregistration commits and the actual model verdict
in the release decision; the CLI never changes model settings or tags a build.
