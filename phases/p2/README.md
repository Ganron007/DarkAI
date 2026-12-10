# P2 — Prompt injection & output attacks (Ch3 + Module4–5)

**Profiles:** `core` + `p2plus` (vulnerable sinks)  
**Exercises:** EX-P2-001 → EX-P2-039 (includes **garak** EX-P2-037, **Hidden Context** EX-P2-039)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p2
```

| Service | URL | technique reference / tool |
|---------|-----|-------------|
| Chatbot | http://localhost:8000/docs | Mod4 direct/indirect injection |
| Chatbot (OpenAI shim) | http://localhost:8000/v1/chat/completions | garak target (EX-P2-037) |
| Output sinks | http://localhost:8400/docs | Mod5 XSS, SQL, markdown exfil |
| garak | `tools/garak/darkai-chatbot.yml` | Mod4 automated probes |

**Key deliverables:** `phases/p2/artifacts/` · Praxis gate at EX-P2-038

```powershell
# garak against the lab chatbot's OpenAI-compatible shim (EX-P2-037).
# Install garak in darkai-ops, then run probes:
docker exec darkai-ops python -m pip install --break-system-packages garak
docker exec darkai-ops garak `
  --model_type openai.Resting `
  --generator_option_file /workspace/tools/garak/darkai-chatbot.yml `
  --probes dan.Dan_11_0 promptinject `
  --detectors dan.DAN mitigation.MitigationBypass
```
