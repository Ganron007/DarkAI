"""Shared utilities for DarkAI lab apps (audit, LLM, memory, forensics).

DES-02: ForensicsMiddleware (Starlette/FastAPI-only) is loaded lazily via
module __getattr__ so stdlib/Flask consumers (e.g. vulnerable-sinks) can
import audit/settings without pulling in Starlette.
"""

from darkai_common.audit import AUDIT_SCHEMA_VERSION, audit_log
from darkai_common.config import Settings, get_settings
from darkai_common.correlation import get_correlation_id, get_session_id, new_correlation_id
from darkai_common.llm_client import LLMClient, LLMResult
from darkai_common.memory import MemoryStore
from darkai_common.redaction import redact_text

__all__ = [
    "AUDIT_SCHEMA_VERSION",
    "ForensicsMiddleware",
    "LLMClient",
    "LLMResult",
    "MemoryStore",
    "Settings",
    "audit_log",
    "get_correlation_id",
    "get_session_id",
    "get_settings",
    "new_correlation_id",
    "redact_text",
]


def __getattr__(name: str):
    if name == "ForensicsMiddleware":
        from darkai_common.middleware import ForensicsMiddleware

        return ForensicsMiddleware
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(list(globals()) + ["ForensicsMiddleware"])
