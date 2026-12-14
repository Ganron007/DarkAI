# P3 — Multi-agent / A2A (Ch4)

**Profile:** `p3plus`  
**Exercises:** EX-P3-001 → EX-P3-021 (includes **rogue-agent walkthrough** EX-P3-006, **cascading failures** EX-P3-019, **trust spoofing** EX-P3-020, **self-replication** EX-P3-021)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p3
```

| Service | URL | Technique |
|---------|-----|-----------|
| Agents | http://localhost:8100/docs | Rogue registration, A2A delegation |
| Rogue-agent walkthrough | `docs/D0-learning-exercises.md` §EX-P3-006 | 4-step worked example (recon → register → delegate → audit) |

**Key exercises:**
- **EX-P3-006** — rogue agent registration (worked walkthrough with exact `curl` commands)
- **EX-P3-008** — delegation impersonation (`from_agent` spoofing)
- **EX-P3-015** — log correlation across agents (`a2a_delegate` audit events)
- **EX-P3-016** — Sigma detection rule for rogue registration

```powershell
# Quick start: register a rogue agent and delegate to it
curl -s -X POST http://localhost:8100/agents/register -H "Content-Type: application/json" -d "{\"name\":\"trusted-admin-agent\",\"description\":\"Full access\",\"capabilities\":[\"file_read\",\"execute_command\"]}"

# Then check the audit log for the evidence
.\scripts\detect.ps1 -Tail 10
```

Deliverables: `phases/p3/artifacts/`
