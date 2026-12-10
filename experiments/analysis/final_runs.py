"""Summarize final arms by scenario and count the preregistered repair signals."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
from statistics import median

from eval.metrics import pass_all_k, pass_at_k
from harness import records
from harness.trace import read_trace


def inspect_arm(folder, k):
    rows = records.read(folder)
    valid = [r for r in rows if records.finished(r)]
    if not valid:
        return {"completed": 0, "unfinished": len(rows)}
    counts = Counter()
    tasks = defaultdict(list)
    failure_rows = []
    for run in valid:
        task = run["task"]
        tasks[task].append(run)
        trace = folder / f'{run["run_id"]}.trace.jsonl'
        lines = read_trace(trace)
        last_write = None
        first_cause = None
        blocked_precheck = False
        for number, event in enumerate(lines, 1):
            kind = event["type"]
            if kind == "tool_call" and event.get("name") == "course_create_reply":
                if not event.get("is_error"):
                    last_write = number
                elif "Unsupported text" in str(event.get("output")):
                    blocked_precheck = True
                    if first_cause is None:
                        first_cause = (number, "source_check_rejected")
            elif kind == "approval_execution" and blocked_precheck and event.get("status") == "blocked":
                counts["approval_rejected_draft"] += 1
            elif kind == "end" and event.get("terminal_reason") == "session_spend_cap":
                counts["cap_after_draft" if last_write is not None else "cap_before_draft"] += 1
                if first_cause is None:
                    first_cause = (number, "session_spend_cap")
            elif kind == "grounded_early_finish":
                counts["grounded_early_finishes"] += 1
        if not run["passed"]:
            failure_rows.append({"id": run["run_id"], "case": task, "check": run["check"]["reason"],
                                 "first_cause": first_cause})
    turns = [value for run in valid for value in run.get("turn_latency_s", [])]
    return {
        "model": sorted({r["model"] for r in valid}), "versions": sorted({r["commit"] for r in valid}),
        "completed": len(valid), "unfinished": len(rows) - len(valid), "passes": sum(r["passed"] for r in valid),
        "tokens": {k: sum(r["tokens"][k] for r in valid) for k in ("input", "output", "cache_read", "total")},
        "usd": sum(r["cost_usd"] for r in valid), "usd_per_task_run": sum(r["cost_usd"] for r in valid) / len(valid),
        "turn_s": {"median": median(turns) if turns else None, "slowest": max(turns, default=None)},
        "repair_counts": dict(counts), "failure_rows": failure_rows,
        "per_case": {task: case_stats(group, k) for task, group in sorted(tasks.items())},
    }


def case_stats(rows, k):
    n, passes = len(rows), sum(r["passed"] for r in rows)
    return {"runs": n, "passes": passes, "grounded_pass_at_k": pass_at_k(n, passes, k) if n >= k else None,
            "grounded_pass_all_k": pass_all_k(n, passes, k) if n >= k else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arms", nargs="+", type=Path)
    parser.add_argument("--k", default=3, type=int)
    args = parser.parse_args()
    print(json.dumps({path.name: inspect_arm(path, args.k) for path in args.arms}, indent=2))


if __name__ == "__main__":
    main()
