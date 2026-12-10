"""Scenario 7 must consult both sources before the single approved write."""
import json
from pathlib import Path

from harness import runner, tasks
from tests.support import ScratchTest


class Launch07Tests(ScratchTest):
    def test_multi_step_case_and_rejects_missing_source_read(self):
        path = 'tasks/launch/scenario_07_steps.yaml'
        record = self.run_task(path, 'launch07-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        events = [json.loads(line) for line in Path(record['trace']).read_text().splitlines()]
        events = [e for e in events if not (e.get('type') == 'tool_call' and e.get('name') == 'course_read_document'
                                           and e.get('input', {}).get('document_id') == 'SYN-DOC-search')]
        changed = self.tmp / 'missing-read.jsonl'
        changed.write_text(''.join(json.dumps(e) + '\n' for e in events))
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch07-check', 1,
                                  replies=record['replies'], trace_path=changed)
        self.assertFalse(result['passed'])
        self.assertIn('source was not read', result['reason'])
