"""The golden manifest must match task metadata and reject unsafe paths."""
from pathlib import Path
import tempfile
import unittest

import yaml
from eval.golden import ManifestError, load_manifest
from harness import ROOT


class GoldenManifestTests(unittest.TestCase):
    def test_manifest_references_match_tasks(self):
        result = load_manifest(ROOT / 'eval/golden/v1/manifest.yaml', ROOT)
        self.assertIn(result['status'], ('draft', 'complete'))
        self.assertEqual(len(result['tasks']), 32)
        self.assertTrue(any(t['id'] == 'launch_06_two_jobs' for t in result['tasks']))
        self.assertTrue(any(t['stratum'] == 'should-not-act' for t in result['tasks']))

    def test_rejects_duplicate_ids_and_paths_outside_tasks(self):
        original = load_manifest(ROOT / 'eval/golden/v1/manifest.yaml', ROOT)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'manifest.yaml'
            bad = {**original, 'tasks': [original['tasks'][0], original['tasks'][0]]}
            path.write_text(yaml.safe_dump(bad))
            with self.assertRaises(ManifestError):
                load_manifest(path, ROOT)
            first = {**original['tasks'][0], 'file': '../FINAL_SOURCE.md'}
            path.write_text(yaml.safe_dump({**original, 'tasks': [first]}))
            with self.assertRaises(ManifestError):
                load_manifest(path, ROOT)
