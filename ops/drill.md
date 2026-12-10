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
