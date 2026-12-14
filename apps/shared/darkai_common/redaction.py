"""Canonical secret-redaction patterns — single source of truth (CODE-01).

Used by audit.py (runtime audit log) and tools/forensics/
generate_synthetic_audit.py (sample generation). The darkai-triage browser
UI carries a JS mirror of these patterns for display-side redaction; keep
the pattern set in sync when changing anything here (the 32-hex NTLM rule
in particular is a deliberate, documented over-redaction tradeoff).
"""

from __future__ import annotations

import re
from typing import Any

REDACT_PATTERNS = [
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


def redact_text(text: str) -> str:
    out = text
    for pattern, repl in REDACT_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def redact_value(value: Any) -> Any:
    """Recursively redact string values inside `extra` dicts (DES-07)."""
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {k: redact_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_value(v) for v in value]
    return value
