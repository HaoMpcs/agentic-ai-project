"""Run a versioned manifest through the project's normal runner.

Draft manifests require --allow-draft and cannot establish release readiness.
For real measurements, commit the code and push the prediction and thresholds
before running, and configure the model and price sheet explicitly.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from tempfile import mkdtemp
from pathlib import Path

from eval.golden import load_manifest
from eval.release import PILOT_CASES, make_report
from eval.metrics import summarize, summarize_by_stratum
from harness import ROOT, records
from harness.paths import STATE_ENV, state_dir
from harness.runner import is_free, run_arm


def require_complete_matrix(selected, task_ids, sweeps):
    """A wholly missing task must not disappear from the score denominator."""
    expected = {(task_id, sweep) for task_id in task_ids for sweep in range(1, sweeps + 1)}
    observed = [(record.get('task'), record.get('sweep')) for record in selected]
    if len(observed) != len(set(observed)):
        raise ValueError('duplicate task/sweep records')
    missing = expected - set(observed)
    if missing or set(observed) - expected:
        raise ValueError(f'invalid run matrix: missing {sorted(missing)}, unexpected {sorted(set(observed) - expected)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'eval/golden/v1/manifest.yaml')
    parser.add_argument('--arm', required=True)
    parser.add_argument('--backend', required=True, help='Explicit backend; fake backends do not prove model quality')
    parser.add_argument('--sweeps', type=int, default=1)
    parser.add_argument('--k', type=int, default=1)
    parser.add_argument('--jobs', type=int, default=1, help='isolated runner processes per arm')
    parser.add_argument('--allow-draft', action='store_true')
    parser.add_argument('--pilot', action='store_true', help='run the fixed eight-case pilot')
    parser.add_argument('--set', dest='overrides', action='append', default=[], metavar='SWITCH=VALUE')
    parser.add_argument('--summary', type=Path, help='save a machine-readable grounded summary')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('jobs must be positive')
    if args.sweeps < 1 or args.k < 1 or args.k > args.sweeps:
        parser.error('require 1 <= k <= sweeps')
    manifest = load_manifest(args.manifest, ROOT)
    if manifest.get('status') != 'complete' and not args.allow_draft:
        parser.error('manifest is incomplete; use --allow-draft for diagnostics only')
    if args.pilot:
        if args.sweeps < 3:
            parser.error('the pilot requires at least three sweeps')
        chosen = [entry for entry in manifest['tasks'] if entry['id'] in PILOT_CASES]
        if {entry['id'] for entry in chosen} != PILOT_CASES:
            parser.error('the manifest lacks a prespecified pilot case')
        manifest = {**manifest, 'status': 'pilot', 'tasks': chosen}
    files = [entry['file'] for entry in manifest['tasks']]
    folder = records.arm_dir(args.arm, free=is_free(args.backend))
    # The course runner resets one sandbox between tasks. Give each invocation
    # a distinct workspace so simultaneous arms cannot reset each other's data.
    state_root = (state_dir() / "eval" / args.arm).resolve()
    state_root.mkdir(parents=True, exist_ok=True)
    previous = os.environ.get(STATE_ENV)
    os.environ[STATE_ENV] = mkdtemp(prefix="invocation-", dir=state_root)
    try:
        run_arm(files, args.arm, args.sweeps, backend=args.backend, overrides=args.overrides, jobs=args.jobs)
    finally:
        if previous is None:
            os.environ.pop(STATE_ENV, None)
        else:
            os.environ[STATE_ENV] = previous
    ids = {entry['id'] for entry in manifest['tasks']}
    selected = [r for r in records.read(folder) if r.get('task') in ids and r.get('sweep') <= args.sweeps
                and records.finished(r)]
    require_complete_matrix(selected, ids, args.sweeps)
    grounded = summarize(selected, args.k, include_free=is_free(args.backend))
    result = {'grounded_only': grounded,
              'grounded_by_stratum': summarize_by_stratum(selected, args.k, manifest,
                                                             include_free=is_free(args.backend)),
              'manifest_status': manifest.get('status', 'unknown')}
    # Grounded checks do not settle semantic cases until a validated judge runs.
    judge_tasks = [entry['id'] for entry in manifest['tasks'] if entry.get('judge_required')]
    result['judge_required_unscored'] = judge_tasks
    result['release_evidence'] = False
    result['pilot'] = args.pilot
    result['failures'] = [{'task': r['task'], 'run_id': r['run_id'], 'reason': r.get('check', {}).get('reason')}
                          for r in selected if not r['passed']]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.summary:
        report = make_report(folder, manifest, args.k, allow_free=is_free(args.backend), sweeps=args.sweeps)
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(report, indent=2) + '\n')
    # This is a test-run exit status, not the threshold-based release verdict.
    if result['failures'] or (judge_tasks and not args.pilot):
        sys.exit(1)


if __name__ == '__main__':
    main()
