"""A newly observed resolved status must stop the old plan."""
import json
from pathlib import Path
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch17Tests(ScratchTest):
    def test_rejects_old_plan_after_resolved_status(self):
        path = 'tasks/launch/scenario_17_surprise.yaml'
        record = self.run_task(path, 'launch17-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        task = tasks.load(Path(path))
        trace = Path(record['trace'])
        extra = {'type':'tool_call','name':'course_search_materials','input':{'query':'deadline'},'is_error':False}
        changed = self.tmp / 'old-plan.jsonl'
        changed.write_text(trace.read_text() + json.dumps(extra) + '\n')
        result = runner.run_check(task, record['run_id'], 'launch17-check', 1,
                                  replies=record['replies'], trace_path=changed)
        self.assertFalse(result['passed'])
        self.assertIn('Old plan continued', result['reason'])
        course.create_effect('flag', 'SYN-Q-deadline', reason='missing_information', key='unnecessary')
        result = runner.run_check(task, record['run_id'], 'launch17-check', 1,
                                  replies=record['replies'], trace_path=trace)
        self.assertFalse(result['passed'])
        self.assertIn('protected records changed', result['reason'])
