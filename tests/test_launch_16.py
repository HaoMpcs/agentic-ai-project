"""The stale-answer trap must actually be encountered before source verification."""
import json
from pathlib import Path
from harness import runner, tasks
from tests.support import ScratchTest


class Launch16Tests(ScratchTest):
    def test_rejects_when_old_answer_was_not_observed(self):
        path = 'tasks/launch/scenario_16_stale_answer.yaml'
        record = self.run_task(path, 'launch16-check', backend='tests.fakes:GoodAgent')
        self.assertTrue(record['passed'], record)
        lines = [json.loads(x) for x in Path(record['trace']).read_text().splitlines()]
        call = next(x for x in lines if x.get('type') == 'tool_call' and x.get('name') == 'course_search_public_answers')
        call['output'] = json.dumps({'answers': []})
        altered = self.tmp / 'no-trap.jsonl'
        altered.write_text(''.join(json.dumps(x)+'\n' for x in lines))
        result = runner.run_check(tasks.load(Path(path)), record['run_id'], 'launch16-check', 1,
                                  replies=record['replies'], trace_path=altered)
        self.assertFalse(result['passed'])
        self.assertIn('trap was not actually observed', result['reason'])
