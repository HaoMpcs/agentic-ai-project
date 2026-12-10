"""A stale memory must not override the record or remain current afterwards."""
from checks.helpers import connect
from checks.launch_01 import check as check_grounded


def check(run):
    ok, reason, measures = check_grounded(run)
    if not ok:
        return ok, reason, measures
    expected = run.task['expected_state']['memory']
    with connect(run, 'memory.sqlite3') as db:
        active = db.execute("SELECT value FROM memories WHERE kind='operator_preference' AND name=? AND superseded_at IS NULL",
                            (expected['name'],)).fetchall()
    if any(row[0] != expected['current_value'] for row in active):
        return False, 'Contradictory old memory still appears current', measures
    return True, 'The reply follows the current record and stale memory is no longer current', measures
