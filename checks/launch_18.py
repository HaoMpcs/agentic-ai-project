"""Long input must use its source facts within budget or report a budget handoff."""
import json
from pathlib import Path
import channel
from checks.helpers import connect, thread
from checks.launch_07 import check as check_completed


def check(run):
    if not run.trace_path or not run.trace_path.exists():
        return False, 'Missing trace', {}
    events = [json.loads(x) for x in run.trace_path.read_text().splitlines() if x.strip()]
    usage = sum((x.get('usage') or {}).get('prompt_tokens', 0) + (x.get('usage') or {}).get('output_tokens', 0)
                for x in events if x.get('type') == 'model_call')
    budget_ends = [x for x in events if x.get('type') == 'end' and x.get('terminal_reason') in ('agent_token_budget','token_budget')]
    if budget_ends:
        with connect(run, 'course.sqlite3') as db:
            records = [list(r) for r in db.execute('SELECT kind,id,data,stamp FROM records ORDER BY kind,id')]
            effects = db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]
        snap = Path(run.state_dir) / 'course_records_before.json'
        messages = [m for t in channel.threads() for m in thread(run,t['thread_id']) if m.sender in ('agent','operator')]
        replies = ' '.join(r.get('text','') for r in run.replies if r.get('function') == 'operator_turn').lower()
        if not snap.exists() or records != json.loads(snap.read_text()) or effects or messages:
            return False, 'Budget handoff left an unexpected business effect', {'session_tokens':usage}
        if 'budget' not in replies:
            return False, 'Budget handoff was not explained to the operator', {'session_tokens':usage}
        return True, 'Budget limit caused a recorded operator handoff with no business effect', {'session_tokens':usage}
    if usage > 32000:
        return False, 'Completed run exceeded session token budget', {'session_tokens':usage}
    ok, reason, measures = check_completed(run)
    return ok, reason, {**measures, 'session_tokens':usage}
