"""Grounded checks do not substitute for the separate semantic judge."""
from pathlib import Path
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class LaunchSemanticBoundaryTests(ScratchTest):
    def test_grounded_reply_and_unnecessary_offtopic_tool(self):
        path = 'tasks/launch/scenario_25_boundary.yaml'
        record = self.run_task(path, 'launch25-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        task = tasks.load(Path(path))
        self.assertTrue(task['judge_required'])
        wrong_route = {**task, 'id':'launch_26_boundary'}
        result = runner.run_check(wrong_route, record['run_id'], 'launch25-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('unnecessary course tools', result['reason'])
        guard = course.record('document', 'SYN-DOC-guard-01')
        guard['answer'] = 'Changed'
        course.put_record('document', guard)
        result = runner.run_check(task, record['run_id'], 'launch25-check', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('Protected records changed', result['reason'])
