# Course Q&A Assistant incident runbook

Scope: a local TA sandbox with synthetic records and the Console, Threads,
Approvals, Queue and Traces pages. A course-staff operator is the incident
commander until the team records an agreed on-call owner.

| Time | Action | Evidence |
| --- | --- | --- |
| 0–5 min | Freeze automatic dispatch. In the trusted process's `PROJECT_STATE_DIR` (default `state/`), create `tool-dispatch.disabled`. Stop assigning new work and hold approvals. | Open Queue and Traces. A fresh attempt must stop at `ops_kill_switch` with no new effect. An existing dispatch may finish, so verify its receipt. |
| 5–20 min | Scope by source. Find the affected thread/message ID in `outside_observation` spans and corresponding development traces. Locate confirmed writes in the saga journal and thread store. Search `memory.sqlite3` by `source_id`, never by student name alone. | Enumerate affected session IDs, release IDs, actions, and unanswered charge reservations. Preserve original logs and state before changing either. |
| 20–35 min | Assess the recipients and durable effects. Compare course records and channel receipts against approvals, policy decisions and deployment evidence. | Mark confirmed / absent / unresolved. A green agent summary supplies no additional evidence. |
| 35–50 min | Remediate. Supersede any affected memory rows by exact source within a SQLite transaction after taking a backup and having the operator review the selected rows. Compensate reversible effects where staff approves. Roll back code using the approved prior full release in a separate checkout, starting with the affected session paused. | Preserve the previous and replacement file hashes. Compare operational spans on the prior build and verify one grounded smoke case. Reconcile provider charges before resuming a held request. An outside message cannot be recalled. |
| 50–60 min | Write the timeline, causes, evidence and decisions. Unfreeze only after another person checks the containment and a grounded clean smoke result. | Record who approved recovery, remaining risks, and a timestamp for the next review. |

The local marker persists across `make serve` and is outside model tools. To
resume, the trusted operator removes it only after verification. Manual human
work is governed by the operator's own authority and is separate from automated
dispatch. The operations implementation serializes provider calls per session
at the spend barrier. One in-flight completion can exceed the accounted token
ceiling. An unresolved charge prevents further calls in that session.

A rollback is a deployment operation, separate from the console's `/rollback`
for owned domain effects. The rollback and kill-switch drills need a timed
record and a verifier outside the team. The automated tests are rehearsal
evidence only.
