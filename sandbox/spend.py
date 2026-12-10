"""Persistent per-session metering for calls made on behalf of the agent."""
from contextlib import closing, contextmanager
import sqlite3
from uuid import uuid4

from harness.paths import state_dir

# Nearest-rank P99 of 36 completed m2-build and m2-build-sessions-final runs.
SESSION_TOKENS = 23_259


@contextmanager
def _db(folder):
    with closing(sqlite3.connect(folder / "session_spend.sqlite3", timeout=5)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS spend(
            session TEXT PRIMARY KEY, tokens INTEGER NOT NULL, inflight TEXT)""")
        yield db


def begin(folder, session):
    """Serialize reservations across processes. Unreconciled charges stay held."""
    with _db(folder) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT OR IGNORE INTO spend VALUES (?,0,NULL)", (session,))
        tokens, inflight = db.execute("SELECT tokens,inflight FROM spend WHERE session=?", (session,)).fetchone()
        if inflight:
            return None, tokens, "unreconciled_request"
        if tokens >= SESSION_TOKENS:
            return None, tokens, "ceiling_reached"
        ticket = uuid4().hex
        db.execute("UPDATE spend SET inflight=? WHERE session=?", (ticket, session))
        return ticket, tokens, None


def finish(folder, session, ticket, tokens):
    if type(tokens) is not int or tokens < 0:
        raise ValueError("Expected nonnegative usage.")
    with _db(folder) as db, db:
        cursor = db.execute("UPDATE spend SET tokens=tokens+?,inflight=NULL WHERE session=? AND inflight=?",
                            (tokens, session, ticket))
        if cursor.rowcount != 1:
            raise RuntimeError("The provider request reservation no longer belongs to this session.")
        return db.execute("SELECT tokens FROM spend WHERE session=?", (session,)).fetchone()[0]


def reset():
    folder = state_dir()
    path = folder / "session_spend.sqlite3"
    if path.exists():
        with _db(folder) as db, db:
            db.execute("DELETE FROM spend")
