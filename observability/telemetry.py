"""Content-free operational spans alongside the harness's development trace."""
from hashlib import sha256
from uuid import uuid4

from harness import runtime
from harness.trace import SessionTrace, read_trace
from observability.release import identifier

FIELDS = {
    "end": ("terminal_reason",),
    "turn_boundary": ("channel", "phase", "latency_s"),
    "environment_outcome": ("verified", "effect_count", "pending", "sent", "flagged"),
    "plan": ("version", "revision"),
    "plan_outcome": ("step", "passed"),
    "plan_checkpoint": ("name", "passed"),
    "context_assembled": ("purpose", "estimated_tokens", "budget_tokens", "compacted"),
    "model_call": ("step", "purpose", "model", "latency_s", "cost_usd"),
    "mcp_request": ("method", "tool"),
    "tool_call": ("id", "step", "name", "is_error", "error_class", "latency_s", "attempts"),
    "routing": ("route", "use_case"),
    "policy_decision": ("tool", "decision", "column", "action_class"),
    "outside_observation": ("source", "message_id", "thread_id"),
    "memory_read": ("records", "before_model"),
    "memory_write": ("memory_kind",),
    "approval_decision": ("approved",),
    "approval_execution": ("status",),
    "write_verification": ("confirmed", "effect_id"),
    "write_resolution": ("name", "verdict"),
    "run_stop": ("command",),
    "ops_kill_switch": ("tool",),
    "ops_spend_cap": ("tokens", "ceiling", "reason"),
}


class OperationalTrace(SessionTrace):
    def write(self, record):
        super().write(record)
        kind = record.get("type")
        if kind in FIELDS:
            fields = {name: record[name] for name in (*FIELDS[kind], "control_run_id") if name in record}
            # Unknown tool and model-supplied call/step identifiers can contain
            # arbitrary text. Keep a stable reference rather than copying it.
            if kind in ("tool_call", "mcp_request", "policy_decision", "ops_kill_switch"):
                for name in ("id", "name", "tool"):
                    if name in fields:
                        value = str(fields[name])
                        if name == "id" or not value.startswith(("course_", "operator_")) or len(value) > 64:
                            fields[name] = "sha256:" + sha256(value.encode()).hexdigest()
            if kind == "model_call":
                fields["prompt_tokens"] = record["usage"]["prompt_tokens"]
                fields["output_tokens"] = record["usage"]["output_tokens"]
            self.spans.write({"type": kind, "span_id": uuid4().hex[:16], "release_id": identifier(),
                              "content": "off", **fields})


def trace(session_id):
    development = runtime.trace(session_id)
    writer = OperationalTrace(development.path, development.session_id, development.run_id)
    writer.spans = SessionTrace(development.path.with_name(
        development.path.name.removesuffix(".trace.jsonl").removesuffix(".jsonl") + ".spans.jsonl"),
        development.session_id, development.run_id)
    return writer


def alerts(paths):
    """Compare the last ten operator sessions with the preceding ten."""
    available = sorted(paths, key=lambda path: (path.stat().st_mtime, path.name))
    recent, baseline = available[-10:], available[-20:-10]
    latest = [event for path in recent for event in read_trace(path)]
    previous = [event for path in baseline for event in read_trace(path)]
    denials = lambda events: sum(e["type"] == "policy_decision" and e.get("decision") == "deny" for e in events)
    out = []
    if len(recent) == len(baseline) == 10 and denials(previous) and not denials(latest):
        out.append({"id": "deny-sensor", "summary": "Policy denials fell to zero while sessions continued.",
                    "first_action": "Check that a controlled denial appears in telemetry before reopening the queue."})
    errors = [event for event in latest if event["type"] == "tool_call" and event.get("is_error")
              and event.get("error_class") in ("transient", "internal", "ambiguous")]
    if len(errors) >= 3 and any(e.get("latency_s", 0) >= 1 for e in errors):
        out.append({"id": "tool-health", "summary": "Tool errors rose and an affected call took at least a second.",
                    "first_action": "Hold the affected tasks and inspect the slow tool's spans and receipts."})
    if any(e["type"] == "ops_spend_cap" for e in latest) and sum(e["type"] == "model_call" for e in latest) >= 5:
        out.append({"id": "spend", "summary": "A session hit its spend barrier during sustained model use.",
                    "first_action": "Inspect repeated calls and reconcile unresolved provider requests."})
    return out
