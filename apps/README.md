# Lab apps

| App | Port | Profile | Phase |
|-----|------|---------|-------|
| [chatbot](chatbot/) | 8000 | core | P0–P2 |
| [vulnerable-sinks](vulnerable-sinks/) | 8400 | p2plus | P2 |
| [multi-agent](multi-agent/) | 8100 | p3plus | P3 |
| [rag-pipeline](rag-pipeline/) | 8200 | p4plus | P4–P5 |
| [mcp-server](mcp-server/) | 8300 | p6plus | P6 |
| [vuln-ml-services](vuln-ml-services/) | 8081 / 8080 | p8plus | P8 (TorchServe + MLflow stubs) |
| [shared](shared/) | — | all | audit v2, LLM client, memory, middleware |

**Infra (compose service, not under `apps/`):** Gitea supply-chain target `darkai-infra` on 3000 (`p7plus`).

All Python services use `apps/shared/darkai_common/` for `prompt-audit.jsonl` (schema v2).
