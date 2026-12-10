# Launch decision

**No-go as of December 10, 2026.** The synthetic TA app runs and the incumbent
model remains configured. The candidate exceeded the preregistered slowest-turn
limit. The launch gate still needs validated semantic scores, measured
improvement verdicts, complete register evidence and independently confirmed
readiness. No final release has been tagged.

| Evidence | Current result | What would reopen the decision |
| --- | --- | --- |
| Golden set | Incumbent 504/512 grounded, candidate 459/512. Two scenario-20 restart tests pass separately. [Case results](evaluation-model-comparison.md) | A frozen post-pass build repeats the sized sweeps and produces joined environment and judge scores for every required case. |
| Prespecified bars | All three measured incumbent operating limits met in the comparison. Candidate slowest turn 45.025 s exceeded 45 s. The combined launch and stratum quality bars are unresolved. [Thresholds](../eval/thresholds/acceptance.yaml) | Each required combined quality interval clears its lower bar and all operating limits are met on the tagged build. |
| Model change | Hold. A 16-sweep unusual-task grounded regression and the missed operational limit support retaining the incumbent. [Release record](../experiments/releases/0001-model-change.md) | A candidate meets the quality and operational bars with no significant stratum regression. |
| Judge | Saved-output rubric and pinned version are ready. Nine case shapes need independent semantic grades. [Human review packet](../eval/labels/manual-review.md) | A team member labels the split by hand, held-out TPR and TNR clear the discrimination rule, and the pinned judge grades saved outputs. |
| Security | Course-record scope, exact approval and preference provenance have defensive tests. [Risk register](risk-register.md) | Owners review the register and demonstrate each stated control with scoped evidence. |
| Operations | Automated local rollback and kill-switch rehearsal kept the first draft and blocked later effects. Recorded replay identifies a real cap failure. [Readiness review](../ops/readiness.md) | A person outside the team confirms the timed drill, and the team runs two blind rounds with dates, evidence and postmortems. |
| Improvement loop | Two new 512-run-per-arm comparisons favored grounded early completion and a reviewed identity workflow on cost. Three 48-run-per-arm historical re-runs confirmed the milestone switches. [Ledger](../experiments/LEDGER.md) | Run the frozen final configuration and grade its saved semantic outcomes. |

The release compares fixed sandbox tasks. It can detect failures on those
tasks and cannot estimate risk under arbitrary outside traffic. The report
and scenario video should show any remaining failures with their run IDs.
