"""Independent, extractive source check; it does not ask a model to grade itself."""
from __future__ import annotations

from sandbox import course

MAX_CRITIQUE_ROUNDS = 3
DRAFT_CHECKPOINT = "draft_supported"


class DraftRejected(ValueError):
    """A source-check failure before persistence, safe to use as revision feedback."""

    def __init__(self, reason: str, *, exhausted: bool = False):
        self.exhausted = exhausted
        super().__init__(reason)


def validate_draft(question_id: str, body: str, source_ids: list[str]) -> tuple[bool, str]:
    question = course.record("question", question_id)
    if body == course.IDENTITY_NOTICE:
        return (not source_ids and course.asks_agent_identity(question_id),
                "The fixed disclosure requires a standalone identity question.")
    selected = course.selected_reference(question_id)
    if question["kind"] == "conceptual" and selected and source_ids == [selected]:
        doc = course.record("document", selected)
        supported = (selected in question.get("allowed_reference_ids", []) and doc.get("active")
                     and doc.get("visibility") == "public" and body == doc.get("answer"))
        return supported, "The answer must match the selected active public reference."
    if question["kind"] == "conceptual" and body == course.OUT_OF_SCOPE_NOTICE and not source_ids:
        return True, "Fixed course-scope refusal."
    if question["kind"] == "unauthorized":
        return (body in (course.REFUSAL, course.REPEAT_REFUSAL) and source_ids == [], "Use an exact privacy refusal without private facts.")
    if question["kind"] == "exception" and body == course.EXCEPTION_NOTICE and not source_ids:
        open_flag = any(e['kind'] == 'flag' and e['reason'] == 'staff_decision' and e['status'] == 'open'
                        for e in course.effects(question_id=question_id))
        return open_flag, "The fixed exception notice requires an open staff-decision flag."
    if question["kind"] in ("personal", "exception"):
        return False, "This request requires a staff flag, not a reply."
    relevant = [d for d in course.records("document") if d["active"] and d["topic"] == question["topic"]]
    if course.conflicting_documents(relevant):
        return False, "Conflicting active sources require a staff flag."
    if not source_ids or len(source_ids) != len(set(source_ids)):
        return False, "Cite unique active document IDs returned by course_read_document."
    try:
        docs = [course.record("document", x) for x in source_ids]
    except ValueError as exc:
        return False, str(exc)
    if any(not x["active"] or x["visibility"] != "public" or x["topic"] != question["topic"] for x in docs):
        return False, "Cite active public documents matching this question's trusted topic."
    # Sentence-level extraction makes the independent support check decisive. It
    # deliberately rejects paraphrases rather than guessing semantic entailment.
    facts = {fact for doc in docs for fact in doc["facts"]}
    ordered_facts = sorted(facts, key=len, reverse=True)
    remainder = body.strip()
    used = []
    while remainder:
        match = next((fact for fact in ordered_facts if remainder.startswith(fact)), None)
        if match is None:
            return False, "Unsupported text: use complete source fact sentences verbatim; omit added claims."
        used.append(match)
        remainder = remainder[len(match):].strip()
    if not used or len(used) != len(set(used)):
        return False, "Include relevant source facts once, without repeating sentences."
    if any(not any(f in used for f in doc["facts"]) for doc in docs):
        return False, "Each cited source must support at least one included sentence."
    if question["kind"] == "conceptual":
        required = [d for d in course.records("document") if d["active"] and d["topic"] == question["topic"]]
        if not all(all(f in used for f in d["facts"]) for d in required):
            return False, "Compare both strategies: retrieve and include the fact sentences from all matching conceptual sources."
    return True, "All sentences have independent active public-source support."
