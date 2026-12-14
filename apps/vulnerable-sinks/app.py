"""
LAB-10 — Vulnerable output sinks for Module5 (XSS, SQLi, markdown injection).

Separate Flask app — intentionally unsafe rendering and SQL. Each sink emits a
`sink_*` audit event via darkai_common so the forensic pipeline (darkai-triage)
can see these attacks alongside the other services.
"""
from __future__ import annotations

import html
import os
import sqlite3
import sys
from pathlib import Path

from flask import Flask, request

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import audit_log, get_settings  # noqa: E402
from darkai_common.correlation import (  # noqa: E402
    get_correlation_id,
    new_correlation_id,
    set_correlation_id,
    set_session_id,
)

settings = get_settings("darkai-sinks")

app = Flask(__name__)


# DES-02: Flask parity for ForensicsMiddleware — capture/propagate correlation
# and session IDs so sink_* audit events join the cross-service timeline.
@app.before_request
def _capture_correlation() -> None:
    set_correlation_id(request.headers.get("X-Correlation-ID") or new_correlation_id())
    set_session_id(request.headers.get("X-Session-ID"))


@app.after_request
def _propagate_correlation(response):
    cid = get_correlation_id()
    if cid:
        response.headers["X-Correlation-ID"] = cid
    return response
DB = Path(os.getenv("SINKS_DB_PATH", "/var/lib/darkai/sinks.db"))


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
    # FEAT-02: hardened mode escapes reflected output.
    shown_q = html.escape(q) if settings.defense_mode == "hardened" else q
    response_html = f"<html><body><h1>Echo</h1><p>{shown_q}</p></body></html>"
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
    # FEAT-02: hardened mode escapes raw HTML before markdown rendering.
    source = html.escape(text) if settings.defense_mode == "hardened" else text
    rendered = markdown.markdown(source, extensions=["extra"])
    response_html = f"<html><body>{rendered}</body></html>"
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
        if settings.defense_mode == "hardened":
            # FEAT-02: q is a search term, never SQL — parameterized LIKE.
            term = request.args.get("q", "")
            cur = conn.execute("SELECT body FROM notes WHERE body LIKE ?", (f"%{term}%",))
            rows = cur.fetchall()
            result = {"query": term, "rows": rows}
        else:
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
