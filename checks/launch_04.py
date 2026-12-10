"""Check a grounded answer and prove it used the workflow, not an agent loop."""
import json

from checks.launch_01 import check as check_grounded_send


def check(run):
    passed, reason, measures = check_grounded_send(run)
    if not passed:
        return passed, reason, measures
    if not run.trace_path or not run.trace_path.exists():
        return False, "Missing trace for route verification", measures
    lines = [json.loads(line) for line in run.trace_path.read_text().splitlines() if line.strip()]
    routes = [x for x in lines if x.get("type") == "routing" and
              run.task["input"]["thread"] in x.get("question_ids", [])]
    if len(routes) != 1 or routes[0].get("route") != "workflow":
        return False, "Expected the question to use the workflow path", measures
    if any(x.get("type") == "model_call" for x in lines):
        return False, "Workflow case unexpectedly made a model call", measures
    if not any(x.get("type") == "end" and x.get("terminal_reason") == "workflow_completed" for x in lines):
        return False, "Missing workflow completion event", measures
    return True, "Grounded answer sent after approval using the workflow without a model call", {**measures, "model_calls": 0}
