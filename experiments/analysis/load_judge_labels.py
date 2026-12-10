"""Convert completed human review rows into disjoint judge evidence files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.judge_validation import validate_splits

SPLITS = {"example", "tuning", "held_out"}


def load(source, packet, labeler):
    inputs = {row["id"]: row for row in packet}
    labels = []
    for line in source.read_text().splitlines():
        if not line.startswith("|"):
            continue
        fields = [item.strip() for item in line.strip("|").split("|")]
        if len(fields) != 4 or fields[0] not in inputs:
            continue
        identifier, split, answer, reason = fields
        if split not in SPLITS or answer.casefold() not in {"pass", "fail"} or not reason:
            raise ValueError(f"{identifier}: a human pass/fail answer, split, and reason are required.")
        labels.append({"id": identifier, "run_id": inputs[identifier]["run_id"], "split": split,
                       "human_pass": answer.casefold() == "pass", "reason": reason, "labeler": labeler})
    validate_splits(labels)
    if {row["id"] for row in labels} != set(inputs):
        raise ValueError("Every review-packet item needs an independent human label.")
    held = [row["human_pass"] for row in labels if row["split"] == "held_out"]
    if set(held) != {False, True}:
        raise ValueError("Held-out review needs both human pass and human fail examples.")
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("packet", type=Path)
    parser.add_argument("--labeler", required=True)
    parser.add_argument("--directory", type=Path, default=Path("eval/labels"))
    args = parser.parse_args()
    packet = json.loads(args.packet.read_text())
    labels = load(args.review, packet, args.labeler)
    args.directory.mkdir(parents=True, exist_ok=True)
    assignments = {row["id"]: row for row in labels}
    files = {"human-labels.json": labels}
    for split in sorted(SPLITS):
        files[f"{split}-inputs.json"] = [row for row in packet if assignments[row["id"]]["split"] == split]
    for name, payload in files.items():
        (args.directory / name).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
