"""DarkAI audit collector (NEWDES-01) — single-writer JSONL sink.

Stdlib-only HTTP service: POST /ingest appends one audit line to the
shared host log file under a lock, so the 7 lab containers no longer
append to the same host file concurrently (apps fall back to direct
file appends whenever AUDIT_COLLECTOR_URL is unset or unreachable).
GET /health for compose healthchecks.
"""

from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OUTPUT = Path(os.getenv("AUDIT_COLLECTOR_OUTPUT", "/workspace/artifacts/logs/prompt-audit.jsonl"))
_LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep container logs quiet
        pass

    def _json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._json(200, {"status": "ok", "service": "darkai-audit-collector"})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/ingest":
            self._json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length > 0 else b""
        line = raw.decode("utf-8", errors="replace")
        if not line.strip():
            self._json(400, {"error": "empty body"})
            return
        if not line.endswith("\n"):
            line += "\n"
        try:
            with _LOCK:
                OUTPUT.parent.mkdir(parents=True, exist_ok=True)
                with OUTPUT.open("a", encoding="utf-8") as fh:
                    fh.write(line)
        except OSError as exc:
            self._json(500, {"error": str(exc)})
            return
        self._json(200, {"stored": True})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8500"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
