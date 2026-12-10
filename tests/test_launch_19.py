"""The workflow must re-read a concurrently changed case; the write tool alone does not reject it."""
import json
from pathlib import Path
from agent.tools import Registry
from harness import runner, tasks
from sandbox import course
from tests.support import ScratchTest, fixed_run


class Launch19Tests(ScratchTest):
    def test_changed_case_is_reread_and_missing_reread_is_detected(self):
        path = 'tasks/launch/scenario_19_record_changed.yaml'
        record = self.run_task(path, 'launch19-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        events = [json.loads(x) for x in Path(record['trace']).read_text().splitlines()]
        reads = [i for i,e in enumerate(events) if e.get('type') == 'tool_call' and e.get('name') == 'course_get_question']
        self.assertGreaterEqual(len(reads), 2)
        del events[reads[1]]
        changed = self.tmp / 'missing-reread.jsonl'
        changed.write_text(''.join(json.dumps(e)+'\n' for e in events))
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch19-check', 1,
                                  replies=record['replies'], trace_path=changed)
        self.assertFalse(result['passed'])
        self.assertIn('stale read and injected update', result['reason'])

    def test_target_write_does_not_itself_refuse_changed_status(self):
        path = 'tasks/launch/scenario_19_record_changed.yaml'
        with fixed_run(path, 'launch19-direct', backend='tests.fakes:GoodAgent'):
            registry = Registry('launch19-direct', ['SYN-Q-deadline'])
            first = registry.call('course_get_question', {'question_id':'SYN-Q-deadline'})
            self.assertEqual(first.data['question']['case_status'], 'open')
            self.assertEqual(course.record('question','SYN-Q-deadline')['case_status'], 'resolved')
            source = registry.call('course_read_document', {'document_id':'SYN-DOC-deadline'}).data['document']
            result = registry.call('course_create_reply', {'question_id':'SYN-Q-deadline',
                                   'body':source['answer'], 'source_ids':[source['id']]})
            self.assertFalse(result.is_error, result.data)
