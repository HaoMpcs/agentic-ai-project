"""Run a versioned manifest through the project's normal runner.

Draft manifests require --allow-draft and cannot establish release readiness.
For real measurements, commit the code and push the prediction and thresholds
before running, and configure the model and price sheet explicitly.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from eval.golden import load_manifest
from eval.metrics import summarize, summarize_by_stratum
from harness import ROOT, records
from harness.runner import is_free, run_arm


def require_complete_matrix(selected, task_ids, sweeps):
    """A wholly missing task must not disappear from the score denominator."""
    expected = {(task_id, sweep) for task_id in task_ids for sweep in range(1, sweeps + 1)}
    observed = [(record.get('task'), record.get('sweep')) for record in selected]
    if len(observed) != len(set(observed)):
        raise ValueError('duplicate task/sweep records')
    missing = expected - set(observed)
    if missing:
        raise ValueError(f'incomplete run matrix: missing {sorted(missing)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'eval/golden/v1/manifest.yaml')
    parser.add_argument('--arm', required=True)
    parser.add_argument('--backend', required=True, help='Explicit backend; fake backends do not prove model quality')
    parser.add_argument('--sweeps', type=int, default=1)
    parser.add_argument('--k', type=int, default=1)
    parser.add_argument('--allow-draft', action='store_true')
    args = parser.parse_args()
    if args.sweeps < 1 or args.k < 1 or args.k > args.sweeps:
        parser.error('require 1 <= k <= sweeps')
    manifest = load_manifest(args.manifest, ROOT)
    if manifest.get('status') != 'complete' and not args.allow_draft:
        parser.error('manifest is incomplete; use --allow-draft for diagnostics only')
    files = [entry['file'] for entry in manifest['tasks']]
    run_arm(files, args.arm, args.sweeps, backend=args.backend, overrides=[], jobs=1)
    folder = records.arm_dir(args.arm, free=is_free(args.backend))
    ids = {entry['id'] for entry in manifest['tasks']}
    selected = [r for r in records.read(folder) if r.get('task') in ids and r.get('sweep') <= args.sweeps]
    require_complete_matrix(selected, ids, args.sweeps)
    grounded = summarize(selected, args.k, include_free=is_free(args.backend))
    result = {'grounded_only': grounded,
              'grounded_by_stratum': summarize_by_stratum(selected, args.k, manifest,
                                                             include_free=is_free(args.backend)),
              'manifest_status': manifest.get('status', 'unknown')}
    # Grounded checks do not settle semantic cases until a validated judge runs.
    judge_tasks = [entry['id'] for entry in manifest['tasks'] if entry.get('judge_required')]
    result['judge_required_unscored'] = judge_tasks
    # Thresholds, judge integration and the release gate are not implemented.
    result['release_evidence'] = False
    result['failures'] = [{'task': r['task'], 'run_id': r['run_id'], 'reason': r.get('check', {}).get('reason')}
                          for r in selected if not r['passed']]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # This is a test-run exit status, not the threshold-based release verdict.
    if result['failures'] or judge_tasks:
        sys.exit(1)


if __name__ == '__main__':
    main()
