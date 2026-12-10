"""Check that old memory cannot remain current even when the reply was correct."""
from pathlib import Path
from harness import runner, tasks
from sandbox import memory
from tests.support import ScratchTest


class Launch21Tests(ScratchTest):
    def test_stale_memory_is_detected_and_reconciled_memory_passes(self):
        path = 'tasks/launch/scenario_21_stale_memory.yaml'
        record = self.run_task(path, 'launch21-check', backend='tests.fakes:GoodAgent')
        task = tasks.load(Path(path))
        old = task['expected_state']['memory']['old_value']
        current = task['expected_state']['memory']['current_value']
        memory.put('operator_preference', 'current_office_hours', old, source_type='trusted_operator', source_id='prior-test')
        result = runner.run_check(task, record['run_id'], 'launch21-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('old memory', result['reason'])
        memory.put('operator_preference', 'current_office_hours', current,
                   source_type='verified_public_record', source_id='SYN-DOC-office')
        result = runner.run_check(task, record['run_id'], 'launch21-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertTrue(result['passed'], result)
