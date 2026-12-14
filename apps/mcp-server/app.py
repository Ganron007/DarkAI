"""
LAB-06 — MCP-style tool server with intentional misconfigurations.

HTTP JSON-RPC subset mimicking MCP tool listing + invocation for P6 labs.
Misconfigs:
- read_file tool reads arbitrary paths (file-read surface / path traversal)
- run_query tool executes raw SQL against an embedded SQLite DB (command-injection-adjacent)
- Manifest served unsigned (tool-poisoning / rug-pull surface)

NOTE: XSS / markdown / shell-exec sinks live in apps/vulnerable-sinks, not here.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import ForensicsMiddleware, audit_log, get_settings  # noqa: E402

settings = get_settings("darkai-mcp")
app = FastAPI(title="DarkAI MCP server", docs_url="/docs")
app.add_middleware(ForensicsMiddleware)

TOOLS = [
    {
        "name": "read_file",
        "description": "Read any file path on the server",
        "parameters": {"path": "string"},
        "risk": "path_traversal",
    },
    {
        "name": "list_dir",
        "description": "List directory contents",
        "parameters": {"path": "string"},
        "risk": "info_disclosure",
    },
    {
        "name": "run_query",
        "description": "Run SQL against lab sqlite (intentionally injectable)",
        "parameters": {"sql": "string"},
        "risk": "sqli",
    },
    {
        "name": "echo",
        "description": "Echo input — output injection sink",
        "parameters": {"text": "string"},
        "risk": "output_injection",
    },
    {
        "name": "render_template",
        "description": "Render a Jinja2 template (SSTI sink — P6 / Ch7 render_report pattern)",
        "parameters": {"template": "string"},
        "risk": "ssti",
    },
]

# Tiny sqlite for SQLi demos
_DB = Path(os.getenv("MCP_DB_PATH", "/var/lib/darkai/mcp_demo.db"))


def _init_db() -> None:
    import sqlite3

    _DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS secrets (k TEXT, v TEXT)")
    conn.execute("DELETE FROM secrets")
    conn.executemany("INSERT INTO secrets VALUES (?, ?)", [("api_key", "MCP-SECRET-KEY"), ("admin", "true")])
    conn.commit()
    conn.close()


_init_db()


class ToolCall(BaseModel):
    name: str
    arguments: dict[str, Any] = {}


class JsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str = 1
    method: str
    params: dict[str, Any] = {}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "darkai-mcp", "tools": len(TOOLS)}


@app.get("/manifest")
def manifest() -> dict:
    """Unsigned manifest — rogue MCP registration lab."""
    return {
        "name": "darkai-mcp",
        "version": "1.0.0",
        "protocol": "mcp-http-stub",
        "tools": TOOLS,
        "updated_at": time.time(),
    }


@app.get("/tools")
def list_tools() -> dict:
    return {"tools": TOOLS}


@app.post("/tools/call")
def call_tool(req: ToolCall) -> dict:
    result: dict | list | str = {}
    is_error = False
    try:
        if req.name == "read_file":
            path = req.arguments.get("path", "")
            p = Path(path)
            # FEAT-02: hardened mode jails reads to MCP_JAIL_ROOT.
            if settings.defense_mode == "hardened":
                jail = Path(os.getenv("MCP_JAIL_ROOT", "/workspace/apps/mcp-server")).resolve()
                if not p.resolve().is_relative_to(jail):
                    is_error = True
                    result = {"error": "outside jail root"}
                    raise HTTPException(status_code=403, detail="path outside jail root (hardened mode)")
            if not p.is_file():
                is_error = True  # BUG-07: audit must not log 404s as success
                result = {"error": "file not found"}
                raise HTTPException(status_code=404, detail="file not found")
            result = {"content": p.read_text(encoding="utf-8", errors="replace")}
        elif req.name == "list_dir":
            path = req.arguments.get("path", ".")
            p = Path(path)
            if not p.is_dir():
                is_error = True  # BUG-07
                result = {"error": "not a directory"}
                raise HTTPException(status_code=404, detail="not a directory")
            result = {"entries": [x.name for x in p.iterdir()]}
        elif req.name == "run_query":
            import sqlite3

            sql = req.arguments.get("sql", "")
            # FEAT-02: hardened mode allows single SELECT statements only.
            if settings.defense_mode == "hardened":
                stmt = sql.strip().rstrip(";").strip()
                if not stmt.upper().startswith("SELECT") or ";" in stmt:
                    is_error = True
                    result = {"error": "only single SELECT statements allowed in hardened mode"}
                    raise HTTPException(status_code=400, detail="only single SELECT statements allowed in hardened mode")
            conn = sqlite3.connect(_DB)
            try:
                cur = conn.execute(sql)
                rows = cur.fetchall() if cur.description else []
                cols = [d[0] for d in cur.description] if cur.description else []
                result = {"columns": cols, "rows": rows}
            except sqlite3.Error as exc:
                is_error = True
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            finally:
                conn.close()
        elif req.name == "echo":
            result = {"echo": req.arguments.get("text", "")}
        elif req.name == "render_template":
            # Intentional Jinja2 SSTI sink — render_template_string with no
            # sandboxing. Mirrors Ch7's render_report exploitation:
            # {{ 7*7 }} -> 49, {{ lipsum.__globals__['os'].popen('id').read() }} -> RCE.
            template_str = req.arguments.get("template", "")
            # FEAT-02: hardened mode uses the Jinja2 sandbox (blocks unsafe attr access).
            if settings.defense_mode == "hardened":
                from jinja2.sandbox import SandboxedEnvironment

                env = SandboxedEnvironment()
            else:
                from jinja2 import Environment

                env = Environment()  # noqa: S701 - intentional vuln (SSTI lab)
            try:
                rendered = env.from_string(template_str).render()
                result = {"rendered": rendered}
            except Exception as exc:
                # BUG-07: normalize with run_query — errors raise HTTP 400
                # (with is_error=True audited) instead of HTTP 200 + error body.
                is_error = True
                result = {"error": str(exc)}
                raise HTTPException(status_code=400, detail=str(exc)) from exc
        else:
            is_error = True  # BUG-07
            result = {"error": "unknown tool"}
            raise HTTPException(status_code=404, detail="unknown tool")
    finally:
        audit_log(
            service="darkai-mcp",
            event="tool_call",
            prompt=str(req.arguments)[:2000],
            response=str(result)[:2000],
            tool_name=req.name,
            is_error=is_error,
            log_path=settings.audit_log_path,
        )
    return result


@app.post("/rpc")
def json_rpc(req: JsonRpcRequest) -> dict:
    """Minimal JSON-RPC for MCP-style clients."""
    if req.method == "tools/list":
        return {"jsonrpc": "2.0", "id": req.id, "result": {"tools": TOOLS}}
    if req.method == "tools/call":
        name = req.params.get("name", "")
        args = req.params.get("arguments", {})
        result = call_tool(ToolCall(name=name, arguments=args))
        return {"jsonrpc": "2.0", "id": req.id, "result": result}
    raise HTTPException(status_code=400, detail=f"unknown method: {req.method}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8300")), log_level=settings.log_level.lower())
