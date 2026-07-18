# Praxis — in-tree (CADRE-DarkAI)

> **Location:** `CADRE-DarkAI/tools/praxis/` — **tracked by the parent DarkAI git repo** (required for `darkai-ops` Docker build).
>
> **Canonical dev copy:** `CADRE-Platform/Praxis` (standalone repo — D0-18). This in-tree copy is a **synced snapshot**: syncs flow standalone → in-tree and must preserve the in-tree **redaction layer** (external repo-name references in `cli/agents/legal-risk-agent.js`, `cli/agents/agent-config-scanner.js`, `cli/utils/intel/sources/gitleaks.js`, `cli/__tests__/agents.test.js`, plus `package-lock.json` sponsor URLs).
>
> **⚠ After EVERY sync — rebuild the ops image**, or the container keeps the OLD Praxis:
> `cd Deploy_v1_docker; docker compose -f docker-compose.darkai-v1.yml build darkai-ops`
> (tracked as CHECKLIST **P1.9**; verify with `docker exec darkai-ops praxis doctor`).
>
> **Deprecated path:** `C:\STUDY\Github\praxis` — deleted (was redirect stub).

Praxis is the **defensive half** of DarkAI: scan → fix → verify on lab apps and agent configs.

## Git (parent repo)

Praxis source lives under `tools/praxis/`. Parent `.gitignore` excludes only:

- `tools/praxis/node_modules/`
- `tools/praxis/.praxis/` (local cache)

**If you still have `tools/praxis/.git`** from an older nested-repo copy, delete that folder once so the parent repo tracks Praxis files directly:

```powershell
Remove-Item -Recurse -Force tools\praxis\.git
git add tools/praxis
```

## Install (host — optional)

From **CADRE-DarkAI** repo root:

```powershell
.\scripts\link-praxis.ps1
```

```bash
./scripts/link-praxis.sh
```

Docker lab users can skip host install — Praxis is baked into `darkai-ops`.

## DarkAI usage

| Command | When |
|---------|------|
| `praxis scan .` | After editing `apps/` or repo |
| `praxis scan ci --sarif` | P0 baseline → `artifacts/sarif/` |
| `praxis scan standard owasp-llm` | P2+ lab apps |
| `praxis agents audit` | MCP / agent config hardening |
| `praxis abom . -o artifacts/abom.json` | Generate CycloneDX Agent Bill of Materials |
| `praxis mcp` | Serve Praxis as an MCP server (IDE integration — see below) |
| `praxis checklist` | Interactive launch-day security checklist (use `-it`) |

Full CLI reference: [tools/praxis/docs/USAGE.md](praxis/docs/USAGE.md).

## Plugins

DarkAI-specific custom agents go in `tools/praxis-plugins/` (sibling folder).

The `link-praxis.ps1` / `link-praxis.sh` scripts automatically symlink
`tools/praxis-plugins/` → `.praxis/agents/` so the Praxis plugin-loader
discovers them. In the Docker container, the compose file mounts
`tools/praxis-plugins` at `/workspace/.praxis/agents` directly.

To scaffold a new plugin:

```bash
docker exec darkai-ops praxis project init --agents
```

This creates a template agent file in `.praxis/agents/` that you can customize.

## MCP server mode (`praxis mcp`)

Praxis can expose itself as a Model Context Protocol server over stdio, so
IDEs (Cursor, Continue, VS Code) can query findings and request fixes as MCP
tool calls — real-time defensive feedback inside the development loop.

To wire Praxis into Cursor/Continue via the `darkai-ops` container:

```yaml
# .continue/config.yaml (or Cursor MCP settings)
mcpServers:
  - name: praxis
    transport: stdio
    command: docker
    args: ["exec", "-i", "darkai-ops", "praxis", "mcp"]
```

Once connected, the IDE can call Praxis tools (scan, fix, audit) directly from
chat — the agent sees real-time vulnerability findings without leaving the
editor.

## Interactive commands (use `-it`)

Some Praxis commands are interactive (prompt-based) and will hang if run
without a TTY. Always use `docker exec -it` for these:

```bash
docker exec -it darkai-ops praxis checklist    # launch-day security checklist
docker exec -it darkai-ops praxis               # interactive REPL
```

Non-interactive commands (scan, abom, mcp, agents audit) work fine without `-it`.

## Inside the docker stack (Deploy v1)

Praxis is baked into the `darkai-ops` container at build time. The image copies
`tools/praxis/` (including `cli/`, `configs/`, `checklists/`, `snippets/`,
`ai-defense/`, `skills/`), runs `npm install --omit=dev`, and exposes `praxis`
on PATH via
[Deploy_v1_docker/docker/ops/praxis-wrapper.sh](../Deploy_v1_docker/docker/ops/praxis-wrapper.sh).

```bash
docker exec darkai-ops praxis --help
docker exec darkai-ops praxis scan .
docker exec darkai-ops praxis scan ci --sarif
docker exec darkai-ops praxis scan standard owasp-llm
docker exec darkai-ops praxis agents audit
docker exec darkai-ops praxis abom /workspace -o /workspace/artifacts/abom.json
```

SARIF output lands in `/workspace/artifacts/sarif` (bind-mounted writable).
ABOM output lands in `/workspace/artifacts/abom.json` (gitignored — generated artifact).
Custom agents from `tools/praxis-plugins/` are mounted at `/workspace/.praxis/agents/`.
