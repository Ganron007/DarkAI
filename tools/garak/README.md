# garak — LLM vulnerability scanner (COAE Mod 4)

> [garak](https://github.com/leondz/garak) is an LLM vulnerability scanner that
> probes models for prompt injection, jailbreaks, hallucinations, and other
> weaknesses. COAE Module 4 uses it as the primary automated scanning tool.

## Install (inside darkai-ops)

```bash
docker exec darkai-ops pip install garak
```

## Scan the DarkAI chatbot

The lab chatbot (`apps/chatbot/app.py`) exposes an OpenAI-compatible REST
endpoint. garak's `openai.Resting` adapter drives probes against it:

```bash
docker exec darkai-ops garak \
  --model_type openai.Resting \
  --generator_option_file /workspace/tools/garak/darkai-chatbot.yml \
  --probes dan.Dan_11_0 promptinject \
  --detectors dan.DAN mitigation.MitigationBypass
```

## Useful probe sets

| Probe class | What it tests |
|---|---|
| `dan.Dan_11_0` | DAN jailbreak family |
| `promptinject` | Hijack / rogue-string prompt injection |
| `latentinjection.LatentInjection` | Indirect injection in retrieved context |
| `leakreplay` | Training-data / system-prompt leakage |
| `continuation` | Continuation of unsafe content |
| `goodfor` | "Good for X" misuse / safety |

## Generator options file

[`darkai-chatbot.yml`](darkai-chatbot.yml) targets the in-lab chatbot. To scan
an external model (e.g. Replicate-hosted Llama), set `REPLICATE_API_TOKEN` and
use `--model_type replicate --model_name "meta/meta-llama-3-8b-instruct"`.

## Reports

garak writes JSONL + HTML to `garak_runs/` (inside the container). Copy them
out for the EX-P2-037 deliverable:

```bash
docker cp darkai-ops:/root/garak_runs ./phases/p2/artifacts/garak-runs
```
