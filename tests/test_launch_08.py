"""A waiting task can be replaced without finishing the abandoned work."""
from pathlib import Path
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch08Tests(ScratchTest):
    def test_replace_waiting_task_and_rejects_old_task_write(self):
        path = 'tasks/launch/scenario_08_operator_change.yaml'
        record = self.run_task(path, 'launch08-test', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        course.create_effect('flag', 'SYN-Q-clarify', reason='missing_information', key='old-write')
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch08-test', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('replacement task', result['reason'])
