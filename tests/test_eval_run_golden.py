"""The batch runner guards draft data and exposes unsuccessful test runs."""
import subprocess
import sys

import yaml
from eval.run_golden import require_complete_matrix
from harness import ROOT
from tests.support import ScratchTest


class GoldenRunnerTests(ScratchTest):
    def test_completely_missing_task_cannot_disappear_from_denominator(self):
        runs = [{'task': 'a', 'sweep': 1}, {'task': 'a', 'sweep': 2}]
        with self.assertRaises(ValueError):
            require_complete_matrix(runs, {'a', 'b'}, 2)
        with self.assertRaises(ValueError):
            require_complete_matrix(runs + [runs[0]], {'a'}, 2)

    def test_draft_requires_opt_in_and_failing_tasks_return_failure(self):
        source = yaml.safe_load((ROOT / "eval/golden/v1/manifest.yaml").read_text())
        manifest = self.tmp / "draft-manifest.yaml"
        manifest.write_text(yaml.safe_dump({**source, "status": "draft"}))
        args = [sys.executable, '-m', 'eval.run_golden', '--manifest', str(manifest), '--arm', 'golden-runner-test',
                '--backend', 'never-stops', '--sweeps', '1', '--k', '1']
        rejected = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(rejected.returncode, 2, rejected.stderr)
        self.assertIn('manifest is incomplete', rejected.stderr)
        diagnostic = subprocess.run(args + ['--allow-draft'], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(diagnostic.returncode, 1, diagnostic.stdout + diagnostic.stderr)
        self.assertIn('FAIL', diagnostic.stdout)
        self.assertIn('"diagnostic_only": true', diagnostic.stdout)
