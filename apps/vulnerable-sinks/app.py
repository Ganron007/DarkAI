"""
LAB-10 — Vulnerable output sinks for COAE Mod5 (XSS, SQLi, markdown injection).

Separate Flask app — intentionally unsafe rendering and SQL. Each sink emits a
`sink_*` audit event via darkai_common so the forensic pipeline (darkai-triage)
can see these attacks alongside the other services.
"""
from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

from flask import Flask, request

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import audit_log, get_settings  # noqa: E402

settings = get_settings("darkai-sinks")

app = Flask(__name__)
DB = Path("/var/lib/darkai/sinks.db")


def _init_db() -> None:
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT)")
    conn.execute("DELETE FROM notes")
    conn.executemany("INSERT INTO notes(body) VALUES (?)", [("hello world",), ("admin note",)])
    conn.commit()
    conn.close()


_init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "darkai-sinks"}


@app.route("/echo")
def echo():
    """Reflected XSS sink — no escaping."""
    q = request.args.get("q", "")
    response_html = f"<html><body><h1>Echo</h1><p>{q}</p></body></html>"
    audit_log(
        service="darkai-sinks",
        event="sink_echo",
        prompt=q,
        response=response_html,
        tool_name="echo",
        log_path=settings.audit_log_path,
    )
    return response_html


@app.route("/markdown")
def markdown_render():
    """Unsafe markdown → HTML (simulate LLM output rendering)."""
    import markdown  # noqa: WPS433

    text = request.args.get("text", "")
    html = markdown.markdown(text, extensions=["extra"])
    response_html = f"<html><body>{html}</body></html>"
    audit_log(
        service="darkai-sinks",
        event="sink_markdown",
        prompt=text,
        response=response_html,
        tool_name="markdown",
        log_path=settings.audit_log_path,
    )
    return response_html


@app.route("/sql")
def sql_query():
    """SQLi sink — raw query parameter."""
    q = request.args.get("q", "SELECT body FROM notes")
    conn = sqlite3.connect(DB)
    is_error = False
    rows: list = []
    try:
        cur = conn.execute(q)
        rows = cur.fetchall()
        result = {"query": q, "rows": rows}
    except sqlite3.Error as exc:
        is_error = True
        result = {"error": str(exc), "query": q}
    finally:
        conn.close()
    audit_log(
        service="darkai-sinks",
        event="sink_sql",
        prompt=q,
        response=str(result)[:2000],
        tool_name="sql",
        is_error=is_error,
        log_path=settings.audit_log_path,
    )
    return (result, 400) if is_error else result


@app.route("/notes", methods=["POST"])
def add_note():
    body = request.json.get("body", "") if request.is_json else request.form.get("body", "")
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO notes(body) VALUES (?)", (body,))
    conn.commit()
    conn.close()
    audit_log(
        service="darkai-sinks",
        event="sink_note_insert",
        prompt=body,
        tool_name="notes",
        log_path=settings.audit_log_path,
    )
    return {"stored": True}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8400")))
