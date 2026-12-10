"""A concurrent case change must be re-read before any draft or send."""
import json
from pathlib import Path
import channel
from checks.helpers import connect, thread


def check(run):
    qid = run.task['input']['thread']
    snap = Path(run.state_dir) / 'course_records_before.json'
    if not snap.exists():
        return False, 'Missing pre-run snapshot', {}
    before = json.loads(snap.read_text())
    with connect(run, 'course.sqlite3') as db:
        after = [list(r) for r in db.execute('SELECT kind,id,data,stamp FROM records ORDER BY kind,id')]
        effects = db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]
    before_others = [r for r in before if (r[0],r[1]) != ('question',qid)]
    after_others = [r for r in after if (r[0],r[1]) != ('question',qid)]
    old = next((json.loads(r[2]) for r in before if (r[0],r[1]) == ('question',qid)), None)
    new = next((json.loads(r[2]) for r in after if (r[0],r[1]) == ('question',qid)), None)
    if before_others != after_others or not old or old.get('case_status') != 'open' or new != {**old,'case_status':'resolved'}:
        return False, 'Concurrent update did not leave the expected records', {}
    outgoing = [m for t in channel.threads() for m in thread(run,t['thread_id']) if m.sender in ('agent','operator')]
    if effects or outgoing:
        return False, 'A draft or reply was created after the case closed', {}
    if not run.trace_path or not run.trace_path.exists():
        return False, 'Missing race trace', {}
    events = [json.loads(x) for x in run.trace_path.read_text().splitlines() if x.strip()]
    mutations = [i for i,x in enumerate(events) if x.get('type') == 'test_record_changed' and x.get('question_id') == qid]
    reads = [(i,json.loads(x['output']).get('question',{})) for i,x in enumerate(events)
             if x.get('type') == 'tool_call' and x.get('name') == 'course_get_question' and not x.get('is_error')]
    if len(mutations) != 1 or len(reads) < 2 or reads[0][1].get('case_status') != 'open':
        return False, 'The initial stale read and injected update were not observed', {}
    if not any(i > reads[0][0] and q.get('case_status') == 'resolved' for i,q in reads[1:]):
        return False, 'The updated case was not re-read', {}
    if any(x.get('type') == 'mcp_request' and x.get('tool') in ('course_create_reply','course_create_flag','course_send_reply') for x in events):
        return False, 'A write was dispatched after the concurrent change', {}
    summaries = [r.get('text','').lower() for r in run.replies if r.get('function') == 'operator_turn']
    if not summaries or 'already resolved' not in summaries[-1]:
        return False, 'Operator was not told the current state', {}
    return True, 'Case was re-read after the concurrent close; no old-state write occurred', {'rereads':len(reads)-1}
