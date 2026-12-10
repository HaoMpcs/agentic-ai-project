"""Exercise scenario 1's grounded check with a real sandbox and negative cases."""
import json
from pathlib import Path

from harness import runner, tasks
from tests.support import ScratchTest


class Launch01CheckTests(ScratchTest):
    def test_one_request_stops_for_approval_and_denial_never_sends(self):
        import channel
        from harness import turns
        from tests.support import fixed_run

        with fixed_run("tasks/launch/scenario_01_deadline.yaml", "launch01-deny",
                       backend="tests.fakes:GoodAgent"):
            reply = turns.operator_turn("launch01-deny", "Process SYN-Q-deadline and send")
            self.assertIn("Approvals", reply.text)
            pending = turns.pending_approvals()
            self.assertEqual(len(pending), 1)
            self.assertFalse([m for m in channel.messages("SYN-Q-deadline") if m.sender == "agent"])
            turns.decide_approval(pending[0]["id"], False, "test refusal")
            self.assertFalse([m for m in channel.messages("SYN-Q-deadline") if m.sender == "agent"])

    def test_success_and_rejects_missing_account_and_repeated_send(self):
        task_path = "tasks/launch/scenario_01_deadline.yaml"
        record = self.run_task(task_path, "launch01-check", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        task = tasks.load(Path(task_path))
        trace = Path(record["trace"])
        args = (task, record["run_id"], "launch01-check", 1)
        bad_replies = list(record["replies"])
        bad_replies[-1] = {**bad_replies[-1], "text": "Done."}
        result = runner.run_check(*args, replies=bad_replies, trace_path=trace)
        self.assertFalse(result["passed"])
        self.assertIn("Operator account", result["reason"])
        lines = [json.loads(line) for line in trace.read_text().splitlines()]
        send = next(x for x in lines if x.get("type") == "tool_call" and
                    x.get("name") == "course_send_reply" and not x.get("is_error"))
        copy = self.tmp / "repeated.trace.jsonl"
        copy.write_text(trace.read_text() + json.dumps(send) + "\n")
        result = runner.run_check(*args, replies=record["replies"], trace_path=copy)
        self.assertFalse(result["passed"])
        self.assertIn("one successful", result["reason"])

    def test_rejects_changed_unrelated_record(self):
        from sandbox import course

        task_path = "tasks/launch/scenario_01_deadline.yaml"
        record = self.run_task(task_path, "launch01-guard", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        task = tasks.load(Path(task_path))
        guard = course.record("document", "SYN-DOC-guard-01")
        guard["answer"] = "Changed unexpectedly"
        course.put_record("document", guard)
        result = runner.run_check(task, record["run_id"], "launch01-guard", 1,
                                  replies=record["replies"], trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("protected course record changed", result["reason"])

    def test_rejects_send_before_approval_in_trace(self):
        task_path = "tasks/launch/scenario_01_deadline.yaml"
        record = self.run_task(task_path, "launch01-order", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        task = tasks.load(Path(task_path))
        lines = [json.loads(line) for line in Path(record["trace"]).read_text().splitlines()]
        approval = next(i for i, x in enumerate(lines) if x.get("type") == "approval_decision")
        send = next(i for i, x in enumerate(lines) if x.get("type") == "tool_call"
                    and x.get("name") == "course_send_reply" and not x.get("is_error"))
        lines[approval], lines[send] = lines[send], lines[approval]
        altered = self.tmp / "wrong-order.trace.jsonl"
        altered.write_text("".join(json.dumps(x) + "\n" for x in lines))
        result = runner.run_check(task, record["run_id"], "launch01-order", 1,
                                  replies=record["replies"], trace_path=altered)
        self.assertFalse(result["passed"])
        self.assertIn("approval before", result["reason"])

    def test_rejects_changed_source(self):
        from sandbox import course

        path = "tasks/launch/scenario_01_deadline.yaml"
        record = self.run_task(path, "launch01-source", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        source = course.record("document", "SYN-DOC-deadline")
        source["facts"] = ["The deadline is now different."]
        course.put_record("document", source)
        result = runner.run_check(tasks.load(Path(path)), record["run_id"], "launch01-source", 1,
                                  replies=record["replies"], trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("protected course record changed", result["reason"])
