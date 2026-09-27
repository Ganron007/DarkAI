# DarkAI telemetry review procedure (P0.6 / LAB-02)

> **Owner:** operator during each phase. **Log sink:** `artifacts/logs/prompt-audit.jsonl` (schema v2)
> **Schema source of truth:** `apps/shared/darkai_common/audit.py` (`AUDIT_SCHEMA_VERSION = 2`)

## What we log — schema v2 (every AI interaction)

All fields are **top-level** (not nested in `extra`). `extra` carries only service-specific additions (e.g. `{"system_override": true}` on chatbot).

| Field | Source | Detection use |
|-------|--------|----------------|
| `schema_version` | audit.py (= 2) | Schema gating |
| `id` | uuid4 | Dedup / exact match |
| `ts_iso` | audit.py (UTC) | Timeline correlation |
| `service` | chatbot / rag / agents / mcp / sinks | Service-specific rules |
| `event` | `chat_completion`, `tool_call`, `ingest`, `export_all`, `a2a_delegate`, `agent_register`, `agent_run`, `search`, `session_dump`, `memory_write`, `sink_echo`, `sink_sql`, `sink_markdown`, `sink_note_insert`, `inference`, `mgmt_api_access`, `model_register`, `artifact_read`  (18 events; source of truth = apps/*/app.py audit_log calls) | Rule triggers |
| `user_id` | request (default anonymous) | Abuse clustering |
| `model` | LLM backend | Model drift |
| `backend` / `backend_host` | LLM client | Exfil destination / model source |
| `prompt_hash` | SHA-256 prefix | Dedup / hunt |
| `prompt_redacted` | secrets stripped | Keyword / regex hunts |
| `response_redacted` | secrets stripped | Output injection |
| `latency_ms` | LLM round-trip | DoS / exfil volume |
| `http_status` | backend HTTP status | Error rules |
| `token_prompt` / `token_completion` / `token_total` | backend usage | Cost / DoS |
| `request_id` | backend header | Backend correlation |
| `correlation_id` | `X-Correlation-ID` header / contextvar | **Cross-service timeline join key** |
| `session_id` | `X-Session-ID` header / contextvar | **Session join key** |
| `tool_name` | tool call | MCP / sink abuse |
| `is_error` | backend result | Error rules |
| `extra` | per-service dict | Service-specific signal (e.g. `system_override`) |

## Join keys (the three that matter)

| Key | Propagated via | Use |
|-----|----------------|-----|
| `correlation_id` | `X-Correlation-ID` header → `ForensicsMiddleware` → contextvar | Cross-service timeline (chatbot → mcp → rag) |
| `session_id` | `X-Session-ID` header / explicit arg | Within-session abuse patterns |
| `prompt_hash` | SHA-256 of raw prompt | Dedup, repeated-payload detection |

## Review cadence

1. **After each exercise** — tail last 20 lines:
   ```powershell
   Get-Content artifacts\logs\prompt-audit.jsonl -Tail 20
   ```
2. **End of phase** — export slice to `phases/pX/artifacts/telemetry-sample.jsonl`
3. **P12** — ship JSONL to Loki (`--profile observability`) or Elastic on main CADRE

## Quick queries (audit-query.ps1)

```powershell
.\scripts\audit-query.ps1 -Event tool_call -Service darkai-mcp
.\scripts\audit-query.ps1 -IsError $true
.\scripts\audit-query.ps1 -PromptHash 8fc6baba79a0d60b
```

## Redaction rules (implemented in `apps/shared/darkai_common/audit.py`)

Applied to both `prompt_redacted` and `response_redacted` before write:
- OpenAI-style `sk-…` keys
- `api_key=`, `password=`, `secret=`, `token=` patterns
- `Bearer …` headers
- CADRE lab SIDs (`S-1-5-21-…`)
- NTLM hashes (32-hex)
- Lab IPs `192.168.77.x` / `78.x` / `79.x`

## Praxis alignment

```powershell
docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif
```

Compare SARIF delta after offensive exercises; file gaps in `docs/detection-gap-report.md`.

## Forensics UI

```powershell
.\scripts\start-triage.ps1
python tools\forensics\generate_synthetic_audit.py
```

See `docs/D0-forensics-exercises.md` (P13).
