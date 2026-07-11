# P0.1 — Framework triangle (stub)

**Sources (cite only):**

- MITRE ATLAS matrix and techniques
- OWASP LLM Top 10 (2025), Google SAIF, and NIST AI 600-1

## MITRE ATLAS

Primary offensive taxonomy for DarkAI phase tags.

## OWASP LLM Top 10 (2025)

Mapped via `praxis scan standard owasp-llm` on lab repos.

## Google SAIF / NIST AI 600-1

Defensive design references; Praxis standards modules.

## Praxis check (when darkai-ops is healthy)

```bash
docker exec darkai-ops praxis scan standard mitre-atlas .
```

Record `standardsSummary` in `artifacts/` after first run.

