"""Deterministic, one-shot sandbox faults configured only by trusted test seeds."""
from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from harness.paths import state_dir


@contextmanager
def _db():
    db = sqlite3.connect(state_dir() / 'test_faults.sqlite3', timeout=10)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS faults (tool TEXT, question_id TEXT, kind TEXT, remaining INTEGER)')
        with db:
            yield db
    finally:
        db.close()


def reset():
    with _db() as db:
        db.execute('DELETE FROM faults')


def configure(spec):
    if not spec:
        return
    supported = {('course_create_reply', 'timeout_after'), ('course_create_reply', 'failed_before'),
                 ('course_create_reply', 'refused'), ('course_get_question', 'resolve_after_read')}
    if ((spec.get('tool'), spec.get('kind')) not in supported or
            not str(spec.get('question_id','')).startswith('SYN-Q-')):
        raise ValueError('Unsupported test fault')
    with _db() as db:
        db.execute('INSERT INTO faults VALUES (?,?,?,1)', (spec['tool'], spec['question_id'], spec['kind']))


def consume(tool, args):
    with _db() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT rowid,kind FROM faults WHERE tool=? AND question_id=? AND remaining=1',
                         (tool, args.get('question_id'))).fetchone()
        if row is None:
            return None
        db.execute('UPDATE faults SET remaining=0 WHERE rowid=?', (row[0],))
        return row[1]
