# Human labels

No labels have been collected yet. Store manually labelled saved outputs with unique output and source-run identifiers, `example`, `tuning`, or `held_out` split, a boolean human pass/fail label, the human labeler and a one-line evidence-based reason. Keep splits separate by source run. Do not record synthetic tests as human annotations or let a model suggest labels.

Export packets from a saved pilot or development arm with
`python -m eval.prepare_judge ARM_FOLDER OUTPUT.json`. The export contains
observations and no suggested labels. A team member checks the record and
enters `id`, `run_id`, `split` (example, tuning or held_out), `human_pass`
(Boolean), `reason`, and `labeler`. Run `eval.judge_runner` on separate
held-out and release-candidate packet files using the same pinned model.
An unresolved judge verdict needs review. Release summaries accept a judge
only when held-out TPR/TNR show useful discrimination.
