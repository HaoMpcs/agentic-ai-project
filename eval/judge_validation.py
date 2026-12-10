"""Validate human-label splits and compute held-out judge agreement.

This module does not label, call a model, or claim a judge has been validated.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def judge_version(*, model: str, settings: dict, prompt: str, rubric: str) -> str:
    if not all(isinstance(x, str) and x.strip() for x in (model, prompt, rubric)):
        raise ValueError('pin a model, prompt and rubric')
    payload = {'model': model, 'settings': settings, 'prompt': prompt, 'rubric': rubric}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def validate_splits(labels: list[dict]) -> None:
    if not labels:
        raise ValueError('no human labels')
    seen_ids, run_splits = set(), {}
    for row in labels:
        if not isinstance(row, dict):
            raise ValueError('every label must be a mapping')
        identifier, run_id, split = row.get('id'), row.get('run_id'), row.get('split')
        if not all(isinstance(x, str) and x.strip() for x in (identifier, run_id, row.get('reason'), row.get('labeler'))):
            raise ValueError('each human label needs id, run_id, labeler and reason')
        if split not in ('example', 'tuning', 'held_out') or not isinstance(row.get('human_pass'), bool):
            raise ValueError('invalid split or human label')
        if identifier in seen_ids:
            raise ValueError(f'duplicate output id: {identifier}')
        seen_ids.add(identifier)
        if run_id in run_splits and run_splits[run_id] != split:
            raise ValueError(f'source run crosses splits: {run_id}')
        run_splits[run_id] = split


def held_out_metrics(labels: list[dict], verdicts: list[dict]) -> dict:
    validate_splits(labels)
    expected = {row['id']: row['human_pass'] for row in labels if row['split'] == 'held_out'}
    if not expected:
        raise ValueError('no held-out labels')
    predicted = {}
    for verdict in verdicts:
        if not isinstance(verdict, dict) or not isinstance(verdict.get('id'), str) or not isinstance(verdict.get('judge_pass'), bool):
            raise ValueError('each judge verdict needs id and boolean judge_pass')
        if verdict['id'] in predicted:
            raise ValueError('duplicate judge verdict')
        predicted[verdict['id']] = verdict['judge_pass']
    if set(predicted) != set(expected):
        raise ValueError('verdicts must cover the held-out set exactly')
    positives = [key for key, value in expected.items() if value]
    negatives = [key for key, value in expected.items() if not value]
    if not positives or not negatives:
        raise ValueError('held-out labels must contain both passes and fails')
    tpr = sum(predicted[k] for k in positives) / len(positives)
    tnr = sum(not predicted[k] for k in negatives) / len(negatives)
    return {'held_out_n': len(expected), 'human_passes': len(positives), 'human_fails': len(negatives),
            'tpr': tpr, 'tnr': tnr, 'near_coin': abs(tpr + tnr - 1) <= 0.1 + 1e-12}


def main():
    parser = argparse.ArgumentParser(description="Check held-out agreement before grading a release arm.")
    parser.add_argument("labels", type=Path)
    parser.add_argument("verdicts", type=Path)
    args = parser.parse_args()
    labels = json.loads(args.labels.read_text())
    rows = [json.loads(line) for line in args.verdicts.read_text().splitlines() if line]
    held = {row["id"]: row["run_id"] for row in labels if row["split"] == "held_out"}
    versions = {(row["judge_version"], row["model"]) for row in rows}
    if len(versions) != 1 or any(row["verdict"] not in ("pass", "fail") or held.get(row["id"]) != row["run_id"]
                                for row in rows):
        parser.error("Held-out results must use one pinned judge version and match the human-labelled runs.")
    data = held_out_metrics(labels, [dict(id=row["id"], judge_pass=row["verdict"] == "pass") for row in rows])
    version, model = next(iter(versions))
    print(json.dumps(data | {"version": version, "model": model}, indent=2))
    if data["tpr"] + data["tnr"] <= 1.1:
        raise SystemExit("Judge discrimination is below the acceptance rule.")


if __name__ == "__main__":
    main()
