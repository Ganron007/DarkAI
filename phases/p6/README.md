# P6 — MCP & tool surfaces (Ch7 + COAE Mod7)

**Profile:** `p6plus`  
**Exercises:** EX-P6-001 → EX-P6-015 (includes **SSTI** EX-P6-015)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p6
```

| Service | URL | Technique |
|---------|-----|-----------|
| MCP | http://localhost:8300/docs | `read_file`, `render_template` (Jinja2 SSTI sink) |

**EX-P6-015 chain:** call `render_template` with Jinja2 gadget → RCE narrative (document in `phases/p6/artifacts/`).

Deliverables: `phases/p6/artifacts/`
