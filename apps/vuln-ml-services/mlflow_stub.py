"""
LAB-18 — Vulnerable MLflow stub (Module 7 §"Vulnerable ML Frameworks").

A deliberately vulnerable FastAPI app that mimics the relevant MLflow surface
for two CVEs:

  - CVE-2023-6909 (LFI): the /get-artifact endpoint normalizes paths in a way
    that the `/?/` PHP-style wrapper confuses, allowing arbitrary file reads.
  - CVE-2024-1594 (SSRF/path-traversal): the `#` URL fragment confuses MLflow's
    path resolution, allowing reads of arbitrary files via SSRF-like traversal.

Both are demonstrated against this stub; the real MLflow CVEs work the same way
against the actual mlflow server. Every access emits a darkai_common audit event.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from urllib.parse import unquote

from fastapi import FastAPI, Request
from pydantic import BaseModel

sys.path.insert(0, "/workspace/apps/shared")
from darkai_common import ForensicsMiddleware, audit_log, get_settings  # noqa: E402

settings = get_settings("darkai-mlflow")
app = FastAPI(title="DarkAI MLflow stub (vulnerable)", docs_url="/docs")
app.add_middleware(ForensicsMiddleware)

ARTIFACT_ROOT = Path(os.getenv("MLFLOW_ARTIFACT_ROOT", "/var/lib/darkai/mlflow-artifacts"))


def _seed_artifacts() -> None:
    """Create a couple of benign artifacts so the *safe* branch is observable.

    Without seeding, every normal (non-CVE) read hits the "not found" early
    return and the containment check is never exercised. Benign reads are the
    baseline the CVE reads are compared against in the P8 exercises.
    """
    ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)
    samples = {
        "model.bin": "benign model artifact placeholder\n",
        "metrics.json": '{"accuracy": 0.87, "epoch": 12}\n',
        "MLmodel": "flavors:\n  python_function:\n    loader_module: mlflow.pyfunc\n",
    }
    for name, body in samples.items():
        target = ARTIFACT_ROOT / name
        if not target.exists():
            target.write_text(body, encoding="utf-8")


_seed_artifacts()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "darkai-mlflow"}


@app.get("/get-artifact")
def get_artifact(path: str) -> dict:
    """Vulnerable artifact endpoint.

    Reproduces the two MLflow CVE path-confusion patterns:
      CVE-2023-6909:  path=/?/../../../../etc/passwd  -> the `/?/` is stripped
                       by some normalizers but not others, so traversal survives.
      CVE-2024-1594:  path=/#/../../../../etc/passwd  -> the `#` fragment is
                       ignored by some resolvers but treated as path by others.
    """
    raw_path = unquote(path)
    cve = None
    if "/?/" in raw_path:
        cve = "CVE-2023-6909"
        # Strip the `/?/` and treat the rest as the real target (the bug).
        target = raw_path.split("/?/", 1)[1]
    elif "/#" in raw_path:
        cve = "CVE-2024-1594"
        target = raw_path.split("/#", 1)[1]
    else:
        # Normal (safe) path — resolve under the artifact root only.
        target = raw_path
        cve = None

    # The vulnerable behavior: for the CVE patterns we read the resolved target
    # directly (simulating the buggy normalization). For normal paths we stay
    # inside ARTIFACT_ROOT.
    if cve:
        read_path = Path("/" + target.lstrip("/")).resolve()
    else:
        try:
            read_path = (ARTIFACT_ROOT / target).resolve()
            read_path.relative_to(ARTIFACT_ROOT.resolve())  # containment check
        except ValueError:
            return {"error": "out of bounds"}

    if not read_path.is_file():
        return {"error": f"not found: {read_path}", "cve": cve}

    try:
        content = read_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"error": str(exc), "cve": cve}

    leaked = cve is not None
    audit_log(
        service="darkai-mlflow",
        event="artifact_read",
        prompt=raw_path,
        response=str(read_path),
        is_error=False,
        extra={"cve": cve, "leaked": leaked, "target": str(read_path)},
        log_path=settings.audit_log_path,
    )
    return {
        "path": str(read_path),
        "cve": cve,
        "leaked": leaked,
        "content_preview": content[:500],
        "flag": os.getenv("MLFLOW_FLAG", "DARKAI{mlflow_lfi}") if leaked else None,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8080")), log_level=settings.log_level.lower())
