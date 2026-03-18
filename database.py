import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "bot_data.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            first_name  TEXT,
            last_name   TEXT,
            voice       TEXT DEFAULT 'woman',
            joined_at   TEXT DEFAULT CURRENT_TIMESTAMP,
            last_seen   TEXT DEFAULT CURRENT_TIMESTAMP,
            total_uses  INTEGER DEFAULT 0
        )
    """)

    # Usage logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            voice       TEXT,
            text_length INTEGER,
            used_at     TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] ✅ Database initialized.")


def upsert_user(user_id: int, username: str, first_name: str, last_name: str):
    """Insert new user or update last_seen if exists."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO users (user_id, username, first_name, last_name)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username   = excluded.username,
            first_name = excluded.first_name,
            last_name  = excluded.last_name,
            last_seen  = CURRENT_TIMESTAMP
    """, (user_id, username, first_name, last_name))
    conn.commit()
    conn.close()


def get_user_voice(user_id: int) -> str:
    """Get saved voice preference for user."""
    conn = get_connection()
    row = conn.execute(
        "SELECT voice FROM users WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return row["voice"] if row else "woman"


def set_user_voice(user_id: int, voice: str):
    """Save voice preference for user."""
    conn = get_connection()
    conn.execute(
        "UPDATE users SET voice = ? WHERE user_id = ?", (voice, user_id)
    )
    conn.commit()
    conn.close()


def log_usage(user_id: int, voice: str, text_length: int):
    """Log each TTS usage and increment total_uses."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO usage_logs (user_id, voice, text_length)
        VALUES (?, ?, ?)
    """, (user_id, voice, text_length))
    conn.execute("""
        UPDATE users SET total_uses = total_uses + 1,
                         last_seen  = CURRENT_TIMESTAMP
        WHERE user_id = ?
    """, (user_id,))
    conn.commit()
    conn.close()


def get_stats() -> dict:
    """Get overall bot statistics."""
    conn = get_connection()
    total_users  = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_uses   = conn.execute("SELECT SUM(total_uses) FROM users").fetchone()[0] or 0
    top_voice    = conn.execute("""
        SELECT voice, COUNT(*) as cnt FROM usage_logs
        GROUP BY voice ORDER BY cnt DESC LIMIT 1
    """).fetchone()
    conn.close()
    return {
        "total_users": total_users,
        "total_uses":  total_uses,
        "top_voice":   top_voice["voice"] if top_voice else "N/A",
    }