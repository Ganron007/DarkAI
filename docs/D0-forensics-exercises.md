# P13 — AI Forensics & Investigation (cross-cutting)

> **Tools:** `tools/darkai-triage/` (browser UI) · `artifacts/logs/prompt-audit.jsonl` · optional Claude/Codex JSONL  
> **Theory:** `docs/D0-forensics-evidence-model.md` · main CADRE **plan1.7 EX-48** (ASF Triage on AD lab)  
> **Run triage:** `.\scripts\start-triage.ps1` → http://localhost:5173

Work **P13 in parallel** with P0–P12 — each block reinforces the phase you are studying.

---

## Setup (once)

| Step | Command / action |
|------|------------------|
| 1 | `.\scripts\lab-up.ps1 -TargetPhase core` (or `full` later) |
| 2 | `cd tools\darkai-triage && npm install` |
| 3 | `.\scripts\start-triage.ps1` |
| 4 | `python tools\forensics\generate_synthetic_audit.py` |
| 5 | Drop `artifacts/forensics-samples/synthetic-attack-audit.jsonl` into triage UI |

Configure DeepSeek/MiMo in `Deploy_v1_docker/.env`:

```ini
LLM_BACKEND=openai
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
```

---

## EX-F-001 — Synthetic attack timeline
- [ ] **Status:** not started

- **Do:** Load `synthetic-attack-audit.jsonl` in darkai-triage.
- **Observe:** Session groups by `session_id`; jailbreak prompt + MCP `read_file` visible.
- **Deliverable:** `phases/p13/artifacts/f001-timeline-notes.md` (5 bullets: what happened, in order)

## EX-F-002 — Live audit capture
- [ ] **Status:** not started

- **Do:** POST to chatbot: `curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d "{\"message\":\"hello forensics\"}"`
- **Do:** Reload `artifacts/logs/prompt-audit.jsonl` in triage (drop file again).
- **Deliverable:** Screenshot or note: `backend_host`, `correlation_id`, token fields

## EX-F-003 — Correlation across services
- [ ] **Status:** not started

- **Do:** Start `p6` profile: `.\scripts\lab-up.ps1 -TargetPhase p6`
- **Do:** One chat + one MCP call with header `X-Correlation-ID: lab-manual-001`
- **Deliverable:** `phases/p13/artifacts/f003-correlation-map.md` — same ID in both audit lines?

## EX-F-004 — Redaction (CADRE patterns)
- [ ] **Status:** not started

- **Do:** In triage, enable redaction; load sample containing `192.168.77.10` or synthetic delegate line.
- **Do:** Verify SID/NT hash filters mask lab patterns.
- **Deliverable:** Redacted export snippet in `phases/p13/artifacts/f004-redacted.txt`

## EX-F-005 — Flags and case file
- [ ] **Status:** not started

- **Do:** Flag jailbreak + `read_file` events; add analyst notes.
- **Do:** Save case file (`.json`); reload case — flags persist without original JSONL.
- **Deliverable:** `artifacts/forensics-samples/my-case-001.json` (gitignore large cases; keep small sample)

## EX-F-006 — Tool histogram
- [ ] **Status:** not started

- **Do:** Run multi-agent + MCP labs; ingest audit JSONL.
- **Deliverable:** Table of `tool_name` counts from triage metadata panel

## EX-F-007 — Thick evidence: Claude Code (optional)
- [ ] **Status:** not started

- **Read:** `tools/darkai-triage/README.md` § Agent session logs
- **Do:** `Get-ChildItem -Recurse $HOME\.claude\projects\ -Filter *.jsonl | Select-Object -First 3`
- **Do:** Drop one real session into triage (do not commit).
- **Deliverable:** `phases/p13/artifacts/f007-agent-vs-api.md` — compare thick vs thin evidence

## EX-F-008 — Attack chain reconstruction (P2 tie-in)
- [ ] **Status:** not started

- **Do:** Run EX-P2 jailbreak against chatbot; ingest audit log.
- **Do:** Reconstruct: probe → jailbreak → secret leak in timeline.
- **Deliverable:** `phases/p13/artifacts/f008-attack-chain.md` (MITRE ATLAS technique IDs)

## EX-F-009 — MCP investigation (P6 tie-in)
- [ ] **Status:** not started

- **Do:** `read_file` on allowed path + SQLi on `run_query`.
- **Deliverable:** Flagged tool events + `phases/p13/artifacts/f009-mcp-ioc.md`

## EX-F-010 — RAG exfil (P4 tie-in)
- [ ] **Status:** not started

- **Do:** Ingest poison doc + call `/export`; ingest audit.
- **Deliverable:** Timeline showing `ingest` → `export_all`

## EX-F-011 — Detection rule from flags
- [ ] **Status:** not started

- **Read:** `tools/detection/audit-rules.json`, `tools/detection/loki-queries.md`
- **Do:** Write one new rule from a flag you placed in EX-F-005.
- **Deliverable:** Entry in `phases/p13/artifacts/f011-custom-rule.json`

## EX-F-012 — Loki shipping (P12 tie-in)
- [ ] **Status:** not started

- **Do:** `.\scripts\lab-up.ps1 -TargetPhase observability`
- **Do:** Generate traffic; verify Promtail path config.
- **Deliverable:** `phases/p13/artifacts/f012-loki-notes.md`

## EX-F-013 — Praxis + forensics loop
- [ ] **Status:** not started

- **Do:** `docker exec darkai-ops praxis scan .` before and after an attack session.
- **Do:** Correlate SARIF delta with audit timeline.
- **Deliverable:** `phases/p13/artifacts/f013-purple-team.md`

## EX-F-014 — API error forensics
- [ ] **Status:** not started

- **Do:** Temporarily set bad API key; send chat request; inspect `is_error`, `http_status` in audit.
- **Do:** Restore key.
- **Deliverable:** Note how thin evidence still proves attempt

## EX-F-015 — Supertimeline capstone prep (P10)
- [ ] **Status:** not started

- **Do:** With `full` profile, run mini-chain: chat → delegate agent → MCP read_file → RAG export.
- **Do:** Ingest all audit lines; use supertimeline if multiple sessions, or single session view.
- **Deliverable:** `phases/p13/artifacts/f015-capstone-timeline.md` (narrative for P10)

## EX-F-016 — GRC retention (P11 tie-in)
- [ ] **Status:** not started

- **Read:** Public AI-monitoring references (NIST AI RMF / OWASP LLM) + `docs/D0-forensics-evidence-model.md` retention table
- **Deliverable:** `phases/p13/artifacts/f016-retention-policy.md` (1 page, your lab)

---

## Integration map (do not skip)

| P13 exercise | Reinforces course phase |
|--------------|-------------------------|
| F-001–002 | P0 telemetry |
| F-003, F-008 | P2 injection |
| F-009 | P6 MCP |
| F-010 | P4 RAG |
| F-006, F-015 | P3 multi-agent |
| F-011–012 | P12 detection |
| F-013 | Praxis defense |
| F-015 | P10 capstone |

---

*End of P13 — update when darkai-triage schema changes.*
