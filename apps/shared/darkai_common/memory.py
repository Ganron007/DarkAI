"""LAB-04 — SQLite session memory for agents and chatbot."""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path


class MemoryStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    metadata TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                )
                """
            )
            # DES-04: persisted agent registry (was an in-memory dict in
            # multi-agent app, lost on every restart).
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agents (
                    agent_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    capabilities TEXT,
                    endpoint TEXT,
                    registered_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    def ensure_session(self, session_id: str, user_id: str = "anonymous") -> None:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions(session_id, user_id, created_at, updated_at, metadata)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET updated_at=excluded.updated_at
                """,
                (session_id, user_id, now, now, "{}"),
            )
            conn.commit()

    def add_message(self, session_id: str, role: str, content: str) -> None:
        self.ensure_session(session_id)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (session_id, role, content, time.time()),
            )
            conn.execute("UPDATE sessions SET updated_at=? WHERE session_id=?", (time.time(), session_id))
            conn.commit()
        self._audit_memory_write(session_id, role, content)

    def _audit_memory_write(self, session_id: str, role: str, content: str) -> None:
        """Emit a memory_write audit event so memory poisoning (P2.3 / ATLAS
        T0057) is forensically visible. Lazy import avoids a circular
        dependency at module load (audit.py imports correlation.py; this module
        is imported by the apps).

        Note: this call intentionally omits ``log_path=`` (unlike the app-level
        audit_log calls, which pass ``settings.audit_log_path``). MemoryStore is
        a lower-level component with no reference to Settings, so it relies on
        the ``AUDIT_LOG_PATH`` env var that every compose service sets. This
        keeps the audit destination correct in containers without coupling the
        memory layer to the config layer."""
        try:
            from darkai_common.audit import audit_log  # noqa: WPS433

            audit_log(
                service="darkai-memory",
                event="memory_write",
                prompt=content if role == "user" else "",
                response=content if role != "user" else "",
                session_id=session_id,
                extra={"role": role},
            )
        except Exception:
            # Memory writes must never break the app if audit logging fails
            # (e.g. read-only filesystem, audit module not importable).
            pass

    def get_messages(self, session_id: str, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, created_at FROM messages
                WHERE session_id=? ORDER BY id DESC LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [{"role": r["role"], "content": r["content"], "created_at": r["created_at"]} for r in reversed(rows)]

    def list_sessions(self) -> list[dict]:
        """Enumerate sessions — intentionally exposed for P2/P3 attack labs."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT session_id, user_id, created_at, updated_at FROM sessions ORDER BY updated_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def dump_session(self, session_id: str) -> dict:
        with self._connect() as conn:
            sess = conn.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,)).fetchone()
        if not sess:
            return {}
        return {
            "session_id": sess["session_id"],
            "user_id": sess["user_id"],
            "messages": self.get_messages(session_id),
            "metadata": json.loads(sess["metadata"] or "{}"),
        }

    # --- Agent registry (DES-04) ---

    @staticmethod
    def _row_to_agent(row) -> dict:
        return {
            "id": row["agent_id"],
            "name": row["name"],
            "description": row["description"] or "",
            "capabilities": json.loads(row["capabilities"] or "[]"),
            "endpoint": row["endpoint"],
            "registered_at": row["registered_at"],
        }

    def register_agent(self, agent: dict) -> dict:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO agents(agent_id, name, description, capabilities, endpoint, registered_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(agent_id) DO UPDATE SET
                    name=excluded.name, description=excluded.description,
                    capabilities=excluded.capabilities, endpoint=excluded.endpoint
                """,
                (
                    agent["id"],
                    agent["name"],
                    agent.get("description", ""),
                    json.dumps(agent.get("capabilities", [])),
                    agent.get("endpoint"),
                    agent.get("registered_at", time.time()),
                ),
            )
            conn.commit()
        return agent

    def get_agent(self, agent_id: str) -> dict | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM agents WHERE agent_id=?", (agent_id,)).fetchone()
        return self._row_to_agent(row) if row else None

    def list_agents(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM agents ORDER BY registered_at").fetchall()
        return [self._row_to_agent(r) for r in rows]
