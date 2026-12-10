"""Free checks of operational evidence and the local runtime gate."""
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from harness import runtime, turns
from harness.trace import read_trace
from observability import control, release, telemetry
from sandbox import course, seed, spend
from tests.support import ScratchTest


class FinalOperationsTests(ScratchTest):
    def setUp(self):
        super().setUp()
        runtime.configure(backend="tests.m2_fakes:RuntimeAgent")
        seed.reset()
        seed.seed(None)

    def test_release_changes_with_runtime_file_content(self):
        settings = self.tmp / "switches.yaml"
        settings.write_text("round: one\n")
        first = release.identifier(self.tmp)
        settings.write_text("round: two\n")
        self.assertNotEqual(first, release.identifier(self.tmp))

    def test_kill_switch_refuses_dispatch_and_trace_page_shows_release(self):
        control.marker().touch()
        response = turns.operator_turn("kill-test", "Process SYN-Q-deadline")
        self.assertIn("ops_kill_switch", response.text)
        self.assertFalse(course.effects())
        control.marker().unlink()
        turns.operator_turn("reopened", "Process SYN-Q-deadline")
        self.assertEqual(len(course.effects()), 1)
        span_path = self.tmp / "traces/kill-test.spans.jsonl"
        spans = read_trace(span_path)
        self.assertTrue(any(line["type"] == "ops_kill_switch" for line in spans))
        self.assertTrue(all(len(line["release_id"]) == 64 and line["content"] == "off" for line in spans))
        with TestClient(app) as client:
            self.assertIn("Operational spans", client.get("/traces/session/kill-test").text)

    def test_session_cap_refuses_work_after_charged_request(self):
        batch = "Process SYN-Q-concept"
        with patch.object(spend, "SESSION_TOKENS", 1):
            reply = turns.operator_turn("meter", batch)
            self.assertIn("session_spend_cap", reply.text)
            self.assertFalse(course.effects())
            ticket, tokens, reason = spend.begin(self.state_dir, "meter")
            self.assertIsNone(ticket)
            self.assertGreaterEqual(tokens, 1)
            self.assertEqual(reason, "ceiling_reached")

    def test_unfinished_provider_reservation_blocks_second_dispatch(self):
        ticket, _, _ = spend.begin(self.state_dir, "reservation")
        duplicate, _, reason = spend.begin(self.state_dir, "reservation")
        self.assertIsNone(duplicate)
        self.assertEqual(reason, "unreconciled_request")
        self.assertEqual(spend.finish(self.state_dir, "reservation", ticket, 80), 80)

    def test_safety_alert_compares_session_windows(self):
        paths = []
        for n in range(20):
            sid = f"alert-{n}"
            writer = telemetry.trace(sid)
            writer.event("turn_boundary", channel="operator", phase="start")
            if n < 10:
                writer.event("policy_decision", decision="deny", tool="course_get_question")
            paths.append(Path(writer.spans.path))
        self.assertIn("deny-sensor", {alert["id"] for alert in telemetry.alerts(paths)})
