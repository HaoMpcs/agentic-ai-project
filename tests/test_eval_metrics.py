"""Independent combinatorial examples and malformed-data checks for eval metrics."""
import math
import unittest

from eval.metrics import (difference_interval95, interval95, pass_all_k, pass_at_k,
                          size_sweeps, summarize, summarize_by_stratum, threshold_verdict, trajectory)


class MetricsTests(unittest.TestCase):
    def test_strata_keep_task_denominators_and_reject_missing_sweeps(self):
        manifest = {'tasks': [{'id': 'a', 'stratum': 'normal'}, {'id': 'b', 'stratum': 'adversarial'}]}
        rows = [dict(arm='a', task=t, sweep=s, passed=p, free=False)
                for s, t, p in [(1, 'a', True), (1, 'b', False), (2, 'a', True), (2, 'b', True)]]
        result = summarize_by_stratum(rows, 1, manifest)
        self.assertEqual(result['normal']['tasks']['a']['passes'], 2)
        self.assertEqual(result['adversarial']['tasks']['b']['passes'], 1)
        with self.assertRaises(ValueError):
            summarize_by_stratum(rows[:-1], 1, manifest)
        with self.assertRaises(ValueError):
            summarize_by_stratum([r for r in rows if r['task'] == 'a'], 1, manifest)

    def test_known_combinations_and_boundaries(self):
        self.assertAlmostEqual(pass_at_k(5, 2, 2), 0.7)
        self.assertAlmostEqual(pass_all_k(5, 2, 2), 0.1)
        self.assertEqual(pass_all_k(5, 2, 3), 0)
        self.assertEqual(pass_at_k(5, 0, 3), 0)
        self.assertEqual(pass_all_k(5, 5, 3), 1)
        for args in ((0, 0, 1), (3, 4, 1), (3, 1, 4), (3, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                pass_at_k(*args)

    def test_interval_uses_sample_spread(self):
        result = interval95([0.5, 1.0, 1.0])
        self.assertAlmostEqual(result['mean'], 5 / 6)
        self.assertAlmostEqual(result['low'], 5 / 6 - 1.96 / 6)
        self.assertIsNone(interval95([1.0])['low'])

    def test_sweep_and_task_intervals_are_distinct(self):
        records = [dict(arm='a', task=t, sweep=s, passed=p, free=False)
                   for s,t,p in [(1,'a',True),(1,'b',False),(2,'a',True),(2,'b',True),(3,'a',False),(3,'b',True)]]
        summary = summarize(records, 2)
        self.assertAlmostEqual(summary['tasks']['a']['pass_at_k'], 1.0)
        self.assertAlmostEqual(summary['tasks']['a']['pass_all_k'], 1 / 3)
        self.assertEqual(summary['sweep_score_interval']['n'], 3)
        self.assertEqual(summary['pass_all_k_across_tasks_interval']['n'], 2)
        with self.assertRaises(ValueError):
            summarize(records[:-1], 2)
        with self.assertRaises(ValueError):
            summarize([{**r, 'free': True} for r in records], 2)

    def test_trajectory_repeats_and_empty_tools(self):
        call = {'name': 'read', 'input': {'id': 'a'}}
        result = trajectory({'tool_calls':[call, call, {'name':'extra','input':{}}]},
                            {'tools':['read','write'], 'tool_call_count':2})
        self.assertEqual(result['repeat_calls'], 1)
        self.assertEqual(result['tool_precision'], 0.5)
        self.assertEqual(result['tool_recall'], 0.5)
        self.assertIsNone(result['orphan_reads'])
        empty = trajectory({'tool_calls':[]}, {'tools':['read']})
        self.assertTrue(empty['no_tool_calls'])
        self.assertIsNone(empty['tool_precision'])
        self.assertEqual(empty['tool_recall'], 0)

    def test_difference_and_threshold_verdict_use_interval(self):
        difference = difference_interval95([0.5, 0.5], [0.7, 0.7])
        self.assertAlmostEqual(difference['gain'], 0.2)
        self.assertAlmostEqual(difference['low'], 0.2)
        self.assertEqual(threshold_verdict({'low': 0.81, 'high': 0.9}, 0.8), 'met')
        self.assertEqual(threshold_verdict({'low': 0.5, 'high': 0.79}, 0.8), 'missed')
        self.assertEqual(threshold_verdict({'low': 0.7, 'high': 0.9}, 0.8), 'not settled')
        self.assertEqual(threshold_verdict({'low': None, 'high': None}, 0.8), 'not settled')

    def test_sizing_scales_and_uses_zero_spread_fallback(self):
        result = size_sweeps(0.2, 5, 20, 0.1)
        self.assertAlmostEqual(result['scaled_sd'], 0.1)
        self.assertEqual(result['sweeps_per_arm'], 16)
        zero = size_sweeps(0, 5, 20, 0.1)
        self.assertTrue(zero['zero_sd_fallback'])
        self.assertAlmostEqual(zero['scaled_sd'], 0.05)
        self.assertEqual(zero['sweeps_per_arm'], 4)
