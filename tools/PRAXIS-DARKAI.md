# Praxis — in-tree (CADRE-DarkAI)

> **Location:** `CADRE-DarkAI/tools/praxis/` — **nested git** (same pattern as `CADRE/tools/dfir-nexus/`).
>
> **Deprecated path:** `C:\STUDY\Github\praxis` — redirect stub only.

Praxis is the **defensive half** of DarkAI: scan → fix → verify on lab apps and agent configs.

## Install (host or ops01)

From **CADRE-DarkAI** repo root:

```powershell
.\scripts\link-praxis.ps1
```

```bash
./scripts/link-praxis.sh
```

## Git

```bash
cd tools/praxis
git status    # nested repo — not part of parent DarkAI git unless submodule added later
```

## DarkAI usage

| Command | When |
|---------|------|
| `praxis scan .` | After editing `apps/` or repo |
| `praxis scan ci --sarif` | P0 baseline → `artifacts/sarif/` |
| `praxis scan standard owasp-llm` | P2+ lab apps |
| `praxis agents audit` | MCP / agent config hardening |

Full CLI reference: [`docs/USAGE.md`](docs/USAGE.md) (upstream Praxis docs in this tree).

## Plugins

DarkAI-specific agents go in `../praxis-plugins/` (sibling folder).
