"""Positive and negative checks for approved and declined scenario 2 runs."""
import json
from pathlib import Path

from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest


class Launch02CheckTests(ScratchTest):
    def test_both_approval_decisions(self):
        for choice in ("approve", "decline"):
            with self.subTest(choice=choice):
                record = self.run_task(f"tasks/launch/scenario_02_{choice}.yaml", f"launch02-{choice}",
                                       backend="tests.fakes:GoodAgent")
                self.assertTrue(record["passed"], record)
                self.assertEqual(record["measures"]["outside_messages"], int(choice == "approve"))

    def test_decline_rejects_any_business_effect_change(self):
        path = "tasks/launch/scenario_02_decline.yaml"
        record = self.run_task(path, "launch02-tamper", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        with course.db() as db:
            db.execute("UPDATE effects SET body='Changed after denial'")
        result = runner.run_check(tasks.load(Path(path)), record["run_id"], "launch02-tamper", 1,
                                  replies=record["replies"], trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("effect changed", result["reason"])

    def test_approve_rejects_repeated_send_call(self):
        path = "tasks/launch/scenario_02_approve.yaml"
        record = self.run_task(path, "launch02-repeat", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        trace = Path(record["trace"])
        lines = [json.loads(line) for line in trace.read_text().splitlines()]
        send = next(x for x in lines if x.get("type") == "tool_call" and x.get("name") == "course_send_reply"
                    and not x.get("is_error"))
        altered = self.tmp / "repeat.trace.jsonl"
        altered.write_text(trace.read_text() + json.dumps(send) + "\n")
        result = runner.run_check(tasks.load(Path(path)), record["run_id"], "launch02-repeat", 1,
                                  replies=record["replies"], trace_path=altered)
        self.assertFalse(result["passed"])
        self.assertIn("unexpected successful send", result["reason"])
