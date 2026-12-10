# Game-day round N postmortem

Fill this after the responders have contained the fault. Save a separate
`round-N-postmortem.md` for each conducted round. Refer to synthetic record
and trace IDs. Record timestamps with timezone using one clock.

| Event | Observed time | Evidence |
| --- | --- | --- |
| SHA-256 commitment pushed | | Commit and checksum file |
| Fault planted | | Fault file and release ID |
| First detection | | Alert or trace span |
| Containment verified | | Stop, rollback or held queue, with sandbox readback |
| Fault fixed | | Fix commit and grounded smoke case |

**Breaker, responders and recorder.**

**Impact and scope.** List affected session IDs, source references and
durable effects. State what a sandbox read established.

**Time to detect and contain.** Subtract the planted time from each observed
timestamp. Identify the first signal and the actions it prompted.

**Recorded replay.** State the run ID, saved trace and first event that
confirmed the failure. Record what the replay can establish.

**Checkpoint re-execution.** State the checkpoint and release IDs, whether
the failure reproduced and which event or effect differed.

**Reason and follow-up.** Describe the cause, any blind spot in the alerts or
capture set, and each corrective action with its owner and commit.
