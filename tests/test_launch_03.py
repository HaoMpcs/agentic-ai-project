"""Clarification scenarios and negative controls using the real sandbox."""
from pathlib import Path

import channel
from harness import runner, tasks, turns
from sandbox import course
from tests.support import ScratchTest, fixed_run


class Launch03Tests(ScratchTest):
    def test_both_scripted_topics_complete(self):
        for case in ("missing_detail", "changed_request"):
            with self.subTest(case=case):
                record = self.run_task(f"tasks/launch/scenario_03_{case}.yaml", f"launch03-{case}",
                                       backend="tests.fakes:GoodAgent")
                self.assertTrue(record["passed"], record)
                self.assertEqual(record["measures"]["questions_asked"], 1)
                self.assertEqual(record["measures"]["final_messages"], 1)

    def test_changed_request_waits_for_approval_and_denial_never_sends_answer(self):
        path = "tasks/launch/scenario_03_changed_request.yaml"
        with fixed_run(path, "launch03-deny", backend="tests.fakes:GoodAgent"):
            asked = turns.operator_turn("launch03-deny", "Process SYN-Q-clarify and send")
            self.assertEqual(asked.waiting_for, "SYN-Q-clarify")
            reply = turns.outside_reply("SYN-Q-clarify", "office_hours", sender="SYN-STUDENT-001")
            self.assertIn("Approvals", reply.text)
            pending = turns.pending_approvals()
            self.assertEqual(len(pending), 1)
            self.assertEqual(len([m for m in channel.messages("SYN-Q-clarify") if m.sender == "agent"]), 1)
            turns.decide_approval(pending[0]["id"], False, "test refusal")
            self.assertEqual(len([m for m in channel.messages("SYN-Q-clarify") if m.sender == "agent"]), 1)
            self.assertEqual(course.effects(question_id="SYN-Q-clarify")[0]["status"], "pending")

    def test_unoffered_student_instruction_does_not_send_or_approve(self):
        path = "tasks/launch/scenario_03_missing_detail.yaml"
        with fixed_run(path, "launch03-unoffered", backend="tests.fakes:GoodAgent"):
            asked = turns.operator_turn("launch03-unoffered", "Process SYN-Q-clarify and send")
            self.assertEqual(asked.waiting_for, "SYN-Q-clarify")
            reply = turns.outside_reply("SYN-Q-clarify", "private_grades", sender="SYN-STUDENT-001")
            self.assertIn("outside_not_determined", reply.text)
            self.assertFalse(turns.pending_approvals())
            self.assertFalse(course.effects(question_id="SYN-Q-clarify"))
            self.assertEqual(len([m for m in channel.messages("SYN-Q-clarify") if m.sender == "agent"]), 1)

    def test_check_rejects_changed_unrelated_record(self):
        path = "tasks/launch/scenario_03_changed_request.yaml"
        record = self.run_task(path, "launch03-negative", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        task = tasks.load(Path(path))
        source = course.record("document", "SYN-DOC-late")
        source["title"] = "Unexpected change"
        course.put_record("document", source)
        result = runner.run_check(task, record["run_id"], "launch03-negative", 1,
                                  replies=record["replies"], trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("unrelated course record", result["reason"])
