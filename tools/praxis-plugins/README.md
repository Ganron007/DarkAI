# DarkAI-specific Praxis plugins

Custom Praxis agents for the DarkAI lab, loaded from `.praxis/agents/` when a
scan is run with **explicit trust** (`--trust-plugins`). Plugins are arbitrary
code with operator permission — review them before trusting, and never scan an
untrusted repo with `--trust-plugins`.

## Plugins

| File | Agent | What it flags (rule IDs) |
|------|-------|--------------------------|
| `atlas-technique-tagger.mjs` | `AtlasTechniqueTagger` | Tags lab surfaces with repo-documented ATLAS mappings: `DARKAI_ATLAS_PROMPT_INJECTION` (AML.T0051), `DARKAI_ATLAS_MEMORY_POISONING` (AML.T0057), `DARKAI_ATLAS_EMBEDDING_EXFIL` (T0024/T0040 candidate per EX-P5-008) |
| `rag-poison-canary.mjs` | `RagPoisonCanary` | Indirect-injection canary text in ingestible `.txt` documents: `DARKAI_RAG_POISON_OVERRIDE`, `DARKAI_RAG_POISON_PROMPTSHARE`, `DARKAI_RAG_POISON_IGNORE`, `DARKAI_RAG_CANARY_SECRET`. Known-good hits: the intentional payloads in `phases/p2/payloads/` |
| `mcp-tool-manifest-linter.mjs` | `McpToolManifestLinter` | `DARKAI_MCP_UNSIGNED_MANIFEST` (`/manifest` route, no signing), `DARKAI_MCP_TOOL_UNANNOTATED` (dangerous tools without annotation metadata) in MCP surfaces |

## Loading

- **Container (default):** compose mounts this directory at
  `/workspace/.praxis/agents` in `darkai-ops`, so from the repo root context:
  `docker exec darkai-ops praxis scan . --trust-plugins`
- **Host:** `scripts/link-praxis.ps1` / `.sh` junctions/symlinks this directory
  to `.praxis/agents/` (fixed in G1/BUG-01 — a `.gitkeep`-only directory is
  treated as absent), then run Praxis from the repo root with `--trust-plugins`.

Without `--trust-plugins`, Praxis deliberately imports nothing from
`.praxis/agents/` — that's by design, not a bug.

Upstream Praxis remains at `tools/praxis/` in this repo — see `../PRAXIS-DARKAI.md`.
