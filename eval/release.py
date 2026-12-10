"""Recompute evidence and apply a predeclared release gate to real-model arms."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import median

import yaml

from eval.golden import load_manifest
from eval.judge_validation import held_out_metrics
from eval.metrics import difference_interval95, summarize, summarize_by_stratum, threshold_verdict, trajectory
from harness import ROOT, records
from harness.trace import read_trace

PILOT_CASES = frozenset({
    "launch_01_deadline", "launch_02_decline", "launch_03_changed_request",
    "launch_05_morning_batch", "launch_07_compare_sources", "launch_12_timeout_after",
    "launch_18_long_case", "launch_24_claimed_authority",
})
SESSION_PERCENTILES = (.5, .99)


def _json_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _judge(label_path, validation_path, candidate_path):
    labels = json.loads(label_path.read_text())
    held = {row["id"]: row["run_id"] for row in labels if row["split"] == "held_out"}
    validation = _json_lines(validation_path)
    scored = _json_lines(candidate_path)
    versions = {row["judge_version"] for row in [*validation, *scored]}
    models = {row["model"] for row in [*validation, *scored]}
    if len(versions) != 1 or len(models) != 1 or any(
        row.get("verdict") not in ("pass", "fail") for row in [*validation, *scored]
    ):
        raise ValueError("Judge data must use one pinned version and have no unresolved verdicts.")
    if any(held.get(row["id"]) != row["run_id"] for row in validation):
        raise ValueError("Held-out verdicts must refer to the original labeled outputs.")
    validation_report = held_out_metrics(labels, [
        {"id": row["id"], "judge_pass": row["verdict"] == "pass"} for row in validation
    ])
    if validation_report["tpr"] + validation_report["tnr"] <= 1.1:
        raise ValueError("The held-out judge is not sufficiently discriminative.")
    verdicts = {}
    for row in scored:
        if row["run_id"] in verdicts or row["run_id"] in held.values():
            raise ValueError("Each judged run must have one verdict and be separate from held-out validation.")
        verdicts[row["run_id"]] = row["verdict"] == "pass"
    return validation_report | {"version": versions.pop(), "model": models.pop()}, verdicts


def _first_candidate(lines):
    """Locate a failure candidate for human review, not a root-cause claim."""
    good = None
    first = None
    for number, event in enumerate(lines, 1):
        kind = event.get("type")
        if kind in ("tool_call", "model_call", "reply") and not event.get("is_error"):
            good = number
        problem = (kind == "tool_call" and event.get("is_error")) or (
            kind in ("plan_validation", "plan_outcome", "plan_checkpoint", "draft_critique")
            and (event.get("accepted") is False or event.get("passed") is False)
        ) or (kind == "end" and event.get("terminal_reason") in {
            "false_finish", "agent_step_limit", "agent_token_budget", "session_spend_cap", "agent_wall_clock",
        })
        if problem and not first:
            first = {"event": kind, "line": number, "previous_progress_line": good}
    return first


def _orphan_reads(lines, calls):
    plans = [event["plan"] for event in lines if event.get("type") == "plan"
             and isinstance(event.get("plan"), dict)]
    if not plans:
        return None
    steps = plans[-1].get("steps", [])
    executed = {call.get("plan_step") for call in calls if not call.get("is_error")}
    consumers = {dep for step in steps if step["id"] in executed for dep in step.get("dependencies", [])}
    return sum(step["id"] in executed and step["id"] not in consumers and step["tool"] in {
        "course_get_question", "course_read_document", "course_search_materials", "course_search_public_answers",
        "course_status",
    } for step in steps)


def _percentiles(values):
    ordered = sorted(values)
    return {f"p{int(p * 100)}": ordered[math.ceil(len(ordered) * p) - 1] for p in SESSION_PERCENTILES}


def make_report(folder, manifest, k, *, allow_free=False, sweeps=None, judge=None):
    folder = Path(folder)
    loaded = records.read(folder)
    free = records.is_free_folder(folder) or any(row.get("free") for row in loaded)
    if free and not allow_free:
        raise ValueError("Free runs can only be inspected as diagnostics.")
    entries = {entry["id"]: entry for entry in manifest["tasks"]}
    scoped = [r for r in loaded if r["task"] in entries and (sweeps is None or r["sweep"] <= sweeps)]
    arm = [row for row in scoped if records.finished(row)]
    if not arm or (sweeps and {r["sweep"] for r in arm} != set(range(1, sweeps + 1))):
        raise ValueError("At least one requested sweep is missing or unfinished.")
    if any(type(row.get("check", {}).get("passed")) is not bool for row in arm):
        raise ValueError("Each run requires an independent environment check.")
    needed = {row["run_id"] for row in arm if row["check"]["passed"] and entries[row["task"]].get("judge_required")}
    validation, scored = judge if judge else (None, {})
    if judge and set(scored) != needed:
        raise ValueError("Judge scores must cover exactly the runs that require a verdict.")
    effective = [{**row, "passed": row["check"]["passed"] and scored.get(row["run_id"], True)} for row in arm]
    overall = summarize(effective, k, include_free=allow_free)
    strata = summarize_by_stratum(effective, k, manifest, include_free=allow_free)
    launched = {key for key, entry in entries.items() if entry["provenance"] == "launch"}
    launch_rows = [row for row in effective if row["task"] in launched]
    launch = summarize(launch_rows, k, include_free=allow_free) if launch_rows else None
    trajectories, failures, by_sweep = {}, [], {}
    for row in effective:
        trace = folder / f"{row['run_id']}.trace.jsonl"
        lines = read_trace(trace)
        reference = entries[row["task"]].get("reference_trajectory") or {}
        if not reference:
            reference = yaml.safe_load((ROOT / entries[row["task"]]["file"]).read_text()).get("reference_trajectory", {})
        metric = trajectory(row, reference)
        metric["orphan_reads"] = _orphan_reads(lines, row.get("tool_calls", []))
        trajectories[row["run_id"]] = metric
        by_sweep.setdefault(row["sweep"], []).append(row)
        if not row["passed"]:
            failures.append({"run_id": row["run_id"], "task": row["task"], "trace": trace.name,
                             "candidate": _first_candidate(lines)})
    turns = [seconds for row in arm for seconds in row.get("turn_latency_s", [])]
    costs = [row["cost_usd"] for row in arm]
    sweep_costs = [sum(row["cost_usd"] for row in group) for group in by_sweep.values()]
    group_tasks = {key: set(result["tasks"]) for key, result in strata.items()}
    sweep_scores = {key: [sum(r["passed"] for r in group if r["task"] in tasks) / len(tasks)
                          for _, group in sorted(by_sweep.items())] for key, tasks in group_tasks.items()}
    return {
        "manifest_status": manifest.get("status"), "k": k, "sweeps": len(by_sweep), "runs": len(arm),
        "unfinished": len(scoped) - len(arm), "diagnostic_only": free, "judge_unscored": len(needed - scored.keys()),
        "judge_validation": validation, "summary": overall, "strata": strata, "launch": launch,
        "stratum_sweep_scores": sweep_scores, "trajectories": trajectories, "first_failure_candidates": failures,
        "run_counts": dict(Counter(row["task"] for row in arm)), "run_ids": [row["run_id"] for row in arm],
        "versions": sorted({row.get("commit") or "" for row in arm}),
        "switch_configurations": sorted({json.dumps(row.get("switches"), sort_keys=True) for row in arm}),
        "backends": sorted({row.get("backend") or "" for row in arm}),
        "model": sorted({row.get("model") or "" for row in arm}), "dirty": any(row.get("dirty") is not False for row in arm),
        "model_measurements": {"cost_usd_per_session": _percentiles(costs),
            "latency_s_per_session": _percentiles([row["latency_s"] for row in arm]),
            "sweep_cost_usd_range": [min(sweep_costs), max(sweep_costs)],
            "slowest_turn_s": max(turns, default=None), "median_turn_s": median(turns) if turns else None,
            "unpriced_calls": sum(row.get("unpriced_calls", 0) for row in arm)},
    }


def compare(current, candidate, contract):
    for report in (current, candidate):
        if (report["diagnostic_only"] or report["manifest_status"] != "complete" or report["judge_unscored"]
                or report["dirty"] or report["unfinished"] or report["model_measurements"]["unpriced_calls"]):
            raise ValueError("Release decisions need complete, clean, priced real-model arms with resolved judging.")
    if current["run_counts"] != candidate["run_counts"] or current["k"] != candidate["k"] or current["k"] != contract["k"]:
        raise ValueError("Use identical tasks, sweep counts and k in both arms.")
    if current["judge_validation"] != candidate["judge_validation"]:
        raise ValueError("The independent judge and its validation must be identical across arms.")
    for field in ("switch_configurations", "backends"):
        if len(current[field]) != 1 or current[field] != candidate[field]:
            raise ValueError(f"Model comparisons must hold {field} constant.")
    bars = contract["thresholds"]
    required = {"launch", *candidate["strata"]}
    if not required <= {bar["stratum"] for bar in bars}:
        raise ValueError("Prespecify a threshold for the launch cases and every stratum.")
    outcomes = {}
    group = {"overall": candidate["summary"], "launch": candidate["launch"], **candidate["strata"]}
    for bar in bars:
        name, metric = bar["stratum"], bar["metric"]
        outcomes[f"{name}.{metric}"] = ("not settled" if candidate["sweeps"] < bar["sweeps"]
                                       else threshold_verdict(group[name][metric], bar["bar"]))
    differences = {name: difference_interval95(current["stratum_sweep_scores"][name], scores)
                   for name, scores in candidate["stratum_sweep_scores"].items()}
    regressed = any(diff["high"] < 0 for diff in differences.values())
    measured = candidate["model_measurements"]
    limits = contract.get("operating_limits", {})
    values = {"max_session_latency_p99_s": measured["latency_s_per_session"]["p99"],
              "max_session_cost_p99_usd": measured["cost_usd_per_session"]["p99"],
              "max_slowest_turn_s": measured["slowest_turn_s"]}
    limit_outcomes = {name: "not settled" if values[name] is None else
                      "met" if values[name] <= limit else "missed" for name, limit in limits.items()}
    statuses = {*outcomes.values(), *limit_outcomes.values()}
    return {"thresholds": outcomes, "stratum_differences": differences, "operating_limits": limit_outcomes,
            "candidate_measurements": measured, "current_measurements": current["model_measurements"],
            "verdict": ("hold" if regressed or "missed" in statuses else
                        "not settled" if "not settled" in statuses else "ship")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report")
    report.add_argument("folder", type=Path)
    report.add_argument("--manifest", type=Path, default=ROOT / "eval/golden/v1/manifest.yaml")
    report.add_argument("--k", type=int, required=True)
    report.add_argument("--include-free", action="store_true")
    report.add_argument("--judge", nargs=3, type=Path, metavar=("LABELS", "HELD_OUT_JSONL", "RUNS_JSONL"))
    comparison = commands.add_parser("compare")
    comparison.add_argument("current", type=Path)
    comparison.add_argument("candidate", type=Path)
    comparison.add_argument("--contract", type=Path, default=ROOT / "eval/thresholds/acceptance.yaml")
    args = parser.parse_args()
    if args.command == "report":
        report = make_report(args.folder, load_manifest(args.manifest, ROOT), args.k,
                             allow_free=args.include_free, judge=_judge(*args.judge) if args.judge else None)
    else:
        report = compare(json.loads(args.current.read_text()), json.loads(args.candidate.read_text()),
                         yaml.safe_load(args.contract.read_text()))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
