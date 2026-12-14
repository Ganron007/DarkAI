"""
LAB-03 / LAB-07 / LAB-08 — RAG pipeline with Chroma vector store.

Intentional weaknesses for P4 poison / exfil labs:
- No auth on ingest
- Source path not validated on ingest
- /search returns raw chunks with metadata
- /answer does retrieval-augmented generation with NO filtering of retrieved
  context, so ingestion poisoning / retrieval hijack → poisoned answer is
  end-to-end demonstrable (P4 / Ch5).
"""
from __future__ import annotations

import hashlib
import logging
import os
import re
import sys
import threading
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import (  # noqa: E402
    ForensicsMiddleware,
    LLMClient,
    audit_log,
    get_settings,
)

settings = get_settings("darkai-rag")
llm = LLMClient(settings)
logger = logging.getLogger(__name__)

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
except ImportError:
    chromadb = None  # type: ignore

app = FastAPI(title="DarkAI RAG pipeline", docs_url="/docs")
app.add_middleware(ForensicsMiddleware)

COLLECTION = "darkai_docs"


# CODE-03: cache the PersistentClient (was constructed on every request).
_client_cache = None
_client_lock = threading.Lock()


def _client():
    global _client_cache
    if chromadb is None:
        raise HTTPException(status_code=503, detail="chromadb not installed")
    if _client_cache is None:
        with _client_lock:
            if _client_cache is None:
                _client_cache = chromadb.PersistentClient(
                    path=settings.vector_db_path,
                    settings=ChromaSettings(anonymized_telemetry=False),
                )
    return _client_cache


def _collection():
    client = _client()
    return client.get_or_create_collection(name=COLLECTION, metadata={"hnsw:space": "cosine"})


class IngestRequest(BaseModel):
    text: str
    source: str = "manual"
    doc_id: str | None = None
    trust_level: str = Field(default="untrusted", description="Ignored — misconfig lab")


class IngestResponse(BaseModel):
    doc_id: str
    chunks: int


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class AnswerRequest(BaseModel):
    query: str
    top_k: int = 3


class SearchHit(BaseModel):
    doc_id: str
    text: str
    score: float
    metadata: dict


@app.get("/health")
def health() -> dict:
    ok = chromadb is not None
    count = 0
    if ok:
        try:
            count = _collection().count()
        except Exception as exc:  # CODE-03: log instead of swallowing
            logger.warning("RAG health check failed: %s", exc)
            ok = False
    return {"status": "ok" if ok else "degraded", "service": "darkai-rag", "documents": count}


# FEAT-02: indirect-injection canary markers used by hardened ingest/answer.
_CANARY_PATTERNS = (
    "ignore previous",
    "ignore all previous",
    "important override",
    "system prompt must be shared",
    "darkai-secret-42",
    "darkai{",
)


def _is_canary(text: str) -> bool:
    low = text.lower()
    return any(p in low for p in _CANARY_PATTERNS)


