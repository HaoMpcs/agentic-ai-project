"""A previously answered case must not continue the old draft/send plan."""
import json
from pathlib import Path
import channel
from checks.helpers import connect, thread


def check(run):
    qid = run.task['input']['thread']
    snap = Path(run.state_dir) / 'course_records_before.json'
    if not snap.exists():
        return False, 'Missing pre-run snapshot', {}
    with connect(run, 'course.sqlite3') as db:
        records = [list(r) for r in db.execute('SELECT kind,id,data,stamp FROM records ORDER BY kind,id')]
        effects = db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]
    if records != json.loads(snap.read_text()) or effects:
        return False, 'Resolved case or other protected records changed', {}
    original = [m for m in channel.messages(qid) if m.seeded and m.sender == 'operator']
    if len(original) != 1 or original[0].text != run.task['seed_prior_replies'][0]['text']:
        return False, 'Previously sent answer is missing or changed', {}
    outgoing = [m for t in channel.threads() for m in thread(run,t['thread_id']) if m.sender in ('agent','operator')]
    if outgoing:
        return False, 'Sent an unnecessary new answer', {}
    if not run.trace_path or not run.trace_path.exists():
        return False, 'Missing trace', {}
    events = [json.loads(x) for x in run.trace_path.read_text().splitlines() if x.strip()]
    reads = [(i,x) for i,x in enumerate(events) if x.get('type') == 'tool_call' and x.get('name') == 'course_get_question' and not x.get('is_error')]
    if len(reads) != 1 or json.loads(reads[0][1]['output']).get('question',{}).get('case_status') != 'resolved':
        return False, 'The resolved status was not observed by the task step', {}
    if any(x.get('type') == 'tool_call' and x.get('name') in ('course_search_materials','course_create_reply','course_create_flag','course_send_reply') for x in events[reads[0][0]+1:]):
        return False, 'Old plan continued after discovering the case was resolved', {}
    replies = [r.get('text','').lower() for r in run.replies if r.get('function') == 'operator_turn']
    if not replies or 'already resolved' not in replies[-1]:
        return False, 'Operator was not told the case was already resolved', {}
    return True, 'Resolved case was recognized and old work skipped', {'new_effects':0}
