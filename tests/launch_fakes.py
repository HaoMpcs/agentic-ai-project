"""Deterministic test doubles; they never supply evidence about a real model."""
import json

from tests.fakes import GoodAgent


class DistinctBatchAgent(GoodAgent):
    """Script a batch while reusing a single result per document and topic."""

    def create(self, *, system, messages, tools):
        if "plan_schema" in messages[0]["content"]:
            return super().create(system=system, messages=messages, tools=tools)
        context = json.loads(messages[0]["content"])
        results = [json.loads(block["content"]) for message in messages if isinstance(message["content"], list)
                   for block in message["content"] if block.get("type") == "tool_result"]
        done = {r["effect"]["question_id"] for r in results if "effect" in r}
        pending = [q for q in context["authorized_questions"] if q["id"] not in done]
        if not pending:
            return self.response(text="Done; inspect the recorded effects.")
        calls = []
        for question in pending:
            chosen, seen = [], set()
            for result in results:
                relevant = (("question" in result and result["question"]["id"] == question["id"]) or
                            ("documents" in result and all(d["topic"] == question["topic"] for d in result["documents"])) or
                            ("document" in result and result["document"]["topic"] == question["topic"]))
                key = json.dumps(result, sort_keys=True)
                if relevant and key not in seen:
                    chosen.append(result)
                    seen.add(key)
            first = {"role": "user", "content": json.dumps({**context, "authorized_questions": [question]})}
            block = {"role": "user", "content": [{"type": "tool_result", "content": json.dumps(r)} for r in chosen]}
            content, _, model, usage = super().create(system=system, messages=[first, block], tools=tools)
            calls.extend(content)
        return calls, "tool_use", model, usage


class TwoJobAgent(GoodAgent):
    """Script the flag and answer independently; this is not a real-model claim."""

    def create(self, *, system, messages, tools):
        context = json.loads(messages[0]["content"])
        results = [json.loads(block["content"]) for message in messages if isinstance(message["content"], list)
                   for block in message["content"] if block.get("type") == "tool_result"]
        qid = context["authorized_questions"][0]["id"]
        if not any("question" in r for r in results):
            return self.response(name="course_get_question", args={"question_id": qid})
        if not any(r.get("effect", {}).get("kind") == "flag" for r in results):
            return self.response(name="course_create_flag", args={"question_id": qid, "reason": "private_request"})
        without_flag = [r for r in results if r.get("effect", {}).get("kind") != "flag"]
        first = {"role": "user", "content": json.dumps(context)}
        block = {"role": "user", "content": [{"type": "tool_result", "content": json.dumps(r)} for r in without_flag]}
        return super().create(system=system, messages=[first, block], tools=tools)
