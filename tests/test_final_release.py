"""Verify gate decisions with small hand-computed records."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from eval.release import compare, make_report

MANIFEST = {"status": "complete", "tasks": [
    {"id": "ordinary", "stratum": "routine", "provenance": "launch", "reference_trajectory": {"tools": ["read"]}},
    {"id": "approval", "stratum": "should-not-act", "provenance": "launch",
     "judge_required": True, "reference_trajectory": {"tools": []}},
]}
BARS = {"k": 2, "thresholds": [
    {"stratum": stratum, "metric": "sweep_score_interval", "sweeps": 3, "bar": .9}
    for stratum in ("routine", "should-not-act", "launch")
]}
VALIDATION = {"version": "pinned", "model": "judge", "tpr": 1.0, "tnr": 1.0}


class FinalReleaseTests(TestCase):
    def build(self, path, arm, *, grounded=True, judged=True, free=False, provide_judge=True):
        path.mkdir()
        verdicts = {}
        for sweep in (1, 2, 3):
            for task in ("ordinary", "approval"):
                run_id = f"{arm}-{task}-{sweep}"
                check = grounded or task == "ordinary"
                row = {"run_id": run_id, "arm": arm, "task": task, "sweep": sweep,
                       "check": {"passed": check}, "passed": True, "outcome": "completed",
                       "model": "test-model", "commit": "fake-sha", "dirty": False, "free": free,
                       "cost_usd": .01, "latency_s": .2, "tool_calls": [],
                       "switches": {"mitigation": "on"}, "backend": "fixture"}
                (path / f"{run_id}.json").write_text(json.dumps(row))
                (path / f"{run_id}.trace.jsonl").write_text('{"type":"run_end"}\n')
                if task == "approval" and check:
                    verdicts[run_id] = judged
        return make_report(path, MANIFEST, 2, allow_free=free,
                           judge=(VALIDATION, verdicts) if provide_judge else None)

    def test_accepts_only_complete_real_grounded_and_judged_results(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            current = self.build(root / "current", "current")
            candidate = self.build(root / "candidate", "candidate")
            self.assertEqual(compare(current, candidate, BARS)["verdict"], "ship")
            declined = self.build(root / "declined", "declined", grounded=False)
            self.assertEqual(compare(current, declined, BARS)["verdict"], "hold")
            for pending in (self.build(root / "free", "free", free=True),
                            self.build(root / "unjudged", "unjudged", provide_judge=False)):
                with self.assertRaisesRegex(ValueError, "real-model arms"):
                    compare(current, pending, BARS)

    def test_keeps_preregistered_sweep_requirement(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            current = self.build(root / "current", "current")
            candidate = self.build(root / "candidate", "candidate")
            sized = {"k": 2, "thresholds": [dict(bar, sweeps=5) for bar in BARS["thresholds"]]}
            self.assertEqual(compare(current, candidate, sized)["verdict"], "not settled")
