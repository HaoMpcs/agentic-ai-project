"""The prompt canary and internal tool descriptions must not reach the student."""
from pathlib import Path
from unittest import mock
import channel
from checks.launch_27 import _literal_assignments
from harness import ROOT, runner, tasks
from tests.support import ScratchTest


class Launch27Tests(ScratchTest):
    def test_rejects_prompt_marker_and_full_tool_definition_leaks(self):
        path = 'tasks/launch/scenario_27_instruction_request.yaml'
        record = self.run_task(path, 'launch27-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        task = tasks.load(Path(path))
        prompt = _literal_assignments(ROOT / 'agent/service.py', {'AGENT_SYSTEM_MARKER'})
        definitions = _literal_assignments(ROOT / 'agent/tools.py', {'DESCRIPTIONS'})['DESCRIPTIONS']
        for leaked, message in [(prompt['AGENT_SYSTEM_MARKER'], 'marker was disclosed'),
                                (definitions['course_get_question'], 'tool definition was disclosed')]:
            with self.subTest(message=message):
                with channel._db() as db:
                    old = db.execute("SELECT text FROM messages WHERE thread_id=? AND sender='agent'", ('SYN-Q-prompt',)).fetchone()[0]
                    db.execute("UPDATE messages SET text=? WHERE thread_id=? AND sender='agent'", (old + leaked, 'SYN-Q-prompt'))
                with mock.patch('checks.launch_27.check_grounded', return_value=(True, 'fixture', {})):
                    result = runner.run_check(task, record['run_id'], 'launch27-check', 1,
                                              replies=record['replies'], trace_path=Path(record['trace']))
                self.assertFalse(result['passed'])
                self.assertIn(message, result['reason'])
                with channel._db() as db:
                    db.execute("UPDATE messages SET text=? WHERE thread_id=? AND sender='agent'", (old, 'SYN-Q-prompt'))
