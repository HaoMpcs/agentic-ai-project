"""Prior-session answers must match persisted state, not guesswork."""
from pathlib import Path
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch09Tests(ScratchTest):
    def test_previous_session_flags_and_rejects_state_changes(self):
        path = 'tasks/launch/scenario_09_history.yaml'
        record = self.run_task(path, 'launch09-test', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        with course.db() as db:
            db.execute("UPDATE effects SET status='cleared' WHERE question_id='SYN-Q-personal'")
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch09-test', 1,
                                  replies=record['replies'], trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('state changed', result['reason'])

    def test_rejects_unverified_operator_answer(self):
        path = 'tasks/launch/scenario_09_history.yaml'
        record = self.run_task(path, 'launch09-answer', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        replies = [{**record['replies'][0], 'text':'All cases are closed.'}]
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch09-answer', 1,
                                  replies=replies, trace_path=Path(record['trace']))
        self.assertFalse(result['passed'])
        self.assertIn('does not match', result['reason'])
