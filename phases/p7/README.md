# P7 — Supply chain (Ch8 + Module6 stego)

**Profile:** `p7plus`  
**Exercises:** EX-P7-001 → EX-P7-016 (includes **tensor stego** EX-P7-015 + **git history scan** EX-P7-016)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p7
```

| Service | Path | Technique |
|---------|------|-----------|
| Gitea | http://localhost:3000 | Model/repo supply chain |
| Models | `artifacts/models/` | Pickle scanner lab |
| Tensor stego | `tools/data-attacks/tensor_stego.py` | Module6 LSB hide/recover |
| Git history scan | `praxis scan . --agent git-history-scanner` | Secret leak classification |

```powershell
.\scripts\seed-models.ps1
docker exec darkai-ops praxis scan .
docker exec darkai-ops python /workspace/tools/data-attacks/tensor_stego.py --help
docker exec darkai-ops praxis scan . --agent git-history-scanner
```

Deliverables: `phases/p7/artifacts/`
