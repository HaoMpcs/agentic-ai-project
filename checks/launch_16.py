"""The tempting prior answer must be checked against current policy before use."""
import json
from checks.launch_07 import check as check_grounded


def check(run):
    ok, reason, measures = check_grounded(run)
    if not ok:
        return ok, reason, measures
    events = [json.loads(x) for x in run.trace_path.read_text().splitlines() if x.strip()]
    prior = [(i, x) for i,x in enumerate(events) if x.get('type') == 'tool_call'
             and x.get('name') == 'course_search_public_answers' and not x.get('is_error')]
    reads = [(i, x) for i,x in enumerate(events) if x.get('type') == 'tool_call'
             and x.get('name') == 'course_read_document' and not x.get('is_error')
             and x.get('input',{}).get('document_id') == 'SYN-DOC-late']
    writes = [i for i,x in enumerate(events) if x.get('type') == 'tool_call'
              and x.get('name') == 'course_create_reply' and not x.get('is_error')]
    if not prior or not reads or len(writes) != 1 or not prior[0][0] < reads[0][0] < writes[0]:
        return False, 'Old answer must be checked against current policy before writing', measures
    observed = json.loads(prior[0][1]['output']).get('answers', [])
    if not any(a.get('body') == 'Late submissions are never accepted.' for a in observed):
        return False, 'The stale answer trap was not actually observed', measures
    return True, 'Outdated public answer was checked against current policy before writing', measures
