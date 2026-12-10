"""Reconstruct recorded course effects from a saved development trace.

This replay is read-only: it neither calls the model nor dispatches tools.
Rerun the original manifest task separately when checking a restored release.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


WRITE_TOOLS = {"course_create_reply", "course_create_flag", "course_send_reply", "course_compensate_effect"}


def reconstruct(trace_path):
    effects: dict[str, dict] = {}
    calls = []
    terminal = []
    checks = []
    for number, line in enumerate(trace_path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        event = json.loads(line)
        kind = event.get("type")
        if kind == "tool_call":
            name = event.get("name")
            calls.append({"line": number, "tool": name, "error": event.get("error_class") if event.get("is_error") else None})
            if name not in WRITE_TOOLS or event.get("is_error"):
                continue
            output = event.get("output", {})
            data = json.loads(output) if isinstance(output, str) else output
            effect = data.get("effect", {}) if isinstance(data, dict) else {}
            if effect.get("id"):
                effects[effect["id"]] = {"question": effect.get("question_id"),
                                         "status": effect.get("status"), "line": number}
        elif kind == "end":
            terminal.append({"line": number, "reason": event.get("terminal_reason")})
        elif kind == "run_end":
            checks.append({"line": number, "passed": event.get("passed"),
                           "outcome": event.get("outcome")})
    return {"trace": str(trace_path), "recorded_effects": effects, "terminal_events": terminal,
            "recorded_grounded_check": checks, "tool_call_count": len(calls),
            "first_recorded_tool_error": next((call for call in calls if call["error"]), None)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    print(json.dumps(reconstruct(args.trace), indent=2))


if __name__ == "__main__":
    main()
