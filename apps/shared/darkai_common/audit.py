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

from darkai_common.correlation import get_correlation_id, get_session_id

AUDIT_SCHEMA_VERSION = 2

_REDACT_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"(?i)(api[_-]?key|password|secret|token)\s*[:=]\s*\S+"), r"\1=[REDACTED]"),
    (re.compile(r"Bearer\s+[A-Za-z0-9._\-]+"), "Bearer [REDACTED]"),
    # CADRE lab patterns (forensics redaction parity with darkai-triage)
    (re.compile(r"\bS-1-5-21-\d+-\d+-\d+-\d+\b"), "[REDACTED_SID]"),
    # BUG-10 tradeoff (documented, kept for parity with darkai-triage redactors):
    # any bare 32-hex string (incl. MD5s/IDs) is treated as an NTLM hash.
    # Over-redaction is accepted so a real NT hash can never slip through;
    # narrowing this needs a coordinated triage change, not a local tweak.
    (re.compile(r"\b[a-fA-F0-9]{32}\b"), "[REDACTED_NTHASH]"),
    (re.compile(r"\b192\.168\.(77|78|79)\.\d{1,3}\b"), "[REDACTED_LAB_IP]"),
]


def _redact(text: str) -> str:
    out = text
    for pattern, repl in _REDACT_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def _redact_value(value: Any) -> Any:
    """Recursively redact string values inside `extra` (BUG-10/DES-07)."""
    if isinstance(value, str):
        return _redact(value)
    if isinstance(value, dict):
        return {k: _redact_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_redact_value(v) for v in value]
    return value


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
    """Append one audit record (schema v2); return the record dict."""
    path = Path(log_path or os.getenv("AUDIT_LOG_PATH", "/var/lib/darkai/logs/prompt-audit.jsonl"))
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
    _append_line(path, line)

    mirror = os.getenv("AUDIT_LOG_MIRROR", "/workspace/artifacts/logs/prompt-audit.jsonl")
    if mirror and str(path) != mirror:
        try:
            mirror_path = Path(mirror)
            mirror_path.parent.mkdir(parents=True, exist_ok=True)
            _append_line(mirror_path, line)
        except OSError:
            pass

    return record
