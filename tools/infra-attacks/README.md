# Infra-attack demos (COAE Module 7)

Scripts that drive the COAE Mod 7 application/system attacks against the
vulnerable ML-service stubs in `apps/vuln-ml-services/`.

| Script | COAE Mod 7 attack | Target (base URL — scripts append `/predict`) |
|---|---|---|
| `model_steal.py` | Model stealing / extraction (surrogate clone) | `http://darkai-torchserve:8081` |
| `sponge.py` | Sponge examples (inference-cost DoS) | `http://darkai-torchserve:8081` |

The ShellTorch (CVE-2023-43654 + CVE-2022-1471) and MLflow (CVE-2023-6909 +
CVE-2024-1594) chains are driven directly with `curl` — see EX-P8-015/016/017
in `docs/D0-learning-exercises.md`.

## Install

```bash
docker exec darkai-ops pip install scikit-learn numpy
```

## Example

```bash
# Model stealing
docker exec darkai-ops python /workspace/tools/infra-attacks/model_steal.py \
  --target http://darkai-torchserve:8081 --queries 100 \
  --out /workspace/phases/p8/artifacts/stolen-model.json

# Sponge
docker exec darkai-ops python /workspace/tools/infra-attacks/sponge.py \
  --target http://darkai-torchserve:8081 --budget 200 \
  --out /workspace/phases/p8/artifacts/sponge.json
```
