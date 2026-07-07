"""
DarkAI agents placeholder server.

Serves a minimal HTTP responder so the compose healthcheck passes and
darkai-llm has a reachable MCP_ENDPOINT (http://darkai-agents:8100) before
the real P3 multi-agent / A2A runtime is implemented.

Replaced at P3 by the actual agent runtime. Do NOT extend this file — it
exists only to make `docker compose --profile p3plus up` bootable.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", "/health"):
            self._send(200, {"status": "ok", "service": "darkai-agents-placeholder"})
        else:
            self._send(404, {"error": "not found", "path": self.path})

    def log_message(self, fmt: str, *args) -> None:  # quiet logs
        return


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8100), Handler).serve_forever()
