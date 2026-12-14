# DarkAI Forensics — Evidence Model (F0)

> **Companion:** `docs/D0-forensics-exercises.md` · `tools/darkai-triage/` · `docs/telemetry-review-procedure.md`

## Two evidence tiers

| Tier | Sources | When | Investigation tool |
|------|---------|------|-------------------|
| **Thick** | Claude Code `.jsonl`, Codex rollout, Cursor agent logs | IDE/agent study + repo work | **darkai-triage** (ASF-derived UI) |
| **Thin** | `prompt-audit.jsonl`, optional mitmproxy HAR | DeepSeek/MiMo API via lab apps | **darkai-triage** `darkai-audit` adapter |

**Rule:** Remote API providers do not give you server-side prompts. Log everything on the client.

## Audit schema v2 (`prompt-audit.jsonl`)

| Field | Purpose |
|-------|---------|
| `schema_version` | Currently `2` |
| `ts_iso` | Timeline anchor (UTC) |
| `service` | `darkai-chatbot`, `darkai-rag`, `darkai-mcp`, `darkai-agents`, `darkai-sinks`, `darkai-memory`, `darkai-torchserve`, `darkai-mlflow` |
| `event` | `chat_completion`, `tool_call`, `ingest`, `export_all`, `a2a_delegate`, … |
| `session_id` | Group user conversation |
| `correlation_id` | Cross-service request chain (`X-Correlation-ID`) |
| `model` / `backend` / `backend_host` | DeepSeek/MiMo/Ollama/stub |
| `prompt_redacted` / `response_redacted` | Analyst-readable (secrets stripped) |
| `prompt_hash` | Hunt/dedup without storing raw prompt twice |
| `latency_ms`, `http_status` | API health / abuse |
| `token_prompt`, `token_completion`, `token_total` | Exfil/volume hunts |
| `request_id` | Vendor correlation (when returned) |
| `tool_name`, `is_error` | MCP/tool forensics |

## Normalized timeline events (darkai-triage)

Maps to ASF event types: `prompt`, `response`, `thinking`, `tool`, `system`, `gap`.

## Collection checklist (per lab session)

1. `artifacts/logs/prompt-audit.jsonl` (live lab)
2. Optional: `~/.claude/projects/**/*.jsonl` (thick agent evidence)
3. Optional: `~/.codex/sessions/**/*.jsonl`
4. Docker logs: `docker compose logs darkai-llm darkai-mcp …`
5. Praxis SARIF: `artifacts/sarif/*.sarif`
6. Save **case file** from darkai-triage before wiping volumes

## DeepSeek / MiMo `.env` pattern

```ini
LLM_BACKEND=openai
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_API_KEY=sk-...
OPENAI_MODEL=deepseek-chat
```

MiMo and other OpenAI-compatible endpoints use the same shape; only `OPENAI_BASE_URL` and `OPENAI_MODEL` change.

## Retention guidance

| Data | Retention | Share externally |
|------|-----------|------------------|
| Raw audit JSONL | Until phase graded | After darkai-triage redaction |
| Case file (.json) | Course archive | Yes (redacted) |
| API keys | Never in git | Never |

## Detection join keys

`correlation_id` → stitch chatbot → MCP → RAG in one supertimeline.  
`session_id` → user session abuse.  
`prompt_hash` → repeat attack detection.
