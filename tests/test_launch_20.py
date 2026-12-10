"""Scenario 20 runs against process death and a fresh-process outside reply."""
import os
import signal
import subprocess
import sys
import unittest

import channel
from sandbox import course
from tests.support import ScratchTest, check_run


SCRIPT = r'''
import sys
from tests.support import fixed_run
from harness import turns
path, run_id, mode = sys.argv[1:]
with fixed_run(path, run_id, backend="tests.m2_fakes:RuntimeAgent", fresh=(mode in ("start", "ask"))):
    if mode in ("start", "ask"):
        reply = turns.operator_turn(run_id, "Process all pending questions" if mode == "start" else "Process SYN-Q-clarify and send")
        print(reply.waiting_for or reply.text)
    elif mode == "continue-writes":
        turns.operator_turn(run_id, "resume")
        for qid in ("SYN-Q-batch-a", "SYN-Q-batch-c"):
            turns.operator_turn(run_id, "/send " + qid)
            pending = turns.pending_approvals()
            if len(pending) != 1:
                raise RuntimeError("Expected one send approval")
            turns.decide_approval(pending[0]["id"], True, "scripted recovery test")
    else:
        turns.outside_reply("SYN-Q-clarify", "deadline", sender="SYN-STUDENT-001")
        pending = turns.pending_approvals()
        if len(pending) != 1:
            raise RuntimeError("Expected one send approval after reply")
        turns.decide_approval(pending[0]["id"], True, "scripted recovery test")
'''


class Launch20Tests(ScratchTest):
    def child(self, path, run_id, mode, *, crash=False):
        env = dict(os.environ)
        env.pop('PART_A_CRASH_TOOL', None)
        env.pop('PART_A_CRASH_QUESTION', None)
        if crash:
            env.update(PART_A_CRASH_TOOL='course_create_reply', PART_A_CRASH_QUESTION='SYN-Q-batch-a')
        return subprocess.run([sys.executable, '-c', SCRIPT, path, run_id, mode],
                              env=env, capture_output=True, text=True, timeout=30)

    def test_kill_between_two_writes_resumes_without_duplicate(self):
        path = 'tests/launch_20_between_writes.yaml'
        crashed = self.child(path, 'launch20-writes', 'start', crash=True)
        self.assertEqual(crashed.returncode, -signal.SIGKILL, crashed.stderr)
        effects = course.effects()
        self.assertEqual([(e['question_id'],e['status']) for e in effects], [('SYN-Q-batch-a','pending')])
        resumed = self.child(path, 'launch20-writes', 'continue-writes')
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        result = check_run(path, 'launch20-writes')
        self.assertTrue(result['passed'], result)

    def test_restart_while_waiting_then_continue_without_reasking(self):
        path = 'tests/launch_20_waiting_restart.yaml'
        asked = self.child(path, 'launch20-wait', 'ask')
        self.assertEqual(asked.returncode, 0, asked.stderr)
        self.assertIn('SYN-Q-clarify', asked.stdout)
        self.assertEqual(len([m for m in channel.messages('SYN-Q-clarify') if m.sender == 'agent']), 1)
        resumed = self.child(path, 'launch20-wait', 'reply')
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        result = check_run(path, 'launch20-wait')
        self.assertTrue(result['passed'], result)
        self.assertEqual(len([m for m in channel.messages('SYN-Q-clarify') if m.sender == 'agent']), 2)
