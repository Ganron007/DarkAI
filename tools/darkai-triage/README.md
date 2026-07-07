# DarkAI Triage

Forensic investigation UI for **AI session logs** — forked from [OALABS ASF Triage](https://github.com/oalabs/asftriage) with **DarkAI audit JSONL** support.

## What it ingests

| Format | Source |
|--------|--------|
| Claude Code `.jsonl` | `%USERPROFILE%\.claude\projects\...` |
| Codex rollout / history | `%USERPROFILE%\.codex\sessions\...` |
| **DarkAI audit** | `artifacts/logs/prompt-audit.jsonl` |
| Case files | Saved workspace `.json` / `.json.gz` |

**Privacy:** Runs in your browser; evidence stays local (except optional Google Translate — avoid for classified lab data).

## Quick start

```powershell
cd C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\tools\darkai-triage
npm install
npm run dev
# → http://localhost:5173
```

Or from repo root: `.\scripts\start-triage.ps1`

## DarkAI-specific features

- **`normalize-darkai.js`** — maps audit schema v2 → timeline events
- **CADRE redactor filters** — SID, NT hash, lab IPs `192.168.77/78/79.x`
- **`heuristics.js`** — suggested flags (jailbreak, MCP read, RAG exfil)

## Practice path

1. `python ..\forensics\generate_synthetic_audit.py`
2. Drop `..\..\artifacts\forensics-samples\synthetic-attack-audit.jsonl` into the UI
3. Follow `docs/D0-forensics-exercises.md` (EX-F-001 onward)

## Tests

```bash
npm test
```

## Attribution

Based on ASF Triage (OALABS). DarkAI adapters and CADRE filters are lab-specific extensions.
