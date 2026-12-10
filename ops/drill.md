# Deployment drill record

The local kill switch is a file in the configured sandbox state directory.
In an isolated rehearsal, from the project root:

```bash
.venv/bin/python -m observability status
.venv/bin/python -m observability kill
# On the Console, submit the same safe synthetic request. Verify the stop in
# Traces and confirm the sandbox has no new effect rows or channel receipts.
.venv/bin/python -m observability resume
```

For release rollback, keep the current runtime and state snapshot, stop the
serving process, and start an approved earlier checkout with `make serve`
using the verified sandbox copy. Compare release IDs and verify that a grounded
deadline case is correct before reopening the original queue. Confirm the
earlier build understands the saved state schema before using it on any live
state. Do not confuse release rollback with the console's effect compensation.

| Drill | Date/time | Time to verify | Result and trace | Outside-team witness |
| --- | --- | --- | --- | --- |
| Local dispatch kill | Pending live exercise | Pending | Automated block/unblock check exists | Pending |
| Prior release rollback | Pending live exercise | Pending | Content-identity unit test exists | Pending |

## Automated rehearsal, December 10

The [machine record](automated-drill.json) records an actual localhost
rehearsal on the candidate and incumbent checkouts with a fresh synthetic
sandbox. The operator marker blocked a new task without changing the count
of pending effects. After restoring the incumbent checkout with
`make serve`, the original draft remained, a new clarification waited on
the student, and the release identifier changed. This verifies the
mechanism using scripted traffic. A person outside the team still needs to
witness the course drill.

The same release week has a [read-only recorded replay](recorded-replay.json)
of the long case that reached the spend ceiling after its draft existed.
Regenerate it with:

```bash
.venv/bin/python ops/replay_timeline.py results/release-current/release-current-launch_18_long_case-s02-4ef646.trace.jsonl
```

The replay links the recorded draft and terminal states without running the
model or dispatching calls. It supports diagnosis; it is not a new live
execution or a blinded team game-day round.
