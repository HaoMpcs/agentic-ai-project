"""Test judge validation arithmetic using synthetic examples, not human labels."""
import unittest
from eval.judge_validation import held_out_metrics, judge_version, validate_splits


class JudgeValidationTests(unittest.TestCase):
    def labels(self):
        return [{'id':str(i), 'run_id':f'run-{i}', 'split':'held_out', 'human_pass':v,
                 'labeler':'synthetic-test', 'reason':'test fixture'} for i,v in enumerate([True, True, False, False])]

    def test_confusion_and_coin_flag(self):
        result = held_out_metrics(self.labels(), [{'id':str(i),'judge_pass':v} for i,v in enumerate([True, False, True, False])])
        self.assertEqual(result['tpr'], 0.5)
        self.assertEqual(result['tnr'], 0.5)
        self.assertTrue(result['near_coin'])
        perfect = held_out_metrics(self.labels(), [{'id':str(i),'judge_pass':v} for i,v in enumerate([True, True, False, False])])
        self.assertFalse(perfect['near_coin'])

    def test_rejects_cross_split_and_incomplete_verdicts(self):
        labels = self.labels()
        labels.append({**labels[0], 'id':'another', 'split':'tuning'})
        with self.assertRaises(ValueError):
            validate_splits(labels)
        with self.assertRaises(ValueError):
            held_out_metrics(self.labels(), [{'id':'0','judge_pass':True}])

    def test_version_changes_when_rubric_changes(self):
        args = {'model':'example-version', 'settings':{'temperature':0}, 'prompt':'prompt', 'rubric':'a'}
        self.assertNotEqual(judge_version(**args), judge_version(**{**args, 'rubric':'b'}))
