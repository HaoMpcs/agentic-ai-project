# Judge development (not validated)

The rubric is a draft; there is no configured judge model, no collected labels and no acceptable performance claim yet. `eval/judge_runner.py` can score saved outputs after a model is pinned in `config.yaml`; each output is explicitly marked unvalidated. The runner requires a price line with source and read date for real models, records usage, and writes fake runs only under `results/_free/`. A partial output after an error is not a completed evaluation.

1. Select real saved outputs representing each rubric defect and sound refusals. One team member labels each output manually, with a one-line reason; do not use model-suggested labels.
2. Split examples, tuning and held-out test sets without mixing output IDs or source runs. If the rubric is ambiguous, revise it and relabel affected items before evaluation.
3. Pin the judge's model separately from the evaluated agent, as well as its prompt, rubric and settings. Any change requires a new version and validation.
4. Run the judge after the agent runs, on saved outputs. Store verdicts under `results/` and compare with held-out labels using `eval.judge_validation`. Both pass labels and fail labels are needed for TPR and TNR. Report both beside every judged result.
5. An output requiring the judge passes only if the environment check and judge both pass. A draft or missing judge must not be treated as release evidence. The current batch runner records these tasks as unscored; it does not yet run a judge.

The pinned-model, saved-verdict and held-out-validation approach is informed by Yani Wu's Assignment 7 judge work. That assignment used a different issue-triage task; its labels and scores are not evidence for this course assistant.