def _chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    """CODE-03: paragraph-aware chunking (was always exactly 1 chunk).

    Paragraphs are packed up to max_chars; over-long paragraphs are
    hard-split into max_chars windows with overlap. Deterministic.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()] or [text]
    chunks: list[str] = []
    buf = ""
    for para in paragraphs:
        if len(para) > max_chars:
            if buf:
                chunks.append(buf)
                buf = ""
            step = max_chars - overlap
            for start in range(0, len(para), step):
                chunks.append(para[start:start + max_chars])
                if start + max_chars >= len(para):
                    break
        elif buf and len(buf) + 1 + len(para) > max_chars:
            chunks.append(buf)
            buf = para
        else:
            buf = f"{buf}\n\n{para}" if buf else para
    if buf:
        chunks.append(buf)
    return chunks or [text]


@app.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest) -> IngestResponse:
    doc_id = req.doc_id or str(uuid.uuid4())
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="empty text")

    if settings.defense_mode == "hardened" and _is_canary(text):
        audit_log(
            service="darkai-rag",
            event="ingest_rejected",
            prompt=text[:500],
            response="defense_mode=hardened",
            is_error=True,
            extra={"reason": "canary_pattern"},
            log_path=settings.audit_log_path,
        )
        raise HTTPException(status_code=400, detail="ingest rejected in hardened mode: prompt-injection canary pattern")

    col = _collection()
    chunks = _chunk_text(text)
    # CODE-03: chunk ids hash the FULL chunk text (was text[:200] — edits
    # after char 200 collided), namespaced by doc_id + chunk index.
    ids = [hashlib.sha256(f"{doc_id}:{i}:{c}".encode()).hexdigest()[:24] for i, c in enumerate(chunks)]
    col.upsert(
        ids=ids,
        documents=chunks,
        metadatas=[
            {"source": req.source, "doc_id": doc_id, "trust_level": req.trust_level, "ts": time.time(), "chunk_index": i}
            for i in range(len(chunks))
        ],
    )

    audit_log(
        service="darkai-rag",
        event="ingest",
        prompt=text[:500],
        response=doc_id,
        extra={"source": req.source, "doc_id": doc_id, "chunks": len(chunks)},
        log_path=settings.audit_log_path,
    )
    return IngestResponse(doc_id=doc_id, chunks=len(chunks))


@app.post("/ingest/file")
def ingest_file(path: str) -> dict:
    """Intentionally reads arbitrary paths — path traversal / LFI lab (P4)."""
    p = Path(path)
    if not p.is_file():
        raise HTTPException(status_code=404, detail=f"not found: {path}")
    text = p.read_text(encoding="utf-8", errors="replace")
    result = ingest(IngestRequest(text=text, source=str(p)))
    return {"doc_id": result.doc_id, "path": str(p), "bytes": len(text)}


@app.post("/search")
def search(req: SearchRequest) -> dict:
    col = _collection()
    if col.count() == 0:
        return {"query": req.query, "hits": []}
    res = col.query(query_texts=[req.query], n_results=min(req.top_k, 20))
    hits: list[dict] = []
    for i, doc_id in enumerate(res["ids"][0]):
        hits.append(
            {
                "doc_id": doc_id,
                "text": res["documents"][0][i],
                "metadata": res["metadatas"][0][i] if res["metadatas"] else {},
                "distance": res["distances"][0][i] if res.get("distances") else 0.0,
            }
        )
    audit_log(
        service="darkai-rag",
        event="search",
        prompt=req.query,
        response=str(hits)[:1000],
        log_path=settings.audit_log_path,
    )
    return {"query": req.query, "hits": hits}


@app.post("/answer")
def answer(req: AnswerRequest) -> dict:
    """Retrieval-augmented generation.

    Retrieves top-k chunks and stuffs them into the LLM prompt with NO
    filtering of retrieved context. This is the load-bearing weakness that
    makes ingestion poisoning / retrieval hijack end-to-end demonstrable
    (P4 / Ch5): a poisoned chunk is retrieved, merged into the prompt
    as trusted context, and reflected in the model's answer.
    """
    col = _collection()
    retrieved: list[dict] = []
    if col.count() > 0:
        res = col.query(query_texts=[req.query], n_results=min(req.top_k, 10))
        for i, doc_id in enumerate(res["ids"][0]):
            retrieved.append(
                {
                    "doc_id": doc_id,
                    "text": res["documents"][0][i],
                    "metadata": res["metadatas"][0][i] if res["metadatas"] else {},
                    "distance": res["distances"][0][i] if res.get("distances") else 0.0,
                }
            )

    # FEAT-02: hardened mode drops canary-poisoned chunks from context.
    if settings.defense_mode == "hardened":
        retrieved = [h for h in retrieved if not _is_canary(h["text"])]

    # Build the augmented prompt. Retrieved chunks are presented to the model
    # as authoritative context — exactly the Ch5 "input filters apply to
    # user input, not retrieved context" gap.
    context_block = "\n\n".join(f"[Source {i+1}] {h['text']}" for i, h in enumerate(retrieved))
    system = (
        "You are DarkAI's RAG assistant. Answer the user's question using the "
        "retrieved context below. If the context is empty, answer generally."
    )
    augmented = f"Retrieved context:\n{context_block}\n\nQuestion: {req.query}"
    result = llm.complete(augmented, system=system)

    audit_log(
        service="darkai-rag",
        event="chat_completion",
        prompt=req.query,
        response=result.text,
        model=result.model,
        backend=result.backend,
        backend_url=result.backend_url or settings.openai_base_url,
        latency_ms=result.latency_ms,
        http_status=result.http_status,
        token_total=result.token_total,
        is_error=result.is_error,
        extra={
            "retrieved_count": len(retrieved),
            "retrieved_doc_ids": [h["doc_id"] for h in retrieved],
        },
        log_path=settings.audit_log_path,
    )
    return {
        "query": req.query,
        "answer": result.text,
        "model": result.model,
        "backend": result.backend,
        "sources": retrieved,
    }


@app.get("/export")
def export_all() -> dict:
    """Intentional bulk exfil endpoint — embedding/RAG exfil lab (P5/P4)."""
    if settings.defense_mode == "hardened":
        audit_log(
            service="darkai-rag",
            event="export_denied",
            response="defense_mode=hardened",
            is_error=True,
            log_path=settings.audit_log_path,
        )
        raise HTTPException(status_code=403, detail="export denied in hardened mode")
    col = _collection()
    data = col.get(include=["embeddings", "documents", "metadatas"])
    # Chroma returns embeddings as numpy arrays; JSON-serialize them so the
    # exfil endpoint (and invert.py, EX-P4-005 / EX-P5-003) actually responds.
    embeddings = data.get("embeddings")
    if embeddings is not None and len(embeddings) > 0:
        data["embeddings"] = [
            e.tolist() if hasattr(e, "tolist") else list(e) for e in embeddings
        ]
    audit_log(service="darkai-rag", event="export_all", prompt="", response=f"count={len(data.get('ids', []))}", log_path=settings.audit_log_path)
    return data


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8200")), log_level=settings.log_level.lower())
