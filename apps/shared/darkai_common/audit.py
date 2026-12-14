"""LAB-02 / F1 — JSONL audit log (schema v2) with secret redaction."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from darkai_common.correlation import get_correlation_id, get_session_id

AUDIT_SCHEMA_VERSION = 2

# CODE-01: patterns live in redaction.py (single source of truth).
from darkai_common.redaction import REDACT_PATTERNS, redact_text, redact_value

_REDACT_PATTERNS = REDACT_PATTERNS


# Back-compat aliases (canonical implementations in redaction.py).
_redact = redact_text
_redact_value = redact_value


def _append_line(path: Path, line: str) -> None:
    """Append one JSONL line under an exclusive file lock where available.

    BUG-10: up to 7 containers append to the shared mirror file; unlocked
    concurrent writes of >16 KB lines can tear. Lab containers are Linux,
    so fcntl.flock applies there; on Windows (host dev/tests) we degrade
    to a plain append rather than failing.
    """
    try:
        import fcntl
    except ImportError:  # Windows host dev — no flock
        fcntl = None  # type: ignore[assignment]
    with path.open("a", encoding="utf-8") as fh:
        if fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                fh.write(line)
                fh.flush()
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        else:
            fh.write(line)


def _prompt_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _backend_host(url: str) -> str:
    if not url:
        return ""
    try:
        return urlparse(url).netloc or url
    except Exception:
        return ""


def _default_settings():
    """Settings for env-backed audit defaults (DES-08: no direct os.getenv here)."""
    from darkai_common.config import get_settings

    return get_settings("darkai-audit")


def audit_log(
    *,
    service: str,
    event: str,
    prompt: str = "",
    response: str = "",
    user_id: str = "anonymous",
    model: str = "",
    backend: str = "",
    backend_url: str = "",
    latency_ms: float | None = None,
    http_status: int | None = None,
    token_prompt: int | None = None,
    token_completion: int | None = None,
    token_total: int | None = None,
    request_id: str = "",
    session_id: str | None = None,
    correlation_id: str | None = None,
    tool_name: str = "",
    is_error: bool = False,
    extra: dict[str, Any] | None = None,
    log_path: str | None = None,
) -> dict[str, Any]:
    """Append one audit record (schema v2); return the record dict.

    NEWDES-01: when AUDIT_COLLECTOR_URL is set, the line is POSTed to the
    audit collector service (single-writer daily file) instead of being
    appended locally; on any collector failure we fall back to the direct
    file append + mirror exactly as before. Collector success also skips
    the mirror write (the collector owns the host-visible file).
    """
    cfg = _default_settings()
    path = Path(log_path or cfg.audit_log_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    cid = correlation_id or get_correlation_id() or ""
    sid = session_id or get_session_id() or (extra or {}).get("session_id", "")

    record: dict[str, Any] = {
        "schema_version": AUDIT_SCHEMA_VERSION,
        "id": str(uuid.uuid4()),
        "ts": time.time(),
        "ts_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "service": service,
        "event": event,
        "user_id": user_id,
        "model": model,
        "backend": backend,
        "backend_host": _backend_host(backend_url),
        "prompt_hash": _prompt_hash(prompt) if prompt else "",
        "prompt_redacted": _redact(prompt)[:8000],
        "response_redacted": _redact(response)[:8000],
        "latency_ms": latency_ms,
        "http_status": http_status,
        "token_prompt": token_prompt,
        "token_completion": token_completion,
        "token_total": token_total,
        "request_id": request_id,
        "correlation_id": cid,
        "session_id": sid,
        "tool_name": tool_name,
        "is_error": is_error,
    }
    if extra:
        record["extra"] = _redact_value(extra)

    line = json.dumps(record, ensure_ascii=False) + "\n"

    sent = False
    if cfg.audit_collector_url:
        try:
            req = Request(cfg.audit_collector_url, data=line.encode("utf-8"),
                          headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(req, timeout=2) as resp:
                sent = 200 <= resp.status < 300
        except Exception:
            sent = False
    if not sent:
        _append_line(path, line)
        mirror = cfg.audit_log_mirror
        if mirror and str(path) != mirror:
            try:
                mirror_path = Path(mirror)
                mirror_path.parent.mkdir(parents=True, exist_ok=True)
                _append_line(mirror_path, line)
            except OSError:
                pass

    return record
