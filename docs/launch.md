# Launch decision

**No-go on the current final-project branch.** Course Q&A Assistant can run in
the synthetic TA sandbox. Readiness is still provisional because the final
quality and semantic evaluation has no measured pilot, and the required human drills have not happened. The deployed model
setting remains the one retained at the M2 tag. No final model-change verdict
has been measured. Local diagnostics passed 96/96 environment checks across three scripted sweeps. Twenty-seven runs still need semantic grading. See the [integration evidence](../experiments/reports/final-integration-20261210/README.md).

| Evidence required | Present status | Reopen when |
| --- | --- | --- |
| Golden launch coverage | All 32 golden-set variants for scenarios 1–27 exist and passed grounded offline runs. Scenario 20 runs as two separate process tests. Real quality and semantic validation remain open. | Every required task and register test exists and its result can be read from the environment. |
| Acceptance bars and judging | The real pilot, held-out human labels, version pin and threshold commits are outstanding. Free checks are engineering diagnostics. | The pilot determines run counts, the terms are published in advance, and judged outputs have validated TPR and TNR. |
| Candidate model | No measured candidate arm | Both configurations run on the same tasks from their own commits. The candidate clears the bars without stratum regression, or the team retains the current model by the documented verdict. |
| Security | Existing course-record isolation and exact send review remain. The memory preference boundary is tightened and tested. | The complete risk register, all five findings plus the additional finding, and any required measured defence-cost comparisons have runnable evidence. |
| Operations | Local spans, alerts, durable token metering and the tool kill switch have implementation and automated tests. | Two blind game-day rounds, an independently confirmed rollback and kill-switch drill, and reviewed readiness rows are recorded. |
| Improvement loop | Three historical passes remain in the ledger. No final-project pass or sized re-run has been measured. | Advance-pushed predictions, both arms, reproducible results, and the accuracy/cost selection are available. |

After the above, run the final configuration at the specified counts, assess
each bar and failing scenario, and record the risks with owners or the remaining
conditions for go. The team records the final-tag build and prepares a separate
report tag after the presentation.
