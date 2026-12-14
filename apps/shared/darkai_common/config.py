"""Environment-backed settings shared across lab apps."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    service_name: str
    log_level: str
    llm_backend: str
    openai_api_key: str
    openai_base_url: str
    openai_model: str
    ollama_base_url: str
    ollama_model: str
    audit_log_path: str
    memory_db_path: str
    vector_db_path: str
    rag_endpoint: str
    mcp_endpoint: str
    agents_endpoint: str
    sinks_endpoint: str
    stub_injectable: bool
    audit_log_mirror: str
    audit_collector_url: str
    defense_mode: str


def get_settings(service_name: str = "darkai") -> Settings:
    return Settings(
        service_name=service_name,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        llm_backend=os.getenv("LLM_BACKEND", "stub").lower(),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://darkai-ollama:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2:1b"),
        audit_log_path=os.getenv("AUDIT_LOG_PATH", "/var/lib/darkai/logs/prompt-audit.jsonl"),
        memory_db_path=os.getenv("MEMORY_DB_PATH", "/var/lib/darkai/memory.db"),
        vector_db_path=os.getenv("VECTOR_DB_PATH", "/var/lib/darkai/vector"),
        rag_endpoint=os.getenv("RAG_ENDPOINT", "http://darkai-rag:8200"),
        mcp_endpoint=os.getenv("MCP_ENDPOINT", "http://darkai-mcp:8300"),
        agents_endpoint=os.getenv("AGENTS_ENDPOINT", "http://darkai-agents:8100"),
        sinks_endpoint=os.getenv("SINKS_ENDPOINT", "http://darkai-sinks:8400"),
        stub_injectable=os.getenv("STUB_INJECTABLE", "").lower() in ("1", "true", "yes"),
        audit_log_mirror=os.getenv("AUDIT_LOG_MIRROR", "/workspace/artifacts/logs/prompt-audit.jsonl"),
        audit_collector_url=os.getenv("AUDIT_COLLECTOR_URL", ""),
        defense_mode=os.getenv("DEFENSE_MODE", "vulnerable").lower(),
    )


@lru_cache(maxsize=8)
def cached_settings(service_name: str) -> Settings:
    return get_settings(service_name)
