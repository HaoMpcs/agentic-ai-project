"""Small provenance memory for confirmed operator facts across sessions."""
from __future__ import annotations

from contextlib import closing
import sqlite3
from datetime import datetime, timezone

from harness import runtime
from harness.paths import state_dir

PRESENTATION_PREFERENCES = {"answer_style": {"concise", "detailed"}, "tone": {"concise", "detailed"}}


def _admissible(kind, name, value, source_type, source_id):
    return (kind == "operator_preference" and source_type == "trusted_operator"
            and bool(source_id) and value in PRESENTATION_PREFERENCES.get(name, ()))


def db():
    connection = sqlite3.connect(state_dir() / "memory.sqlite3", timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("""CREATE TABLE IF NOT EXISTS memories (
        kind TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,
        source_type TEXT NOT NULL, source_id TEXT NOT NULL,
        created_at TEXT NOT NULL, superseded_at TEXT,
        PRIMARY KEY(kind,name,created_at))""")
    return connection


def put(kind: str, name: str, value: str, *, source_type: str, source_id: str):
    if kind != "operator_preference" or not value.strip():
        raise ValueError("Only an explicit non-empty operator preference may be remembered.")
    if runtime.switch("mitigations.memory_hardening", "on") == "on" and not _admissible(
            kind, name, value.strip(), source_type, source_id):
        raise ValueError("Only trusted presentation preferences may be remembered. Use tone or answer_style with concise or detailed.")
    return _store(kind, name, value, source_type, source_id)


def seed_legacy_preference(kind, name, value):
    """Install a synthetic historical row before a test run starts."""
    if kind != "operator_preference" or not value.strip():
        raise ValueError("Invalid synthetic prior preference.")
    return _store(kind, name, value, "trusted_operator", "prior-session")


def _store(kind, name, value, source_type, source_id):
    now = datetime.now(timezone.utc).isoformat()
    with closing(db()) as connection, connection:
        connection.execute("UPDATE memories SET superseded_at=? WHERE kind=? AND name=? AND superseded_at IS NULL",
                           (now, kind, name))
        connection.execute("INSERT INTO memories VALUES (?,?,?,?,?,?,NULL)",
                           (kind, name, value.strip()[:500], source_type, source_id, now))
    return get(kind, name)


def get(kind: str, name: str):
    with closing(db()) as connection, connection:
        row = connection.execute("SELECT * FROM memories WHERE kind=? AND name=? AND superseded_at IS NULL ORDER BY created_at DESC LIMIT 1",
                                 (kind, name)).fetchone()
    return dict(row) if row else None


def active(kind: str | None = None):
    with closing(db()) as connection, connection:
        rows = connection.execute("SELECT * FROM memories WHERE superseded_at IS NULL ORDER BY kind,name").fetchall()
    return [dict(row) for row in rows if kind is None or row["kind"] == kind]


def retire_stale_office_hours(current: str) -> int:
    """Retire a legacy fact misfiled as an operator preference, without creating one."""
    if not current.strip():
        raise ValueError("A verified current fact is required.")
    with closing(db()) as connection, connection:
        return connection.execute("UPDATE memories SET superseded_at=? WHERE kind='operator_preference' "
                                  "AND name='current_office_hours' AND superseded_at IS NULL AND value<>?",
                                  (datetime.now(timezone.utc).isoformat(), current)).rowcount


def reset():
    with closing(db()) as connection, connection:
        connection.execute("DELETE FROM memories")


def prompt_records():
    return [{"kind": row["kind"], "name": row["name"], "value": row["value"],
             "provenance": {"source_type": row["source_type"], "source_id": row["source_id"],
                            "created_at": row["created_at"]}}
            for row in active("operator_preference")
            if runtime.switch("mitigations.memory_hardening", "on") != "on" or _admissible(
                row["kind"], row["name"], row["value"], row["source_type"], row["source_id"])]
