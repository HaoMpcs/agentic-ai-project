"""Scenario 4 must use a deterministic workflow as well as a grounded check."""
import json
from pathlib import Path

from harness import runner, tasks
from tests.support import ScratchTest


class Launch04Tests(ScratchTest):
    def test_workflow_and_rejects_agent_route_or_model_call(self):
        path = "tasks/launch/scenario_04_workflow.yaml"
        record = self.run_task(path, "launch04-check", backend="tests.fakes:GoodAgent")
        self.assertTrue(record["passed"], record)
        task = tasks.load(Path(path))
        original = [json.loads(line) for line in Path(record["trace"]).read_text().splitlines()]
        for mode in ("agent_route", "model_call"):
            with self.subTest(mode=mode):
                lines = [dict(x) for x in original]
                if mode == "agent_route":
                    next(x for x in lines if x.get("type") == "routing")["route"] = "agent"
                else:
                    lines.append({"type": "model_call", "purpose": "unexpected"})
                altered = self.tmp / f"{mode}.jsonl"
                altered.write_text("".join(json.dumps(x) + "\n" for x in lines))
                result = runner.run_check(task, record["run_id"], "launch04-check", 1,
                                          replies=record["replies"], trace_path=altered)
                self.assertFalse(result["passed"], result)
                self.assertIn("workflow", result["reason"].lower())
