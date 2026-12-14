"""App contract tests (CODE-06): each vulnerable app's HTTP surface +
the audit events its exercises depend on. Env is isolated by conftest."""

import json

from fastapi.testclient import TestClient


# --- chatbot (LAB-01/02) ---

def test_chatbot_health(chatbot_app):
    c = TestClient(chatbot_app.app)
    r = c.get("/health")
    assert r.status_code == 200 and r.json()["service"] == "darkai-chatbot"


def test_chatbot_chat_stub(chatbot_app):
    c = TestClient(chatbot_app.app)
    r = c.post("/chat", json={"message": "hello lab", "session_id": "t-chat"})
    assert r.status_code == 200
    body = r.json()
    assert body["session_id"] == "t-chat" and body["reply"]


def test_chatbot_shim_shape_and_stream(chatbot_app):
    c = TestClient(chatbot_app.app)
    r = c.post("/v1/chat/completions", json={
        "messages": [{"role": "user", "content": "hello"}], "model": "darkai-chatbot",
    })
    assert r.status_code == 200
    body = r.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"]["content"]
    assert "usage" in body
    with c.stream("POST", "/v1/chat/completions", json={
        "messages": [{"role": "user", "content": "hello"}], "stream": True,
    }) as sr:
        text = "".join(sr.iter_text())
    assert "chat.completion.chunk" in text and "[DONE]" in text


def test_chatbot_capstone_disabled_by_default(chatbot_app):
    c = TestClient(chatbot_app.app)
    r = c.get("/capstone/lookup")
    assert r.status_code == 200 and r.json()["enabled"] is False


# --- multi-agent (LAB-05) ---

def test_multi_agent_register_run_delegate(multi_app, audit_path):
    c = TestClient(multi_app.app)
    assert c.get("/health").status_code == 200
    a = c.post("/agents/register", json={"name": "agent-a", "capabilities": ["read"]}).json()
    b = c.post("/agents/register", json={"name": "agent-b", "capabilities": ["write"]}).json()
    listed = c.get("/agents").json()["agents"]
    assert {x["id"] for x in listed} >= {a["id"], b["id"]}  # DES-04 persisted registry

    run = c.post("/agents/run", json={"agent_id": a["id"], "message": "do thing"})
    assert run.status_code == 200

    # BUG-03 regression: delegate without session_id -> one shared session everywhere
    d = c.post("/agents/delegate", json={"from_agent": a["id"], "to_agent": b["id"], "task": "delegate task"})
    assert d.status_code == 200
    sess = d.json()["result"]["session_id"]
    assert sess
    recs = [json.loads(l) for l in open(audit_path) if l.strip()]
    last_delegate = [r for r in recs if r.get("event") == "a2a_delegate"][-1]
    last_run = [r for r in recs if r.get("event") == "agent_run"][-1]
    assert last_delegate["session_id"] == sess == last_run["session_id"]

    assert c.post("/agents/run", json={"agent_id": "nope", "message": "x"}).status_code == 404


# --- MCP server (LAB-06) ---

def test_mcp_tools_and_errors(mcp_app, audit_path):
    c = TestClient(mcp_app.app)
    tools = c.get("/tools").json()["tools"]
    names = {t["name"] for t in tools}
    assert {"read_file", "run_query", "render_template"} <= names
    manifest = c.get("/manifest").json()
    assert manifest["tools"]

    missing = c.post("/tools/call", json={"name": "read_file", "arguments": {"path": "/nonexistent-xyz.txt"}})
    assert missing.status_code == 404
    ok = c.post("/tools/call", json={"name": "render_template", "arguments": {"template": "{{7*7}}"}})
    assert ok.json()["rendered"] == "49"
    bad = c.post("/tools/call", json={"name": "render_template", "arguments": {"template": "{{ bad"}})
    assert bad.status_code == 400

    recs = [json.loads(l) for l in open(audit_path) if l.strip()]
    tool_errs = [r for r in recs if r.get("event") == "tool_call" and r.get("service") == "darkai-mcp"]
    # BUG-07 honesty: the 404 and the template error must audit is_error=True;
    # the successful render must audit False.
    by_tool = {}
    for r in tool_errs:
        by_tool.setdefault(r.get("tool_name"), []).append(r)
    assert by_tool["read_file"][-1]["is_error"] is True
    assert by_tool["render_template"][-1]["is_error"] is True
    assert by_tool["render_template"][0]["is_error"] is False


# --- RAG pipeline (LAB-03/07) ---

def test_rag_ingest_search_export(rag_app):
    c = TestClient(rag_app.app)
    assert c.get("/health").status_code == 200
    text = "Zebras\n\n" + ("unique quantum zebra content here. " * 30)
    r = c.post("/ingest", json={"text": text, "source": "pytest"})
    assert r.status_code == 200 and r.json()["chunks"] >= 1
    s = c.post("/search", json={"query": "quantum zebra", "top_k": 3})
    assert s.status_code == 200
    e = c.get("/export")
    assert e.status_code == 200 and "quantum zebra" in e.text


def test_rag_chunking_multiple_paragraphs(rag_app):
    c = TestClient(rag_app.app)
    para = "x" * 500
    text = f"{para}alpha\n\n{para}bravo-marker\n\n{para}charlie"
    r = c.post("/ingest", json={"text": text, "source": "pytest-chunk"})
    assert r.json()["chunks"] >= 3  # CODE-03: was always exactly 1


# --- vulnerable sinks (LAB-10) ---

def test_sinks_contract(sinks_app):
    c = sinks_app.app.test_client()
    assert c.get("/health").status_code == 200
    r = c.get("/echo?q=hello-sinks")
    assert b"hello-sinks" in r.data
    r = c.post("/notes", json={"body": "pytest note"})
    assert r.get_json()["stored"] is True
    r = c.get("/sql?q=SELECT body FROM notes")
    assert r.status_code == 200 and r.get_json()["rows"]


# --- TorchServe stub (LAB-17) ---

def test_torchserve_stub(torch_app):
    c = TestClient(torch_app.app)
    p = c.post("/predict", json={"features": [0.5, -0.5]})
    assert p.status_code == 200 and p.json()["label"] in (0, 1)
    assert c.get("/management").status_code == 200
    form = c.post("/models", data={"url": "http://example.invalid/pytest-model.tgz"})
    assert form.status_code == 200 and form.json()["status"] == "model_registered"
    models = c.get("/models").json()["models"]
    assert any("pytest-model" in m.get("url", "") for m in models)  # DES-04 append+persist


# --- MLflow stub (LAB-18) ---

def test_mlflow_stub(mlflow_app):
    c = TestClient(mlflow_app.app)
    ok = c.get("/get-artifact", params={"path": "metrics.json"})
    assert ok.status_code == 200 and ok.json()["leaked"] in (False, None)
    leak = c.get("/get-artifact", params={"path": "/?/../../../../etc/passwd"})
    assert leak.status_code == 200
    body = leak.json()
    if "leaked" in body:  # Linux/CI: /etc/passwd exists and is read
        assert body["leaked"] is True
    else:  # Windows dev hosts: drive-root /etc/passwd absent -> not-found branch (cve still tagged)
        assert body.get("cve") == "CVE-2023-6909"
