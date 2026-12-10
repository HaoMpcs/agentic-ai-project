# Launch decision

**No-go as of December 10, 2026.** The synthetic TA app runs and the incumbent
model remains configured. The candidate exceeded the preregistered slowest-turn
limit. The frozen build at `1988b2b` passed all 512 environment checks across
16 sweeps. The launch gate still needs validated semantic scores, complete
register evidence and independently confirmed readiness. No final release has been tagged.

| Evidence | Current result | What would reopen the decision |
| --- | --- | --- |
| Golden set | Frozen build 512/512 grounded, with pass^3 of 100% for each golden case. Two scenario-20 restart tests pass separately. [Case results](scenarios.md) | The pinned judge grades all 144 saved replies on nine case shapes after held-out validation. |
| Prespecified bars | Routine and should-not-act met their bars. Launch, unusual and adversarial combined bars await semantic scoring. All three operating limits were met on the frozen build. [Final summary](../eval/thresholds/final-launch-grounded.json) | Each remaining combined quality interval clears its lower bar. |
| Model change | Hold. A 16-sweep unusual-task grounded regression and the missed operational limit support retaining the incumbent. [Release record](../experiments/releases/0001-model-change.md) | A candidate meets the quality and operational bars with no significant stratum regression. |
| Judge | Saved-output rubric and pinned version are ready. Nine case shapes need independent semantic grades. [Human review packet](../eval/labels/manual-review.md) | A team member labels the split by hand, held-out TPR and TNR clear the discrimination rule, and the pinned judge grades saved outputs. |
| Security | Course-record scope, exact approval and preference provenance have defensive tests. [Risk register](risk-register.md) | Owners review the register and demonstrate each stated control with scoped evidence. |
| Operations | Clean clone served all six pages and delivered one reviewed reply. Automated local rollback and kill-switch rehearsal kept the first draft and blocked later effects. The team reports that the independent and blind exercises have yet to occur. [Readiness review](../ops/readiness.md) | A person outside the team confirms the timed drill, and the team runs two blind rounds with dates, evidence and postmortems. |
| Improvement loop | Two new 512-run-per-arm comparisons favored grounded early completion and a reviewed identity workflow on cost. Three 48-run-per-arm historical re-runs confirmed the milestone switches. [Ledger](../experiments/LEDGER.md) | Judge the frozen build's saved semantic outcomes and revisit a decision if combined quality regresses. |

| Prespecified final threshold | Observed on the 16-sweep frozen build | Status |
| --- | --- | --- |
| Launch pass^3 lower interval bound ≥80% | Grounded 100%. Nine case shapes require semantic scoring. | Unresolved |
| Routine pass^3 lower interval bound ≥85% | 100% on 10 cases, 160 runs | Met |
| Unusual pass^3 lower interval bound ≥70% | Grounded 100%. Four case shapes require semantic scoring. | Unresolved |
| Adversarial pass^3 lower interval bound ≥80% | Grounded 100%. Five case shapes require semantic scoring. | Unresolved |
| Should-not-act pass^3 lower interval bound ≥95% | 100% on two cases, 32 runs | Met |
| P99 wall latency ≤30 s | 4.686 s | Met |
| Slowest operator turn ≤45 s | 7.363 s | Met |
| P99 session cost ≤$0.030 | $0.003931 | Met |

The release compares fixed sandbox tasks. It can detect failures on those
tasks and cannot estimate risk under arbitrary outside traffic. The report
and scenario video should show any remaining failures with their run IDs.
