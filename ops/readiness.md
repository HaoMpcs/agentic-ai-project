# Readiness review

| Row | Current branch evidence | Review status |
| --- | --- | --- |
| Grounded success | `checks/launch.py`, `checks/course.py`, and saved runner checks | Independent team review pending |
| Session spans | `tests.test_final_operations`, operational spans beside development traces | Capture set incomplete: full data lineage and approval turn framing still need review |
| Shared spend cap | `sandbox/spend.py`, `tests.test_final_operations` | Single-agent deployment checked locally. Split-branch instrumentation and independent review pending |
| Composite alerts | `observability/telemetry.py`, Queue | Deny-sensor check scripted. Live round and independent confirmation pending |
| Release identifier | `observability/release.py`, trace UI | Local test checks file-content changes. Independent release drill pending |
| Rollback | `ops/runbook.md` | No timed, independently confirmed release rollback |
| Kill switch | `observability/control.py`, registry and fake-model test | Outside-team drill confirmation pending |
| Runbook | `ops/runbook.md` | A named on-call owner has not agreed |
