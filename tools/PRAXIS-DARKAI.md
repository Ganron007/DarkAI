# Praxis — in-tree (CADRE-DarkAI)

> **Location:** `CADRE-DarkAI/tools/praxis/` — **tracked by the parent DarkAI git repo** (required for `darkai-ops` Docker build).
>
> **Canonical dev copy:** `CADRE-Platform/Praxis` (standalone repo — D0-18). This in-tree copy is a **synced snapshot**: syncs flow standalone → in-tree and must preserve the in-tree **redaction layer** (external repo-name references in `cli/agents/legal-risk-agent.js`, `cli/agents/agent-config-scanner.js`, `cli/utils/intel/sources/gitleaks.js`, `cli/__tests__/agents.test.js`, plus `package-lock.json` sponsor URLs).
>
> **⚠ After EVERY sync — rebuild the ops image**, or the container keeps the OLD Praxis:
> `cd Deploy_v1_docker; docker compose -f docker-compose.darkai-v1.yml build darkai-ops`
> (tracked as P1.9 in the maintainer checklist; verify with `docker exec darkai-ops praxis project doctor`).
>
> **⚠ Praxis evolves fast** — the in-tree snapshot drifts from the standalone as the standalone gains commits. Full re-sync procedure below (§ Sync procedure). **Last sync: 2026-12-26** from standalone HEAD `6694085` — **v3.0.0 (`praxis-sec`) Final GA, 28 agents, 967 tests (966 pass, 1 skipped)** (32 test files; v3.0.0 breaking changes: **Node.js ≥24.15.0 required** — ops Dockerfile bumped `node:20` → `node:24-bookworm-slim`; strict `.env` allowlist; safe dependency auditing; safe-exec/hardened git; authenticated undo ledger; strict provider transport; commander 15 strictness; `acorn-typescript` → `@sveltejs/acorn-typescript`). Standalone gate and in-tree both **966 pass / 0 fail** (1 skipped). Redaction layer re-applied (same 4 files / 29 sponsor URLs → generic; `agents.test.js` needed none). Snapshot divergences (DES-06) maintained: `scripts/` included in the sync copy set; release-only npm scripts stripped, `test:determinism` kept. DarkAI plugins `.mjs` still load under v3 (all 8 `DARKAI_*` rules fired in `scan full --trust-plugins`). Ops rebuilt on Node 24 + doctor all-pass on v3.0.0 (28 agents); baseline SARIF `p0-baseline-20261226.sarif` (721 findings, score 11/F expected). **Ops Dockerfile also gained `git config --system --add safe.directory /workspace`** — v3 fails scans closed when `GitHistoryScanner` cannot run git; the host bind mount is a different uid (dubious ownership), which v2 had silently tolerated.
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
| `praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif` | P0 baseline → `artifacts/sarif/` (note: `--sarif` requires a file argument) |
| `praxis scan standard owasp-llm` | P2+ lab apps |
| `praxis agents audit` | MCP / agent config hardening |
| `praxis abom . -o artifacts/abom.json` | Generate CycloneDX Agent Bill of Materials |
| `praxis mcp` | Serve Praxis as an MCP server (IDE integration — see below) |
| `praxis checklist` | Interactive launch-day security checklist (use `-it`) |
| `praxis project doctor` | Environment diagnostics (note: `doctor` is a **subcommand of `project`**) |
| `praxis web` | Local web UI for scans (opt-in — see § Praxis web UI below) |

Full CLI reference: [tools/praxis/docs/USAGE.md](praxis/docs/USAGE.md).

## Plugins

DarkAI-specific custom agents go in `tools/praxis-plugins/` (sibling folder).
Shipped (P1.8, 2026-12-11): `AtlasTechniqueTagger`, `RagPoisonCanary`,
`McpToolManifestLinter` — see `tools/praxis-plugins/README.md` for rule IDs.

The `link-praxis.ps1` / `link-praxis.sh` scripts automatically symlink
`tools/praxis-plugins/` → `.praxis/agents/` so the Praxis plugin-loader
discovers them. In the Docker container, the compose file mounts
`tools/praxis-plugins` at `/workspace/.praxis/agents` directly.

