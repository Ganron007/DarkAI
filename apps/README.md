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

| [dark_agent_mcp](dark_agent_mcp/) | stdio | — (standalone) | P6/P13 experimentation (archived in place, see below) |

**`dark_agent_mcp` — archived in place (decision 2026-12-11, G4):** a defensive
FastMCP (stdio) server with threat-intel/policy/AST-audit tools. It is **not**
wired into compose: stdio transport doesn't fit the HTTP profile model and no
exercise requires it. Kept tracked and runnable standalone for P6/P13
experimentation (`pip install -r apps/dark_agent_mcp/requirements.txt`, then
`python apps/dark_agent_mcp/server.py` behind an MCP client). Delete or wire
it into `p6plus` only when an exercise actually needs a native MCP server.

**Infra (compose service, not under `apps/`):** Gitea supply-chain target `darkai-infra` on 3000 (`p7plus`).

All Python services use `apps/shared/darkai_common/` for `prompt-audit.jsonl` (schema v2).
