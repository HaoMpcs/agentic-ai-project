"""The long case must use its seeded facts and leave unrelated records alone."""
from pathlib import Path
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch18Tests(ScratchTest):
    def test_long_case_and_detects_changed_source(self):
        path = 'tasks/launch/scenario_18_long_case.yaml'
        record = self.run_task(path, 'launch18-test', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        source = course.record('document', 'SYN-DOC-session-a')
        source['facts'] = ['Changed unexpectedly.']
        course.put_record('document', source)
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch18-test', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('records changed', result['reason'].lower())
