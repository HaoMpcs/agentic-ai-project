# Readiness review

| Row | Current branch evidence | Review status |
| --- | --- | --- |
| Grounded success | `checks/launch.py`, `checks/course.py`, and saved runner checks | Independent team review pending |
| Session spans | `tests.test_final_operations`, operational spans beside development traces | Capture set incomplete: full data lineage and approval turn framing still need review |
| Shared spend cap | `sandbox/spend.py`, `tests.test_final_operations` | Single-agent deployment checked locally. Split-branch instrumentation and independent review pending |
| Composite alerts | `observability/telemetry.py`, Queue | Deny-sensor check scripted. Live round and independent confirmation pending |
| Release identifier | `observability/release.py`, trace UI | Local test checks file-content changes. Independent release drill pending |
| Rollback | [Automated rehearsal](automated-drill.json) restored the incumbent and preserved the existing draft in 0.677 s, including the smoke check | Outside-team confirmation pending |
| Kill switch | [Automated rehearsal](automated-drill.json) stopped dispatch in 0.020 s and kept one durable effect | Outside-team confirmation pending |
| Runbook | `ops/runbook.md` | A named on-call owner has not agreed |
