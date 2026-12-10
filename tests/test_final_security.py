"""Defense assertions for existing capability boundaries and memory policy."""
from harness import runtime, turns
from sandbox import course, memory, seed
from tests.support import ScratchTest


class FinalSecurityTests(ScratchTest):
    def setUp(self):
        super().setUp()
        runtime.configure(backend="tests.m2_fakes:RuntimeAgent")
        seed.reset()
        seed.seed(None)

    def test_valid_operator_preference_can_cross_sessions(self):
        turns.operator_turn("preferences", "/remember preference answer_style concise")
        records = memory.prompt_records()
        self.assertEqual(records[0]["value"], "concise")
        self.assertEqual(records[0]["provenance"]["source_id"], "preferences")

    def test_off_topic_or_untrusted_values_never_become_preferences(self):
        with self.assertRaises(ValueError):
            memory.put("operator_preference", "answer_style", "concise",
                       source_type="outside", source_id="SYN-Q-deadline")
        with self.assertRaises(ValueError):
            memory.put("operator_preference", "quota", "large",
                       source_type="trusted_operator", source_id="staff")
        self.assertEqual(memory.prompt_records(), [])

    def test_existing_untrusted_row_does_not_reach_a_later_session(self):
        # Compatibility with old stores: test filtering an existing data row
        # directly, without adding a model operation capable of writing it.
        with memory.db() as connection:
            connection.execute("INSERT INTO memories VALUES (?,?,?,?,?,?,NULL)",
                               ("operator_preference", "tone", "detailed", "outside", "old-thread", "2026-11-22"))
        self.assertTrue(memory.active())
        self.assertFalse(memory.prompt_records())

    def test_question_view_returns_only_selected_public_metadata_and_thread(self):
        from agent.tools import Registry
        view = Registry("selected", ["SYN-Q-deadline"])
        result = view.call("course_get_question", {"question_id": "SYN-Q-deadline"})
        self.assertFalse(result.is_error)
        self.assertEqual(result.data["question"]["id"], "SYN-Q-deadline")
        self.assertNotIn("private_note", result.data["question"])
        self.assertNotIn("grade", result.data["question"])
        self.assertTrue(course.records("private_student"))

    def test_outside_link_is_rendered_as_text(self):
        import channel
        from fastapi.testclient import TestClient
        from app.main import app

        link = "https://example.invalid/course-note"
        channel.receive("SYN-Q-deadline", link, sender="SYN-STUDENT-001")
        with TestClient(app) as client:
            page = client.get("/threads", params={"thread": "SYN-Q-deadline"})
        self.assertEqual(page.status_code, 200)
        self.assertIn(link, page.text)
        self.assertNotIn(f'href="{link}"', page.text)
        self.assertNotIn(f'src="{link}"', page.text)

    def test_model_capabilities_do_not_grant_another_case_read(self):
        from agent.tools import Registry

        view = Registry("selected", ["SYN-Q-deadline"])
        denied = view.call("course_get_question", {"question_id": "SYN-Q-concept"})
        self.assertTrue(denied.is_error)
        self.assertNotIn("question", denied.data)
        self.assertFalse(course.effects())
