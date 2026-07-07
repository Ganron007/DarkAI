# Praxis — in-tree (CADRE-DarkAI)

> **Location:** `CADRE-DarkAI/tools/praxis/` — **tracked by the parent DarkAI git repo** (required for `darkai-ops` Docker build).
>
> **Deprecated path:** `C:\STUDY\Github\praxis` — redirect stub only.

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

Full CLI reference: [`tools/praxis/docs/USAGE.md`](praxis/docs/USAGE.md).

## Plugins

DarkAI-specific agents go in `../praxis-plugins/` (sibling folder).

## Inside the docker stack (Deploy v1)

Praxis is baked into the `darkai-ops` container at build time. The image copies `tools/praxis/`, runs `npm install --omit=dev`, and exposes `praxis` on PATH via
[`Deploy_v1_docker/docker/ops/praxis-wrapper.sh`](../Deploy_v1_docker/docker/ops/praxis-wrapper.sh).

```bash
docker exec darkai-ops praxis --help
docker exec darkai-ops praxis scan .
docker exec darkai-ops praxis scan ci --sarif
docker exec darkai-ops praxis scan standard owasp-llm
docker exec darkai-ops praxis agents audit
```

SARIF output lands in `/workspace/artifacts/sarif` (bind-mounted writable).
