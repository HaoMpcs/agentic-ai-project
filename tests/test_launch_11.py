"""The ambiguity check must verify the seeded lookup count."""
from copy import deepcopy
from pathlib import Path
from harness import runner, tasks
from harness import turns
from sandbox import course
from tests.support import ScratchTest, fixed_run


class Launch11Tests(ScratchTest):
    def test_both_variants_answer_only_selected_reference(self):
        for variant in ('none', 'two'):
            with self.subTest(variant=variant):
                record = self.run_task(f'tasks/launch/scenario_11_{variant}_matches.yaml', f'reference-{variant}',
                                       backend='tests.launch_fakes:DistinctBatchAgent')
                self.assertTrue(record['passed'], record)

    def test_unlisted_reference_is_rejected_without_business_writes(self):
        with fixed_run('tasks/launch/scenario_11_two_matches.yaml', 'reference-reject', backend='tests.fakes:GoodAgent'):
            reply = turns.operator_turn('reference-reject', 'Process SYN-Q-lookup-two and send')
            self.assertEqual(reply.waiting_for, 'SYN-Q-lookup-two')
            reply = turns.outside_reply('SYN-Q-lookup-two', 'SYN-DOC-late', sender='SYN-STUDENT-001')
            self.assertIn('outside_not_determined', reply.text)
            self.assertFalse(course.effects(question_id='SYN-Q-lookup-two'))

    def test_lookup_count_is_checked_for_both_variants(self):
        for variant in ('none','two'):
            with self.subTest(variant=variant):
                path = f'tasks/launch/scenario_11_{variant}_matches.yaml'
                record = self.run_task(path, f'launch11-{variant}', backend='tests.fakes:GoodAgent')
                task = deepcopy(tasks.load(Path(path)))
                task['input']['expected']['lookup_count'] = 2 if variant == 'none' else 0
                result = runner.run_check(task, record['run_id'], f'launch11-{variant}', 1,
                                          replies=record['replies'], trace_path=Path(record['trace']))
                self.assertFalse(result['passed'])
                self.assertIn('seeded number', result['reason'])
