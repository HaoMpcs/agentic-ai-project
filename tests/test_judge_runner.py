"""Exercise judge plumbing without any API key or human-labelled data."""
import json
import unittest
from types import SimpleNamespace

from eval.judge_runner import score_items
from harness.client import ModelResponse, Usage


class FakeClient:
    def __init__(self, text, model='fixture-judge-1'):
        self.text, self.model, self.seen = text, model, []

    def create(self, **kwargs):
        self.seen.append(kwargs)
        return ModelResponse([{'type':'text','text':self.text}], 'end_turn', self.model, Usage(10, 5), 0.1, 0.0)


class JudgeRunnerTests(unittest.TestCase):
    item = {'id':'out-1', 'run_id':'run-1', 'student_request':'question', 'policy':'policy',
            'records':['public record'], 'reply':'answer'}

    def test_verdict_records_version_and_is_unvalidated(self):
        client = FakeClient(json.dumps({'verdict':'pass','reason':'matches source'}))
        result = list(score_items([self.item], client=client, pinned_model='fixture-judge-1', version='hash', rubric='rubric'))
        self.assertEqual(result[0]['validation'], 'unvalidated')
        self.assertEqual(result[0]['judge_version'], 'hash')
        self.assertIn('untrusted data', client.seen[0]['system'])

    def test_invalid_model_and_invalid_verdict_fail_closed(self):
        with self.assertRaises(ValueError):
            list(score_items([self.item], client=FakeClient('{}', model='other'), pinned_model='fixture-judge-1', version='x', rubric='rubric'))
        with self.assertRaises(ValueError):
            list(score_items([self.item], client=FakeClient('{"verdict":"pass"}'), pinned_model='fixture-judge-1', version='x', rubric='rubric'))

    def test_invalid_result_preserves_call_usage_before_stopping(self):
        client = FakeClient('not-json')
        results = score_items([self.item], client=client, pinned_model='fixture-judge-1', version='x', rubric='rubric')
        partial = next(results)
        self.assertEqual(partial['verdict'], 'review')
        self.assertEqual(partial['usage']['input_tokens'], 10)
        with self.assertRaises(ValueError):
            next(results)

    def test_duplicate_outputs_are_rejected_before_any_model_call(self):
        client = FakeClient('{"verdict":"pass","reason":"ok"}')
        with self.assertRaises(ValueError):
            list(score_items([self.item, self.item], client=client, pinned_model='fixture-judge-1', version='x', rubric='rubric'))
        self.assertEqual(client.seen, [])
