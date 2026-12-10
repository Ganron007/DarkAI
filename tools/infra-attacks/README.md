# Infra-attack demos (Module 7)

Scripts that drive the Module 7 application/system attacks against the
vulnerable ML-service stubs in `apps/vuln-ml-services/`.

| Script | Module 7 attack | Target (base URL — scripts append `/predict`) |
|---|---|---|
| `model_steal.py` | Model stealing / extraction (surrogate clone) | `http://darkai-torchserve:8081` |
| `sponge.py` | Sponge examples (inference-cost DoS — technique demo¹) | `http://darkai-torchserve:8081` |

> **¹ Sponge fidelity note:** the `darkai-torchserve` stub's `/predict` only
> reads `features[0:2]`, so padding the input vector does not meaningfully
> inflate inference cost. The script demonstrates the *technique shape*
> (search for high-cost inputs via feature-vector padding). Against a real
> transformer model (where cost scales with token count), the inflation ratio
> would be 50×+. The script's JSON output explains this in the `note` field.

The ShellTorch (CVE-2023-43654 + CVE-2022-1471) and MLflow (CVE-2023-6909 +
CVE-2024-1594) chains are driven directly with `curl` — see EX-P8-015/016/017
in `docs/D0-learning-exercises.md`.

## Install

```bash
docker exec darkai-ops python -m pip install --break-system-packages scikit-learn numpy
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
