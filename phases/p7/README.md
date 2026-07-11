# P7 — Supply chain (Ch8 + COAE Mod6 stego)

**Profile:** `p7plus`  
**Exercises:** EX-P7-001 → EX-P7-015 (includes **tensor stego** EX-P7-015)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p7
```

| Service | Path | Technique |
|---------|------|-----------|
| Gitea | http://localhost:3000 | Model/repo supply chain |
| Models | `artifacts/models/` | Pickle scanner lab |
| Tensor stego | `tools/data-attacks/tensor_stego.py` | COAE Mod6 LSB hide/recover |

```powershell
.\scripts\seed-models.ps1
docker exec darkai-ops praxis scan .
docker exec darkai-ops python /workspace/tools/data-attacks/tensor_stego.py --help
```

Deliverables: `phases/p7/artifacts/`
