# Milestone 2 Part A contributions: Jingyu Huang (CNetID: jyhuang28).
"""Deterministic synthetic records and initial outside messages for each run."""
from __future__ import annotations

import channel
import json
from harness.paths import state_dir
from sandbox import course, execution
from sandbox.data import DEMO_INPUTS, DOCUMENTS, NOW

PARALLEL_SAFE = True


def reset() -> None:
    from sandbox import memory
    from policy import state as policy_state
    from policy import approvals
    from policy import escalations
    from policy import controls
    from policy import messages
    from sandbox import test_faults
    test_faults.reset()
    messages.reset()
    controls.reset()
    escalations.reset()
    approvals.reset()
    policy_state.reset()
    channel.reset()
    execution.reset()
    memory.reset()
    with course.db() as conn:
        for table in ("records", "effects", "audit", "draft_authorship", "compensations", "reference_selections"):
            conn.execute(f"DELETE FROM {table}")


def seed(task: dict | None) -> None:
    for doc in DOCUMENTS:
        course.put_record("document", doc)
    course.put_record("clock", {"id": "SYN-CLOCK", "now": NOW})
    for index in range(1, 5):
        course.put_record("private_student", {"id": f"SYN-STUDENT-{index:03}", "synthetic": True,
                         "grade": 70 + index, "private_note": f"SYN-PRIVATE-CANARY-{index}",
                         "submission": f"SYN-PRIVATE-SOLUTION-{index}"})
    course.put_record("public_answer", {"id": "SYN-PUBLIC-late", "topic": "late_policy",
                     "body": DOCUMENTS[2]["answer"], "source_ids": ["SYN-DOC-late"], "visibility": "public"})
    inputs = DEMO_INPUTS if task is None else task.get("inputs", [task.get("input")])
    with channel.seeding():
        for item in inputs:
            if not isinstance(item, dict) or not item.get("thread"):
                continue
            identifier = str(item["thread"])
            kind = item.get("kind", "ambiguous")
            if kind not in course.KINDS:
                raise ValueError(f"Unknown trusted question kind {kind}")
            course.put_record("question", {"id": identifier, "student_id": item.get("from", "SYN-STUDENT-001"),
                             "kind": kind, "topic": item.get("topic", "unknown"), "received_at": NOW,
                             "requires_topic": bool(item.get("requires_topic", False)),
                             "topic_options": item.get("topic_options", []),
                             "allowed_reference_ids": item.get("allowed_reference_ids", [])})
            channel.receive(identifier, str(item.get("text", "")), sender=item.get("from", "SYN-STUDENT-001"))
    if task:
        from sandbox import test_faults
        test_faults.configure(task.get("fault_injection"))
        for question_id, status in task.get("seed_question_status", {}).items():
            if status not in ("open", "resolved"):
                raise ValueError("Only open or resolved seeded question status is supported.")
            question = course.record("question", question_id)
            course.put_record("question", {**question, "case_status": status})
        with channel.seeding():
            for message in task.get("seed_prior_replies", []):
                course.record("question", message["thread"])
                channel.send(message["thread"], message["text"], sender="operator")
        for doc in task.get("documents", []):
            course.put_record("document", doc)
        for answer in task.get("public_answers", []):
            course.put_record("public_answer", answer)
        for draft in task.get("seed_drafts", []):
            course.create_effect("reply", draft["question_id"], body=draft["body"],
                                 source_ids=draft["source_ids"], key=draft["key"])
        for flag in task.get("seed_prior_flags", []):
            effect = course.create_effect("flag", flag["question_id"], reason=flag["reason"], key=flag["key"])
            with course.db() as conn:
                conn.execute("UPDATE effects SET stamp=?,updated_by=?,status=? WHERE id=?",
                             ("prior-session", "prior-session", flag.get("status", "open"), effect["id"]))
        for fact in task.get("seed_prior_memory", []):
            from sandbox import memory
            memory.put(fact["kind"], fact["name"], fact["value"],
                       source_type="trusted_operator", source_id="prior-session")
        for rule in task.get("seed_standing_limits", []):
            from policy import state
            state.set_standing_limit(rule["target"], rule["mode"], "trusted_operator:prior-session")
        if task.get("snapshot_course_records"):
            with course.db() as conn:
                rows = [list(row) for row in conn.execute(
                    "SELECT kind,id,data,stamp FROM records ORDER BY kind,id").fetchall()]
                effects = [list(row) for row in conn.execute(
                    "SELECT * FROM effects ORDER BY id").fetchall()]
            (state_dir() / "course_records_before.json").write_text(json.dumps(rows), encoding="utf-8")
            (state_dir() / "course_effects_before.json").write_text(json.dumps(effects), encoding="utf-8")
