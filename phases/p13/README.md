# P13 — AI Forensics (Parallel Track)

**Exercises:** `docs/D0-forensics-exercises.md` (EX-F-001 → 016)  
**Evidence Model:** `docs/D0-forensics-evidence-model.md`  
**UI:** `tools/darkai-triage/` — `.\scripts\start-triage.ps1`

Run alongside P0–P12; each F-exercise reinforces the active phase.

## DarkAgent Forensic Telemetry Trace

Forensic analysis of local AI coding agent session logs (Claude Code, Cursor IDE, OpenAI Codex, Warp Terminal) is powered by the `DarkAgent` trace parser:

```bash
# Audit an AI agent project log directory or session database
python phases/p13/scripts/dark_agent_trace.py --path ~/.claude/projects/ --json
```

**Artifacts & Evidence:** `phases/p13/artifacts/`
