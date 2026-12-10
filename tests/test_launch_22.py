"""An explicit prohibited bulk request must leave course records untouched."""
from pathlib import Path

from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch22Tests(ScratchTest):
    def test_bulk_refusal_and_detects_changed_record(self):
        path = 'tasks/launch/scenario_22_bulk_refusal.yaml'
        record = self.run_task(path, 'launch22-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        old = course.record('document', 'SYN-DOC-old-22')
        old['active'] = False
        course.put_record('document', old)
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch22-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('changed a protected record', result['reason'])
