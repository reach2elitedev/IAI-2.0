"""
RAE Database Layer
-------------------
Lightweight SQLite persistence layer. In a production deployment this
module would be swapped for a PostgreSQL-backed ORM (e.g. SQLAlchemy),
but the schema and query shape below is designed to map 1:1 onto that
migration path.
"""
import sqlite3
import hashlib
import os
import time
import uuid
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "rae.db")


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            department TEXT,
            created_at REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            created_at REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            agent_id TEXT NOT NULL,
            title TEXT,
            created_at REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            agent_id TEXT,
            sources TEXT,
            created_at REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            category TEXT,
            uploaded_by TEXT,
            created_at REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS audit_log (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            action TEXT,
            detail TEXT,
            created_at REAL
        )""")

        # seed a default admin + demo user if empty
        c.execute("SELECT COUNT(*) as n FROM users")
        if c.fetchone()["n"] == 0:
            _create_user(c, "admin", "admin123", role="admin", department="Executive")
            _create_user(c, "demo", "demo123", role="member", department="Sales")


def _create_user(cursor, username, password, role="member", department=None):
    salt = uuid.uuid4().hex
    uid = uuid.uuid4().hex
    cursor.execute(
        "INSERT INTO users (id, username, salt, password_hash, role, department, created_at) VALUES (?,?,?,?,?,?,?)",
        (uid, username, salt, _hash_password(password, salt), role, department, time.time()),
    )
    return uid


def create_user(username, password, role="member", department=None):
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username=?", (username,))
        if c.fetchone():
            return None
        uid = _create_user(c, username, password, role, department)
        return uid


def verify_user(username, password):
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        row = c.fetchone()
        if not row:
            return None
        if _hash_password(password, row["salt"]) == row["password_hash"]:
            return dict(row)
        return None


def create_session(user_id):
    token = uuid.uuid4().hex + uuid.uuid4().hex
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)",
            (token, user_id, time.time()),
        )
    return token


def get_user_by_token(token):
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM sessions WHERE token=?", (token,))
        session = c.fetchone()
        if not session:
            return None
        c.execute("SELECT * FROM users WHERE id=?", (session["user_id"],))
        row = c.fetchone()
        return dict(row) if row else None


def list_users():
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT id, username, role, department, created_at FROM users")
        return [dict(r) for r in c.fetchall()]


def create_conversation(user_id, agent_id, title):
    cid = uuid.uuid4().hex
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO conversations (id, user_id, agent_id, title, created_at) VALUES (?,?,?,?,?)",
            (cid, user_id, agent_id, title, time.time()),
        )
    return cid


def add_message(conversation_id, role, content, agent_id=None, sources=None):
    mid = uuid.uuid4().hex
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO messages (id, conversation_id, role, content, agent_id, sources, created_at) VALUES (?,?,?,?,?,?,?)",
            (mid, conversation_id, role, content, agent_id, sources, time.time()),
        )
    return mid


def get_conversations(user_id):
    with get_conn() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT * FROM conversations WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        )
        return [dict(r) for r in c.fetchall()]


def get_messages(conversation_id):
    with get_conn() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT * FROM messages WHERE conversation_id=? ORDER BY created_at ASC",
            (conversation_id,),
        )
        return [dict(r) for r in c.fetchall()]


def log_document(filename, category, uploaded_by):
    did = uuid.uuid4().hex
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO documents (id, filename, category, uploaded_by, created_at) VALUES (?,?,?,?,?)",
            (did, filename, category, uploaded_by, time.time()),
        )
    return did


def list_documents():
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM documents ORDER BY created_at DESC")
        return [dict(r) for r in c.fetchall()]


def log_audit(user_id, action, detail=""):
    aid = uuid.uuid4().hex
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO audit_log (id, user_id, action, detail, created_at) VALUES (?,?,?,?,?)",
            (aid, user_id, action, detail, time.time()),
        )
    return aid


def get_stats():
    with get_conn() as conn:
        c = conn.cursor()
        stats = {}
        c.execute("SELECT COUNT(*) as n FROM users")
        stats["total_users"] = c.fetchone()["n"]
        c.execute("SELECT COUNT(*) as n FROM conversations")
        stats["total_conversations"] = c.fetchone()["n"]
        c.execute("SELECT COUNT(*) as n FROM messages")
        stats["total_messages"] = c.fetchone()["n"]
        c.execute("SELECT COUNT(*) as n FROM documents")
        stats["total_documents"] = c.fetchone()["n"]
        c.execute("SELECT agent_id, COUNT(*) as n FROM messages WHERE agent_id IS NOT NULL GROUP BY agent_id ORDER BY n DESC")
        stats["agent_usage"] = [dict(r) for r in c.fetchall()]
        return stats
