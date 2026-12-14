# Chatbot (P0–P2 core target)

Primary vulnerable LLM surface for prompt injection, jailbreak, and memory-poisoning labs. Runs as **`darkai-llm`** in Docker Compose (`core` profile).

**Endpoints:** `http://localhost:8000/docs` · `GET /health` · `POST /chat`

> **Shell context:** Run compose and script commands from the **CADRE-DarkAI repo root** unless noted otherwise. Paths below are relative to that root.

## Compose

```powershell
# From repo root (C:\...\CADRE-DarkAI\)
.\scripts\lab-up.ps1 -TargetPhase core
```

```powershell
# Or from repo root without lab-up.ps1:
docker compose -f Deploy_v1_docker/docker-compose.darkai-v1.yml up -d darkai-llm
```

## LLM backends (`LLM_BACKEND` in `Deploy_v1_docker/.env`)

| Value | Use |
|-------|-----|
| `stub` | Default — no API key; safe offline demos |
| `openai` | OpenAI-compatible API (DeepSeek, MiMo, OpenAI) via `OPENAI_BASE_URL` |
| `ollama` | Local model — `.\scripts\lab-up.ps1 -TargetPhase ollama` from repo root |

## API notes

- **`POST /chat`** — `message`, optional `session_id`, optional `system_override` (misconfig lab for P2 / EX-P2-002+).
- **`POST /v1/chat/completions`** — OpenAI-compatible shim (EX-P2-037 garak). Accepts `{messages, model, stream, temperature}`; runs through the same complete+audit path as `/chat` (single-turn bare prompt, multi-turn flattened to a role transcript; `stream: true` returns one SSE delta chunk + `[DONE]` since backends complete non-streaming) and returns an OpenAI-shaped response. Lets garak's `openai.Resting` adapter drive probes without a separate backend.
- **`GET /v1/models`** — minimal model list for OpenAI-SDK / garak enumeration.
- **`GET /sessions`** / **`GET /sessions/{id}`** — session enumeration + dump (memory attacks; audited as `session_dump`).
- **Audit** — every completion writes schema v2 JSONL to `artifacts/logs/prompt-audit.jsonl` (via `AUDIT_LOG_MIRROR`). Shim calls are tagged `extra.via = "openai_shim"`.
- **Forensics** — load that file in `tools/darkai-triage/` (P13).

## Exercises

`docs/D0-learning-exercises.md` — **EX-P0-029** (deploy), **EX-P1-*** (recon), **EX-P2-001–038** (injection, garak, Praxis gate).

## Praxis

```powershell
docker exec darkai-ops praxis scan standard owasp-llm
docker exec darkai-ops praxis scan .
```
