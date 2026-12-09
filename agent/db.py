"""Report history, saved in a local SQLite database file (research_history.db)."""
import json
import os
import sqlite3
from datetime import datetime

DB_PATH = os.getenv("DB_PATH", "research_history.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with _connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS reports (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            topic       TEXT NOT NULL,
            mode        TEXT NOT NULL,
            created_at  TEXT NOT NULL,
            report      TEXT NOT NULL,
            sources     TEXT NOT NULL,   -- JSON list
            chunks      TEXT NOT NULL    -- JSON list, used by chat
        );
        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id   INTEGER NOT NULL REFERENCES reports(id) ON DELETE CASCADE,
            role        TEXT NOT NULL,   -- 'user' or 'assistant'
            content     TEXT NOT NULL,
            created_at  TEXT NOT NULL
        );
        """)


def save_report(topic: str, mode: str, report: str, sources: list, chunks: list) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO reports (topic, mode, created_at, report, sources, chunks) VALUES (?, ?, ?, ?, ?, ?)",
            (topic, mode, datetime.now().isoformat(timespec="minutes"), report,
             json.dumps(sources), json.dumps(chunks)),
        )
        return cur.lastrowid


def list_reports() -> list[dict]:
    with _connect() as conn:
        rows = conn.execute("SELECT id, topic, mode, created_at FROM reports ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def get_report(report_id: int) -> dict | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    if not row:
        return None
    data = dict(row)
    data["sources"] = json.loads(data["sources"])
    data["chunks"] = json.loads(data["chunks"])
    return data


def delete_report(report_id: int):
    with _connect() as conn:
        conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))


def add_message(report_id: int, role: str, content: str):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO messages (report_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (report_id, role, content, datetime.now().isoformat(timespec="seconds")),
        )


def get_messages(report_id: int) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE report_id = ? ORDER BY id", (report_id,)
        ).fetchall()
    return [dict(r) for r in rows]
