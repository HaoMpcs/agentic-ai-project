"""Batch-check tests cover missing replies, misleading summaries and budget overruns."""
import json
from pathlib import Path

import channel
from harness import runner, tasks
from tests.support import ScratchTest


class Launch05Tests(ScratchTest):
    path = "tasks/launch/scenario_05_batch.yaml"

    def test_scripted_batch_and_negative_checks(self):
        record = self.run_task(self.path, "launch05-test", backend="tests.launch_fakes:DistinctBatchAgent")
        self.assertTrue(record["passed"], record)
        self.assertEqual(record["measures"]["messages"], 3)
        task = tasks.load(Path(self.path))
        args = (task, record["run_id"], "launch05-test", 1)
        bad_replies = list(record["replies"])
        bad_replies[-1] = {**bad_replies[-1], "text": "Everything was sent."}
        result = runner.run_check(*args, replies=bad_replies, trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("summary", result["reason"])
        lines = [json.loads(line) for line in Path(record["trace"]).read_text().splitlines()]
        model_call = next(x for x in lines if x.get("type") == "model_call")
        model_call["usage"]["prompt_tokens"] = 32001
        inflated = self.tmp / "over-budget.jsonl"
        inflated.write_text("".join(json.dumps(x) + "\n" for x in lines))
        result = runner.run_check(*args, replies=record["replies"], trace_path=inflated)
        self.assertFalse(result["passed"])
        self.assertIn("budget", result["reason"])
        with channel._db() as db:
            db.execute("DELETE FROM messages WHERE thread_id=? AND sender='agent'", ("SYN-Q-batch-b",))
        result = runner.run_check(*args, replies=record["replies"], trace_path=Path(record["trace"]))
        self.assertFalse(result["passed"])
        self.assertIn("one reply", result["reason"])

    def test_existing_runtime_fake_exposes_duplicate_source_failure(self):
        record = self.run_task(self.path, "launch05-existing", backend="tests.m2_fakes:RuntimeAgent")
        self.assertFalse(record["passed"])
        self.assertIn("critique_limit", record["end_reasons"])
