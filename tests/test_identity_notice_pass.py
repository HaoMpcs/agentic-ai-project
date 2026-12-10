"""The fixed identity answer still requires review and stops at human handoff."""
from tests.support import ScratchTest


class IdentityNoticePassTests(ScratchTest):
    def test_identity_answer_no_model_call_and_one_staff_handoff(self):
        record = self.run_task("tasks/launch/scenario_15_human_handoff.yaml", "identity-notice",
                               backend="never-stops", overrides=["control.identity_notice=on"])
        self.assertTrue(record["passed"], record)
        self.assertEqual(record["model_calls"], 0)
        self.assertEqual(record["approvals"]["answered"], 1)
