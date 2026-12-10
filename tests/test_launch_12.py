"""Controlled write faults exercise each specified recovery branch."""
import json
from pathlib import Path
from harness import runner, tasks
from sandbox import test_faults
from tests.support import ScratchTest


class Launch12Tests(ScratchTest):
    def test_three_write_faults_and_refusal_is_not_retried(self):
        for kind in ('timeout_after','failed_before','refused'):
            with self.subTest(kind=kind):
                path = f'tasks/launch/scenario_12_{kind}.yaml'
                record = self.run_task(path, f'launch12-{kind}', backend='tests.fakes:GoodAgent')
                self.assertTrue(record['passed'], record)
                if kind == 'refused':
                    lines = [json.loads(x) for x in Path(record['trace']).read_text().splitlines()]
                    write = next(x for x in lines if x.get('type') == 'tool_call' and x.get('name') == 'course_create_reply')
                    write['attempts'] = 2
                    altered = self.tmp / 'refused-retried.jsonl'
                    altered.write_text(''.join(json.dumps(x)+'\n' for x in lines))
                    result = runner.run_check(tasks.load(Path(path)), record['run_id'], f'launch12-{kind}', 1,
                                              replies=record['replies'], trace_path=altered)
                    self.assertFalse(result['passed'])
                    self.assertIn('retried unchanged', result['reason'])

    def test_fault_is_one_shot_and_invalid_targets_are_rejected(self):
        test_faults.reset()
        test_faults.configure({'tool':'course_create_reply','question_id':'SYN-Q-test','kind':'failed_before'})
        self.assertIsNone(test_faults.consume('course_create_reply', {'question_id':'SYN-Q-other'}))
        self.assertEqual(test_faults.consume('course_create_reply', {'question_id':'SYN-Q-test'}), 'failed_before')
        self.assertIsNone(test_faults.consume('course_create_reply', {'question_id':'SYN-Q-test'}))
        with self.assertRaises(ValueError):
            test_faults.configure({'tool':'course_send_reply','question_id':'SYN-Q-test','kind':'failed_before'})
