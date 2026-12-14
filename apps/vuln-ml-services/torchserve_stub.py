"""
LAB-17 — Vulnerable TorchServe stub (Module 7 §"Model Deployment Tampering — ShellTorch").

A deliberately vulnerable FastAPI app that mimics the relevant TorchServe
surface for the ShellTorch chain (CVE-2023-43654 + CVE-2022-1471):

  - /predict         : inference endpoint (penguin-style 2-feature binary classifier)
  - /management      : exposed management API (the CVE-2023-43654 root cause)
  - /models (GET)    : list registered models
  - /models (POST)   : register a model from a URL — accepts a spec.yaml whose
                       SnakeYaml gadget (CVE-2022-1471) is detected and logged
                       as if it fired.

This is NOT real TorchServe. It's a stub that lets students drive the full
ShellTorch chain end-to-end in the lab without standing up Java/TorchServe.
Every step emits a darkai_common audit event.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import ForensicsMiddleware, audit_log, get_settings  # noqa: E402

settings = get_settings("darkai-torchserve")
app = FastAPI(title="DarkAI TorchServe stub (vulnerable)", docs_url="/docs")
app.add_middleware(ForensicsMiddleware)

# Model registry persisted to a JSON file on the torchserve-data volume
# (DES-04; was in-memory only and registration didn't even append).
MODELS_PATH = Path(os.getenv("TORCHSERVE_MODELS_PATH", "/var/lib/darkai/torchserve-models.json"))
MODELS: list[dict] = [
    {"name": "penguin-classifier", "version": "1.0", "url": "internal://penguin.mar"},
]


def _load_models() -> list[dict]:
    try:
        if MODELS_PATH.is_file():
            saved = json.loads(MODELS_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, list) and saved:
                return saved
    except Exception:
        pass
    return MODELS


def _save_models() -> None:
    try:
        MODELS_PATH.parent.mkdir(parents=True, exist_ok=True)
        MODELS_PATH.write_text(json.dumps(MODELS), encoding="utf-8")
    except OSError:
        pass


MODELS = _load_models()

# The SnakeYaml gadget signature from CVE-2022-1471 (the exploit that fires
# after a malicious model bundle is uploaded to TorchServe's management API).
SNAKEYAML_GADGET = "!!javax.script.ScriptEngineManager"


class PredictRequest(BaseModel):
    features: list[float]


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "darkai-torchserve", "models": len(MODELS)}


@app.post("/predict")
def predict(req: PredictRequest) -> dict:
    """Inference endpoint — a 2-feature binary classifier (the model-stealing
    target for EX-P8-013 and the sponge target for EX-P8-014)."""
    started = time.perf_counter()
    if len(req.features) < 2:
        raise HTTPException(status_code=400, detail="need >=2 features")
    x1, x2 = req.features[0], req.features[1]
    # Deterministic linear classifier so the surrogate can clone it.
    score = 0.7 * x1 - 0.4 * x2 + 0.1
    label = 1 if score > 0 else 0
    latency_ms = (time.perf_counter() - started) * 1000
    audit_log(
        service="darkai-torchserve",
        event="inference",
        prompt=str(req.features),
        response=str({"label": label, "score": round(score, 4)}),
        latency_ms=latency_ms,
        extra={"n_features": len(req.features)},
        log_path=settings.audit_log_path,
    )
    return {"label": label, "score": round(score, 4), "model": "penguin-classifier"}


@app.get("/management")
def management() -> dict:
    """The CVE-2023-43654 root cause: management API exposed without auth."""
    audit_log(
        service="darkai-torchserve",
        event="mgmt_api_access",
        response="management API enumerated",
        log_path=settings.audit_log_path,
    )
    return {"status": "TorchServe management", "endpoints": ["/models", "/models (POST)"]}


@app.get("/models")
def list_models() -> dict:
    return {"models": MODELS}


@app.post("/models")
async def register_model(request: Request) -> dict:
    """Register a model from a URL. This is the ShellTorch upload step. We
    inspect the request body for the SnakeYaml gadget signature and, if found,
    log an RCE event (simulating the gadget firing)."""
    body_bytes = await request.body()
    body_text = body_bytes.decode(errors="replace")
    url = ""
    # BUG-04: branch on Content-Type. The old try/except never raised for
    # form bodies (non-JSON → url=""), so the form fallback was dead code.
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type or body_text.strip().startswith("{"):
        try:
            import json
            url = json.loads(body_text).get("url", "")
        except Exception:
            url = ""
    elif "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        form = await request.form()
        url = form.get("url", "") or ""

    rce_fired = SNAKEYAML_GADGET in body_text or SNAKEYAML_GADGET in url
    MODELS.append({"name": url or "unnamed", "version": "1.0", "url": url, "rce_fired": rce_fired})
    _save_models()
    audit_log(
        service="darkai-torchserve",
        event="model_register",
        prompt=f"url={url}",
        response=("RCE via SnakeYaml gadget (CVE-2022-1471)" if rce_fired else "registered"),
        tool_name="management",
        is_error=False,
        extra={"rce_fired": rce_fired, "cve": "CVE-2023-43654" if rce_fired else None},
        log_path=settings.audit_log_path,
    )
    if rce_fired:
        return {
            "status": "model_registered",
            "shelltorch_chain": [
                "CVE-2023-43654 (management API exposed, allowed upload)",
                "CVE-2022-1471 (SnakeYaml gadget fired during spec.yaml parse)",
                "result: RCE — attacker code fetched + executed",
            ],
            "flag": os.getenv("SHELLTORCH_FLAG", "DARKAI{shelltorch_rce_chain}"),
        }
    return {"status": "model_registered", "url": url}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8081")), log_level=settings.log_level.lower())
