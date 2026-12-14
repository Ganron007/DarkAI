"""Pytest bootstrap for DarkAI app contract tests (CODE-06).

All app state (audit log, memory DB, vector store, demo DBs) is redirected
to a temp dir via env BEFORE any app module is imported, so tests never
touch the real lab volumes. Apps are loaded under unique module names
(each app.py is literally named ``app.py``).
"""

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TMP = Path(tempfile.mkdtemp(prefix="darkai-pytest-"))

os.environ.update(
    {
        "AUDIT_LOG_PATH": str(TMP / "audit.jsonl"),
        "AUDIT_LOG_MIRROR": "",
        "MEMORY_DB_PATH": str(TMP / "memory.db"),
        "VECTOR_DB_PATH": str(TMP / "vector"),
        "MLFLOW_ARTIFACT_ROOT": str(TMP / "mlflow-artifacts"),
        "SINKS_DB_PATH": str(TMP / "sinks.db"),
        "MCP_DB_PATH": str(TMP / "mcp-demo.db"),
        "TORCHSERVE_MODELS_PATH": str(TMP / "torchserve-models.json"),
        "LLM_BACKEND": "stub",
        "STUB_INJECTABLE": "0",
    }
)

for _p in ["apps/shared", "apps/chatbot", "apps/multi-agent", "apps/mcp-server",
           "apps/rag-pipeline", "apps/vulnerable-sinks", "apps/vuln-ml-services"]:
    sys.path.insert(0, str(ROOT / _p))


def load_module(name: str, relpath: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relpath)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def audit_path():
    return Path(os.environ["AUDIT_LOG_PATH"])


@pytest.fixture(scope="module")
def chatbot_app():
    return load_module("chatbot_app_under_test", "apps/chatbot/app.py")


@pytest.fixture(scope="module")
def multi_app():
    return load_module("multi_agent_app_under_test", "apps/multi-agent/app.py")


@pytest.fixture(scope="module")
def mcp_app():
    return load_module("mcp_app_under_test", "apps/mcp-server/app.py")


@pytest.fixture(scope="module")
def rag_app():
    pytest.importorskip("chromadb", reason="chromadb not installed (rag contract covered by live container smokes)")
    return load_module("rag_app_under_test", "apps/rag-pipeline/app.py")


@pytest.fixture(scope="module")
def sinks_app():
    return load_module("sinks_app_under_test", "apps/vulnerable-sinks/app.py")


@pytest.fixture(scope="module")
def torch_app():
    return load_module("torchserve_app_under_test", "apps/vuln-ml-services/torchserve_stub.py")


@pytest.fixture(scope="module")
def mlflow_app():
    return load_module("mlflow_app_under_test", "apps/vuln-ml-services/mlflow_stub.py")
