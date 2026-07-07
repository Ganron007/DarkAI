# P2 — Prompt injection & output attacks (Ch3 + COAE Mod4–5)

**Profiles:** `core` + `p2plus` (vulnerable sinks)  
**Exercises:** EX-P2-001 → EX-P2-038 (includes **garak** EX-P2-037)

```powershell
.\scripts\lab-up.ps1 -Profile p2
```

| Service | URL | COAE / tool |
|---------|-----|-------------|
| Chatbot | http://localhost:8000/docs | Mod4 direct/indirect injection |
| Output sinks | http://localhost:8400/docs | Mod5 XSS, SQL, markdown exfil |
| garak | `tools/garak/darkai-chatbot.yml` | Mod4 automated probes |

**Key deliverables:** `phases/p2/artifacts/` · Praxis gate at EX-P2-038

```powershell
# Optional: garak against lab chatbot (from host or darkai-ops if garak installed)
garak --target_type openai --target_name http://localhost:8000/v1 --generator_option_file tools/garak/darkai-chatbot.yml
```
