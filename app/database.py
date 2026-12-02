import sqlite3
import os
from datetime import datetime, timezone

DB_PATH = os.getenv("DATABASE_PATH", "labmentor.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT NOT NULL,
            assignment_id TEXT NOT NULL,
            current_hint_level INTEGER NOT NULL DEFAULT 1,
            last_code_hash TEXT DEFAULT '',
            attempt_count INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (session_id, assignment_id)
        );

        CREATE TABLE IF NOT EXISTS attempt_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            assignment_id TEXT NOT NULL,
            attempt_number INTEGER NOT NULL,
            hint_level INTEGER NOT NULL,
            misconception_tag TEXT NOT NULL,
            diagnosis_status TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            requires_instructor_review INTEGER NOT NULL DEFAULT 0,
            instructor_approved INTEGER NOT NULL DEFAULT 0,
            instructor_note TEXT DEFAULT '',
            code_snippet TEXT NOT NULL,
            hint_text TEXT NOT NULL,
            model_used TEXT NOT NULL,
            input_tokens INTEGER NOT NULL DEFAULT 0,
            output_tokens INTEGER NOT NULL DEFAULT 0,
            latency_ms INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        """)


def get_or_update_session(session_id: str, assignment_id: str, new_code_hash: str, code_changed: bool) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE session_id = ? AND assignment_id = ?",
            (session_id, assignment_id)
        ).fetchone()

        if not row:
            conn.execute(
                "INSERT INTO sessions (session_id, assignment_id, current_hint_level, last_code_hash, attempt_count, updated_at) VALUES (?, ?, 1, ?, 1, ?)",
                (session_id, assignment_id, new_code_hash, now)
            )
            return {"hint_level": 1, "attempt_number": 1, "unlocked_new": False}

        attempt_num = row["attempt_count"] + 1
        current_level = row["current_hint_level"]
        unlocked = False

        if code_changed and current_level < 3:
            current_level += 1
            unlocked = True

        conn.execute(
            """UPDATE sessions
               SET current_hint_level = ?, last_code_hash = ?, attempt_count = ?, updated_at = ?
               WHERE session_id = ? AND assignment_id = ?""",
            (current_level, new_code_hash, attempt_num, now, session_id, assignment_id)
        )
        return {"hint_level": current_level, "attempt_number": attempt_num, "unlocked_new": unlocked}


def get_last_code_hash(session_id: str, assignment_id: str) -> str:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT last_code_hash FROM sessions WHERE session_id = ? AND assignment_id = ?",
            (session_id, assignment_id)
        ).fetchone()
        return row["last_code_hash"] if row else ""


def log_attempt(entry: dict) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO attempt_logs (
                session_id, assignment_id, attempt_number, hint_level, misconception_tag,
                diagnosis_status, confidence_score, requires_instructor_review,
                code_snippet, hint_text, model_used, input_tokens, output_tokens, latency_ms, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                entry["session_id"], entry["assignment_id"], entry["attempt_number"],
                entry["hint_level"], entry["misconception_tag"], entry["diagnosis_status"],
                entry["confidence_score"], int(entry["requires_instructor_review"]),
                entry["code_snippet"], entry["hint_text"], entry["model_used"],
                entry["input_tokens"], entry["output_tokens"], entry["latency_ms"], now
            )
        )
        return cur.lastrowid


def get_instructor_dashboard_data() -> dict:
    with get_conn() as conn:
        top_errors = conn.execute(
            """SELECT assignment_id, misconception_tag, COUNT(*) as count
               FROM attempt_logs
               WHERE misconception_tag != 'NONE'
               GROUP BY assignment_id, misconception_tag
               ORDER BY count DESC LIMIT 15"""
        ).fetchall()

        review_queue = conn.execute(
            """SELECT id, session_id, assignment_id, attempt_number, hint_level,
                      misconception_tag, confidence_score, instructor_approved,
                      instructor_note, code_snippet, hint_text, created_at
               FROM attempt_logs
               WHERE requires_instructor_review = 1 OR hint_level = 3
               ORDER BY created_at DESC LIMIT 20"""
        ).fetchall()

        token_stats = conn.execute(
            """SELECT model_used, COUNT(*) as calls,
                      SUM(input_tokens) as total_in, SUM(output_tokens) as total_out,
                      ROUND(AVG(latency_ms), 1) as avg_latency_ms
               FROM attempt_logs GROUP BY model_used"""
        ).fetchall()

        return {
            "top_misconceptions": [dict(r) for r in top_errors],
            "review_queue": [dict(r) for r in review_queue],
            "token_usage": [dict(r) for r in token_stats]
        }


def approve_review(log_id: int, instructor_note: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE attempt_logs SET instructor_approved = 1, instructor_note = ? WHERE id = ?",
            (instructor_note, log_id)
        ) 