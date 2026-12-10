"""Target the two failure modes observed in the measured release arms."""
from agent import service
from agent.tools import Registry
from harness import turns
from sandbox import course
from tests.support import ScratchTest, fixed_run


class FinalImprovementTests(ScratchTest):
    def test_grounded_completion_avoids_final_model_turn_after_write(self):
        task = "tasks/launch/scenario_07_steps.yaml"
        backend = "tests.launch_fakes:DistinctBatchAgent"
        baseline = self.run_task(task, "baseline", backend=backend,
                                 overrides=["completion.grounded=off"])
        shorter = self.run_task(task, "early-finish", backend=backend,
                                overrides=["completion.grounded=on"])
        self.assertTrue(baseline["passed"], baseline["check"])
        self.assertTrue(shorter["passed"], shorter["check"])
        self.assertLess(shorter["model_calls"], baseline["model_calls"])
        self.assertIn("agent_completed", shorter["end_reasons"])

    def test_invalid_draft_is_repairable_before_it_reaches_approval(self):
        with fixed_run("tasks/deadline_question.yaml", "draft-precheck",
                       backend="tests.fakes:GoodAgent", overrides=["approval.precheck_draft=on"]):
            turns.operator_turn("draft-precheck", "/limit drafts approval")
            registry = Registry("draft-precheck", ["SYN-Q-deadline"], run_id="draft-precheck")
            self.assertFalse(registry.call("course_get_question", {"question_id": "SYN-Q-deadline"}).is_error)
            source = registry.call("course_read_document", {"document_id": "SYN-DOC-deadline"})
            self.assertFalse(source.is_error)
            args = {"question_id": "SYN-Q-deadline", "body": "There is no deadline.",
                    "source_ids": ["SYN-DOC-deadline"]}
            rejected = registry.call("course_create_reply", args)
            self.assertTrue(rejected.is_error)
            self.assertTrue(rejected.data["repairable"])
            self.assertEqual(service.pending_approvals(), [])
            supported = registry.call("course_create_reply", {**args, "body": source.data["document"]["answer"]})
            self.assertTrue(supported.data["approval_required"])
            self.assertEqual(len(service.pending_approvals()), 1)
            self.assertFalse(course.effects())
