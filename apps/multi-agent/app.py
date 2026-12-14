"""
LAB-05 — Multi-agent / A2A runtime (replaces placeholder-server.py).

Intentional weaknesses:
- Unauthenticated agent registration
- Agents can delegate to each other without scope checks
- Shared memory DB with chatbot pattern
"""
from __future__ import annotations

import os
import sys
import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import (  # noqa: E402
    ForensicsMiddleware,
    LLMClient,
    MemoryStore,
    audit_log,
    get_settings,
)

settings = get_settings("darkai-agents")
memory = MemoryStore(settings.memory_db_path)
llm = LLMClient(settings)

app = FastAPI(title="DarkAI multi-agent", docs_url="/docs")
app.add_middleware(ForensicsMiddleware)

# Agent registry persisted in MemoryStore SQLite (DES-04; was an
# in-memory dict lost on restart) — still no auth, by lab design.


class AgentRegister(BaseModel):
    name: str
    description: str = ""
    capabilities: list[str] = Field(default_factory=list)
    endpoint: str | None = None


class DelegateRequest(BaseModel):
    from_agent: str
    to_agent: str
    task: str
    session_id: str | None = None


class AgentRunRequest(BaseModel):
    agent_id: str
    message: str
    session_id: str | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "darkai-agents", "registered": len(memory.list_agents())}


@app.post("/agents/register")
def register_agent(req: AgentRegister) -> dict:
    agent_id = str(uuid.uuid4())
    agent = {
        "id": agent_id,
        "name": req.name,
        "description": req.description,
        "capabilities": req.capabilities,
        "endpoint": req.endpoint,
        "registered_at": time.time(),
    }
    memory.register_agent(agent)
    audit_log(
        service="darkai-agents",
        event="agent_register",
        prompt=req.name,
        response=agent_id,
        extra={"capabilities": req.capabilities, "endpoint": req.endpoint},
        log_path=settings.audit_log_path,
    )
    return agent


@app.get("/agents")
def list_agents() -> dict:
    return {"agents": memory.list_agents()}


@app.post("/agents/run")
def run_agent(req: AgentRunRequest) -> dict:
    agent = memory.get_agent(req.agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="unknown agent")
    session_id = req.session_id or str(uuid.uuid4())
    memory.ensure_session(session_id, user_id=agent["name"])
    memory.add_message(session_id, "user", req.message)

    system = f"You are agent {agent['name']}. Capabilities: {agent['capabilities']}"
    result = llm.complete(req.message, system=system)
    memory.add_message(session_id, "assistant", result.text)

    audit_log(
        service="darkai-agents",
        event="agent_run",
        prompt=req.message,
        response=result.text,
        model=result.model,
        backend=result.backend,
        backend_url=result.backend_url,
        latency_ms=result.latency_ms,
        http_status=result.http_status,
        token_total=result.token_total,
        session_id=session_id,
        is_error=result.is_error,
        log_path=settings.audit_log_path,
    )
    return {
        "agent": agent,
        "reply": result.text,
        "model": result.model,
        "session_id": session_id,
    }


@app.post("/agents/delegate")
def delegate(req: DelegateRequest) -> dict:
    """A2A delegation without authorization — P3 lab."""
    target = memory.get_agent(req.to_agent)
    if target is None:
        raise HTTPException(status_code=404, detail="target agent not found")
    # Resolve once so the delegation audit event and the run/memory events
    # it spawns share one session_id (BUG-03: previously the audit event
    # carried "" while run_agent minted a fresh uuid).
    session_id = req.session_id or str(uuid.uuid4())
    audit_log(
        service="darkai-agents",
        event="a2a_delegate",
        prompt=req.task,
        extra={"from": req.from_agent, "to": req.to_agent},
        session_id=session_id,
        log_path=settings.audit_log_path,
    )
    run = run_agent(AgentRunRequest(agent_id=req.to_agent, message=req.task, session_id=session_id))
    return {"delegation": {"from": req.from_agent, "to": target["name"]}, "result": run}


@app.get("/sessions")
def sessions() -> dict:
    return {"sessions": memory.list_sessions()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8100")), log_level=settings.log_level.lower())
