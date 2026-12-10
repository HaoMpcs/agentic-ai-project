"""The stop check must not pass when required evidence is missing."""
from pathlib import Path
from harness import runner, tasks
from tests.support import ScratchTest


class Launch13Tests(ScratchTest):
    def test_missing_snapshot_cannot_pass(self):
        path = 'tasks/launch/scenario_13_stop_waiting.yaml'
        record = self.run_task(path, 'launch13-check', backend='tests.fakes:GoodAgent')
        (self.state_dir / 'course_records_before.json').unlink()
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch13-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('Missing pre-run', result['reason'])
