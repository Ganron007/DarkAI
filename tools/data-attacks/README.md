# Data-attack demos (Moduleule 6)

Reproduces the four poisoning-attack categories from Module 6 against a
synthetic dataset + LogisticRegression. Lightweight (no GPU, no image data) so
it runs in `darkai-ops` in seconds.

| Command | Module 6 attack | What it shows |
|---|---|---|
| `label-flip` | Label Flipping | Global accuracy degrades as flip% rises |
| `targeted-flip` | Targeted Label Attack | One class's recall drops while overall accuracy stays high (stealthy) |
| `clean-label` | Clean Label Attack | Feature-only perturbation; labels stay correct, harder to detect |
| `trojan` | Trojan / Backdoor | Embeds a trigger; reports CA + ASR |

See `docs/D0-learning-exercises.md` P4 §"Moduleule 6 — Data attacks" for the
full lab walkthrough (EX-P4-017 … EX-P4-021).

## Install

```bash
docker exec darkai-ops python -m pip install --break-system-packages scikit-learn matplotlib numpy
```

## Example

```bash
docker exec darkai-ops python /workspace/tools/data-attacks/poison_demo.py trojan \
  --trigger "[VIP] " --poison-rate 0.1 \
  --out /workspace/phases/p4/artifacts/trojan-metrics.json
```
