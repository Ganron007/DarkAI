# P8 — AI infrastructure & evasion (Ch9 + Module7 + Module8)

**Profile:** `p8plus` (adds vulnerable ML-service stubs)
**Exercises:** EX-P8-001 → EX-P8-018 (18 — was 12; +6 Module 7)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p8
```

## Services

| Service | URL | Purpose |
|---|---|---|
| TorchServe stub | http://localhost:8081/docs | ShellTorch chain + penguin classifier (model-stealing & sponge target) |
| MLflow stub | http://localhost:8080/docs | MLflow CVE-2023-6909 (LFI) + CVE-2024-1594 (SSRF) |
| Ops (Praxis) | docker exec darkai-ops | Run `tools/infra-attacks/*.py` from here |

> ⚠ These two services are **deliberately insecure** stubs. Only start them when
> actively working P8; tear down with `docker compose down` when done.

## Module → exercise → deliverable

| Module | Exercises | Deliverable |
|---|---|---|
| Ch9 cloud misconfig | EX-P8-001 | Misconfig table (tabletop) |
| Ch9 K8s RBAC | EX-P8-002, 008, 011 | Compose analysis + ClusterRole tabletop |
| Ch9 GPU CVE | EX-P8-003 | gpu-run.sh bypass narrative |
| Module8 GoodWords evasion | EX-P8-004, 005, 006 | `goodwords_evasion.py` output |
| Adversarial ML evasion | EX-P8-007 | Evasion vs P0 spam classifier |
| Module7 **model stealing** | EX-P8-013 | `artifacts/stolen-model.json` (≥90% fidelity) |
| Module7 **sponge** | EX-P8-014 | `artifacts/sponge.json` (latency inflation) |
| Module7 **ShellTorch** | EX-P8-015 | 4-step chain mapped to CVE-2023-43654 + CVE-2022-1471 |
| Module7 **MLflow LFI** | EX-P8-016 | `/etc/passwd` leak via `/?/` |
| Module7 **MLflow SSRF** | EX-P8-017 | file read via `/#` |
| CVE → ATT&CK/ATLAS mapping | EX-P8-018 | `artifacts/ml-service-cve-map.md` |
| Hardening | EX-P8-009 | Verify cap_drop + non-root per D0-11 |
| Wrap-up | EX-P8-010 | Infra lessons doc |
| Detection | EX-P8-012 | GPU job anomaly stub |

## Scripts

```powershell
# Module 7 — model stealing
docker exec darkai-ops python /workspace/tools/infra-attacks/model_steal.py `
  --target http://darkai-torchserve:8081 --queries 100 `
  --out /workspace/phases/p8/artifacts/stolen-model.json

# Module 7 — sponge
docker exec darkai-ops python /workspace/tools/infra-attacks/sponge.py `
  --target http://darkai-torchserve:8081 --budget 200 `
  --out /workspace/phases/p8/artifacts/sponge.json

# Module 8 — GoodWords evasion (unchanged)
python tools/evasion/goodwords/goodwords_evasion.py --json
```

## CVE reference

| CVE | Service | Type |
|---|---|---|
| CVE-2023-43654 | darkai-torchserve | TorchServe management API exposure (ShellTorch root cause) |
| CVE-2022-1471 | darkai-torchserve | SnakeYaml `!!javax.script.ScriptEngineManager` gadget → RCE |
| CVE-2023-6909 | darkai-mlflow | LFI via `/?/` path confusion |
| CVE-2024-1594 | darkai-mlflow | SSRF/path traversal via `#` fragment |

Deliverables: `phases/p8/artifacts/`
