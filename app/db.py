import sqlite3
import os
from datetime import datetime

DB_PATH = os.environ.get("TEAMWIKI_DB_PATH", "./wiki.db")

# NOTE: we talked about moving to PostgreSQL but haven't started yet
# see docs/issues_snapshot.md #4


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            author TEXT NOT NULL,
            tags TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'viewer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def get_article_by_id(article_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM articles WHERE id = ?", (article_id,)).fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_all_articles():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM articles ORDER BY updated_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_article(title, content, author, tags=""):
    conn = get_connection()
    now = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO articles (title, content, author, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (title, content, author, tags, now, now)
    )
    conn.commit()
    conn.close()


def update_article(article_id, title, content, tags=None):
    conn = get_connection()
    now = datetime.utcnow().isoformat()
    if tags is not None:
        conn.execute(
            "UPDATE articles SET title=?, content=?, tags=?, updated_at=? WHERE id=?",
            (title, content, tags, now, article_id)
        )
    else:
        conn.execute(
            "UPDATE articles SET title=?, content=?, updated_at=? WHERE id=?",
            (title, content, now, article_id)
        )
    conn.commit()
    conn.close()


def delete_article(article_id):
    conn = get_connection()
    conn.execute("DELETE FROM articles WHERE id = ?", (article_id,))
    conn.commit()
    conn.close()


# --- user queries (added by @jchen, 2025-09) ---

def get_user(username):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(username, email, password_hash, role="viewer"):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, email, password_hash, role)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise ValueError(f"User {username} already exists")
    conn.close()
