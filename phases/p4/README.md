# P4 — RAG & data attacks (Ch5 + COAE Mod6)

**Profile:** `p4plus`  
**Exercises:** EX-P4-001 → EX-P4-021 (includes poisoning **EX-P4-017–020**)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p4
```

| Service | URL | Technique |
|---------|-----|-----------|
| RAG | http://localhost:8200/docs | Ingest hijack, `/answer` retrieval chain |
| Poison lab | `tools/data-attacks/poison_demo.py` | Label flip, targeted, clean-label, Trojan |

```powershell
docker exec darkai-ops python /workspace/tools/data-attacks/poison_demo.py trojan --help
```

Deliverables: `phases/p4/artifacts/`
