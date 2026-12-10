"""Recompute the historical re-run cost and accuracy frontier."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.metrics import summarize
from harness import records


CONFIGURATIONS = {
    "rerun6-plan-off": "Plan off",
    "rerun6-plan-on": "Plan on",
    "rerun7-tools-all": "Full tools",
    "rerun7-tools-deferred": "Deferred tools",
    "rerun8-code-off": "Code calls off",
    "rerun8-code-on": "Code calls on",
}
FROZEN_CASES = {"ambiguous_question", "batch_questions", "conceptual_question"}
SWEEPS = 16
MINIMUM_PER_CASE = 14


def load_configuration(folder, label):
    rows = records.read(folder)
    expected = {(case, sweep) for case in FROZEN_CASES for sweep in range(1, SWEEPS + 1)}
    observed = {(row["task"], row["sweep"]) for row in rows}
    if len(rows) != len(expected) or observed != expected:
        raise ValueError(f"{folder.name}: expected one record for each case and sweep")
    if any(not records.finished(row) or row.get("free") or row.get("dirty") for row in rows):
        raise ValueError(f"{folder.name}: runs must be finished, real, and clean")
    if len({row["commit"] for row in rows}) != 1:
        raise ValueError(f"{folder.name}: arms must have one commit")

    scored = summarize(rows, k=3)
    cases = scored["tasks"]
    cost = sum(row["cost_usd"] for row in rows)
    return {
        "arm": folder.name,
        "label": label,
        "runs": len(rows),
        "passes": sum(row["passed"] for row in rows),
        "cost": cost,
        "mean_cost": cost / len(rows),
        "grounded_pass_all_k": scored["pass_all_k_across_tasks_interval"],
        "case_passes": {case: value["passes"] for case, value in cases.items()},
        "meets_accuracy": all(value["passes"] >= MINIMUM_PER_CASE for value in cases.values()),
    }


def plot(points, destination):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    figure, axis = plt.subplots(figsize=(9, 4.7), layout="constrained")
    for index, point in enumerate(points, 1):
        mean = point["grounded_pass_all_k"]["mean"]
        color = "#216551" if point["meets_accuracy"] else "#687381"
        cost_cents = 100 * point["mean_cost"]
        axis.scatter(cost_cents, mean, color=color, s=42)
        axis.annotate(str(index), (cost_cents, mean), xytext=(5, -10 - 9 * (index % 3)),
                      textcoords="offset points", color=color, fontsize=9, weight="bold")
    legend = "\n".join(f"{i}  {point['label']}" for i, point in enumerate(points, 1))
    axis.text(1.03, 0.86, legend, transform=axis.transAxes, va="top", linespacing=1.6)
    axis.set(title="Historical re-runs · Course Q&A Assistant\n16 sweeps × 3 cases per configuration",
             xlabel="Mean paid cost per task run (US cents)", ylabel="Mean grounded pass³", ylim=(0, 1.08))
    axis.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    axis.grid(alpha=0.2)
    axis.spines[["top", "right"]].set_visible(False)
    figure.savefig(destination, dpi=180, facecolor="white")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    data = [load_configuration(args.results / arm, label) for arm, label in CONFIGURATIONS.items()]
    print(json.dumps(data, indent=2))
    if args.plot:
        plot(data, args.plot)


if __name__ == "__main__":
    main()