Plugins are arbitrary code and load **only** with explicit trust:
`praxis scan full . --trust-plugins`. A normal scan (including the CI
net-new gate) never imports them. Review plugin code before trusting it.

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
docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif
docker exec darkai-ops praxis scan standard owasp-llm
docker exec darkai-ops praxis agents audit
docker exec darkai-ops praxis abom /workspace -o /workspace/artifacts/abom.json
docker exec darkai-ops praxis project doctor
```

SARIF output lands in `/workspace/artifacts/sarif` (bind-mounted writable).
ABOM output lands in `/workspace/artifacts/abom.json` (gitignored — generated artifact).
Custom agents from `tools/praxis-plugins/` are mounted at `/workspace/.praxis/agents/`.

## Praxis web UI (opt-in, off by default)

`praxis web` serves the Security Studio UI — run scans from the browser with
live per-agent progress, a scan-projects registry, score trends, and the
Remediation Ledger. **As started below it is read-only:** our command does not pass `--enable-fix`, so the UI cannot apply fixes (use `praxis fix` in the CLI). Upstream v2 adds opt-in loopback-only fix approval via `--enable-fix` (nonce-gated, refused on non-loopback binds) — not enabled here. Complements `tools/darkai-triage` (attack
telemetry) with the defensive side (scan results).

```powershell
# 1. Token is already in Deploy_v1_docker\.env (PRAXIS_WEB_TOKEN, gitignored).
#    Generate a fresh one per machine if needed:
#    python -c "import secrets; print(secrets.token_hex(16))"
# 2. Start the server inside ops (port 7317 is published by compose):
docker exec -d darkai-ops bash -lc 'praxis web --host 0.0.0.0 --port 7317 --allow-remote --token "$PRAXIS_WEB_TOKEN"'
# 3. Open http://localhost:7317 — sign in with the Bearer token
#    (Authorization: Bearer <token>). Unauthenticated requests get 401.
```

Posture notes (upstream threat model: `tools/praxis/docs/design/WEB-UI.md`):

- Loopback-only unless `--allow-remote` **and** a ≥16-char token are both
  given — the server refuses to start otherwise. Our compose publishes the
  port but the bind policy still holds.
- Mutating API calls additionally need the `x-praxis-client: praxis-web`
  anti-CSRF header. Same posture as Jupyter (`JUPYTER_TOKEN` in `.env`).
- Verified 2026-10-08: project register → UI-driven scan 25/25 agents →
  report (score 28, 564 findings) — all from the host browser/API.

## Sync procedure (standalone → in-tree) — the P1.9 runbook

Run whenever standalone Praxis has evolved and you want the lab to use it.
**Record the standalone HEAD sha at the end of each sync** so the next sync
knows where it left off.

### 0. Measure drift

```powershell
git -C ..\Praxis log --oneline --since="<last-sync-date>"
git -C ..\Praxis status --short     # standalone working tree must be committed (or consciously included)
```

### 1. Gate the source

- Standalone tests green: `cd ..\Praxis; npm test`
- No uncommitted standalone work unless it is meant to ship

### 2. Copy the source set

Copy **from standalone → `tools/praxis/`** (delete-then-copy to avoid orphaned files):

```
ai-defense/  assets/  checklists/  claude-code-plugin/  cli/  configs/
docs/  skills/  snippets/  scripts/  vscode-extension/  .claude/
action.yml  CHANGELOG.md  CLAUDE.md  eslint.config.js  LICENSE
openclaw-skill.json  package.json  package-lock.json  README.md
```

**Exclude** (standalone-only, must NOT enter the lab repo):

```
.cursor/  .github/  archive/  showcase-evidence/  showcase-target/
.env  .env.example  AGENTS.md  praxis-report.html  SHOWCASE-LAB-LOG.md
node_modules/  .praxis/  .git/
```

### 3. Restore the redaction layer

After copying, re-apply the in-tree redactions (external repo-name references
must stay out of this repo). Redacted content lives in the **pre-sync in-tree
copy** — `git show HEAD:tools/praxis/<file>`:

- `cli/agents/legal-risk-agent.js`
- `cli/agents/agent-config-scanner.js`
- `cli/utils/intel/sources/gitleaks.js`
- `cli/__tests__/agents.test.js` (redacted comment blocks — **not currently needed**; standalone release-prep commits removed the references upstream. Re-check each sync)
- `package-lock.json` (sponsor URLs)

Diff each redacted file against the freshly copied one and restore the
redacted strings manually.

### 4. Verify in-tree

```powershell
cd tools\praxis
npm test            # must stay green (all test files, incl. any new ones)
```

### 5. Rebuild + verify the image (CHECKLIST P1.9)

```powershell
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml build darkai-ops
docker compose -f docker-compose.darkai-v1.yml up -d darkai-ops
docker exec darkai-ops praxis project doctor                                  # "All checks passed"
docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif   # SARIF lands
```

### 6. Record

- Update `tools/PRAXIS-DARKAI.md` header: last sync date + standalone HEAD sha + agent count.
- Append one line to your local session log (sync + rebuild + doctor result).
- Update the P1.9 tracker row date (maintainer checklist, local-only).
