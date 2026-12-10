"""Recompute grounded repeatability and basic trajectories from saved run records.

This is an initial building block, not the release gate. It does not calculate
orphan reads, compare model arms, validate the judge, or assess thresholds.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import mean, stdev


def pass_at_k(n: int, passes: int, k: int) -> float:
    """Fraction of k-combinations containing at least one successful run."""
    _validate(n, passes, k)
    return 1.0 - (math.comb(n - passes, k) if n - passes >= k else 0) / math.comb(n, k)


def pass_all_k(n: int, passes: int, k: int) -> float:
    """Fraction of k-combinations in which every run succeeded."""
    _validate(n, passes, k)
    return (math.comb(passes, k) if passes >= k else 0) / math.comb(n, k)


def _validate(n: int, passes: int, k: int) -> None:
    if any(not isinstance(v, int) or isinstance(v, bool) for v in (n, passes, k)):
        raise ValueError('n, passes and k must be integers')
    if n < 1 or not 0 <= passes <= n or not 1 <= k <= n:
        raise ValueError('require n >= 1, 0 <= passes <= n and 1 <= k <= n')


def interval95(values: list[float]) -> dict:
    """Normal interval for the mean; an interval needs at least two observations."""
    if not values:
        raise ValueError('interval needs observations')
    avg = mean(values)
    if len(values) < 2:
        return {'mean': avg, 'n': len(values), 'sd': None, 'low': None, 'high': None}
    spread = stdev(values)
    margin = 1.96 * spread / math.sqrt(len(values))
    return {'mean': avg, 'n': len(values), 'sd': spread, 'low': avg - margin, 'high': avg + margin}


def difference_interval95(first: list[float], second: list[float]) -> dict:
    """Unpaired interval for second minus first, using sweep scores."""
    if len(first) < 2 or len(second) < 2:
        raise ValueError('each arm needs at least two sweeps')
    gain = mean(second) - mean(first)
    error = 1.96 * math.sqrt(stdev(first) ** 2 / len(first) + stdev(second) ** 2 / len(second))
    return {'gain': gain, 'low': gain - error, 'high': gain + error,
            'n_first': len(first), 'n_second': len(second)}


def size_sweeps(pilot_sd: float, pilot_tasks: int, measured_tasks: int, effect: float) -> dict:
    """Size one arm in proportion units using the lecture's unpaired formula."""
    if (not math.isfinite(pilot_sd) or pilot_sd < 0 or pilot_tasks < 1 or measured_tasks < 1
            or not math.isfinite(effect) or not 0 < effect <= 1):
        raise ValueError('invalid pilot spread, task count or effect')
    fallback = pilot_sd == 0
    scaled = 1 / measured_tasks if fallback else pilot_sd * math.sqrt(pilot_tasks / measured_tasks)
    raw = 2 * scaled ** 2 * (2.80 / effect) ** 2
    # At least two sweeps are necessary to estimate a standard deviation.
    return {'pilot_sd': pilot_sd, 'scaled_sd': scaled, 'zero_sd_fallback': fallback,
            'smallest_effect': effect, 'raw_n': raw, 'sweeps_per_arm': max(2, math.ceil(raw))}


def threshold_verdict(interval: dict, bar: float) -> str:
    """Compare an interval, not its point estimate, to a predeclared bar."""
    low, high = interval.get('low'), interval.get('high')
    if low is None or high is None:
        return 'not settled'
    if low > bar:
        return 'met'
    if high < bar:
        return 'missed'
    return 'not settled'


def trajectory(record: dict, reference: dict) -> dict:
    calls = record.get('tool_calls', [])
    used = {c['name'] for c in calls}
    expected = set(reference.get('tools', []))
    signatures = [(c['name'], json.dumps(c.get('input') or {}, sort_keys=True)) for c in calls]
    return {'steps': len(calls), 'reference_steps': reference.get('tool_call_count'),
            'tool_precision': len(used & expected) / len(used) if used else None,
            'tool_recall': len(used & expected) / len(expected) if expected else None,
            'repeat_calls': len(signatures) - len(set(signatures)), 'no_tool_calls': not bool(calls),
            'orphan_reads': None, 'cost_usd': record.get('cost_usd'), 'latency_s': record.get('latency_s')}


def summarize(records: list[dict], k: int, *, include_free: bool = False) -> dict:
    if not records:
        raise ValueError('no records')
    if not include_free and any(r.get('free') for r in records):
        raise ValueError('fake/scripted runs are diagnostic only; use --include-free to inspect them')
    arms = {r.get('arm') for r in records}
    if len(arms) != 1:
        raise ValueError('supply one arm at a time')
    grouped = defaultdict(list)
    sweeps = defaultdict(dict)
    for r in records:
        if not isinstance(r.get('passed'), bool) or not isinstance(r.get('sweep'), int) or not r.get('task'):
            raise ValueError('each run needs task, integer sweep and grounded pass/fail')
        if r['task'] in sweeps[r['sweep']]:
            raise ValueError('duplicate task in sweep')
        sweeps[r['sweep']][r['task']] = r['passed']
        grouped[r['task']].append(r['passed'])
    task_sets = [set(v) for v in sweeps.values()]
    if any(s != task_sets[0] for s in task_sets[1:]):
        raise ValueError('incomplete sweeps cannot be compared as equal-size sweeps')
    per_task = {}
    for name, outcomes in sorted(grouped.items()):
        n, successes = len(outcomes), sum(outcomes)
        per_task[name] = {'n': n, 'passes': successes, 'pass_at_k': pass_at_k(n, successes, k),
                          'pass_all_k': pass_all_k(n, successes, k)}
    sweep_scores = [sum(v.values()) / len(v) for _, v in sorted(sweeps.items())]
    return {'arm': next(iter(arms)), 'k': k, 'tasks': per_task,
            'sweep_score_interval': interval95(sweep_scores),
            # pass^k is defined per task over runs, not per sweep.
            'pass_all_k_across_tasks_interval': interval95([x['pass_all_k'] for x in per_task.values()]),
            'pass_at_k_across_tasks_interval': interval95([x['pass_at_k'] for x in per_task.values()]),
            'diagnostic_only': any(r.get('free') for r in records)}


def summarize_by_stratum(records: list[dict], k: int, manifest: dict, *, include_free: bool = False) -> dict:
    """Report each manifest stratum separately, with the same matrix checks as the overall summary."""
    entries = manifest.get('tasks', [])
    strata = {}
    for entry in entries:
        task_id, stratum = entry.get('id'), entry.get('stratum')
        if not task_id or not stratum or task_id in strata:
            raise ValueError('manifest needs unique task ids with strata')
        strata[task_id] = stratum
    observed = {record.get('task') for record in records}
    if observed != set(strata):
        raise ValueError('records must cover exactly the manifest tasks')
    # Check the whole matrix first: per-stratum checks alone could miss an entire
    # sweep for one stratum while another stratum contains that sweep.
    summarize(records, k, include_free=include_free)
    return {stratum: summarize([r for r in records if strata[r['task']] == stratum], k,
                                include_free=include_free)
            for stratum in sorted(set(strata.values()))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--k', type=int, required=True)
    parser.add_argument('--include-free', action='store_true')
    args = parser.parse_args()
    paths = sorted(p for p in args.folder.glob('*.json') if not p.name.endswith('.trace.json'))
    data = [json.loads(p.read_text()) for p in paths]
    print(json.dumps(summarize(data, args.k, include_free=args.include_free), indent=2))


if __name__ == '__main__':
    main()
