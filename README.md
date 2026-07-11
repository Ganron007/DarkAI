# CADRE-DarkAI

**Plan 12 — AI Security** · isolated sister lab to main CADRE (parallel to Eva7ion / RevEng).

| | |
|---|---|
| **Mission** | Offensive AI red team (MITRE ATLAS + OWASP LLM Top 10) + defensive loop (**Praxis**) |
| **Runtime (primary)** | Docker Compose on **`172.20.0.0/24`** — see `Deploy_v1_docker/` |
| **Subnet (VM fallback only)** | `192.168.79.0/24` (vmnet4) — deferred; not required for lab work |
| **Status** | **Readiness action plan complete** (2026-07-11) — lab stack shipped (LAB-01–14 + p8plus ML stubs) |
| **Action checklist** | [`CHECKLIST.md`](CHECKLIST.md) |
| **Release readiness** | [`docs/RELEASE-READINESS.md`](docs/RELEASE-READINESS.md) |
| **Plan** | [`docs/D0-plan.md`](docs/D0-plan.md) |
| **Deploy** | [`Deploy_v1_docker/deployv1_plan.md`](Deploy_v1_docker/deployv1_plan.md) |
| **Install (Windows + Docker)** | [`Deploy_v1_docker/INSTALL.md`](Deploy_v1_docker/INSTALL.md) |
| **Session log** | [`SESSION.md`](SESSION.md) |
| **Isolation** | [`Ref/ref_boundary_what_not_to_do.md`](Ref/ref_boundary_what_not_to_do.md) |

## Quick start (Docker — no VMs)

> Notes for public/standalone use:
> - `192.168.77.x` / `192.168.78.x` / `192.168.79.x` values are lab example ranges.
> - References to sister CADRE repos/docs are ecosystem context and can be ignored when running this project standalone.

1. Open [`CHECKLIST.md`](CHECKLIST.md) — track D0.9 (P0 validation) and open items.
2. Copy `Deploy_v1_docker/.env.example` → `Deploy_v1_docker/.env`, adjust values.
3. From repo root:
   ```powershell
   .\scripts\lab-up.ps1 -TargetPhase core
   ```
   Or manually:
   ```powershell
   cd Deploy_v1_docker
   docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
   ```
4. Verify: `docker compose ps` · chatbot `http://localhost:8000/health` · `docker exec darkai-ops praxis --help`
5. Optional host Praxis: `.\scripts\link-praxis.ps1` — see `tools/PRAXIS-DARKAI.md` (docker path is default).
6. Profiles + capstone override: [`Deploy_v1_docker/deployv1_plan.md`](Deploy_v1_docker/deployv1_plan.md).

## Layout

```
CADRE-DarkAI/
├── CHECKLIST.md    lab action items (not study exercises)
├── docs/           D0-plan, decisions, network spec
├── Ref/            boundary + course TOC refs (paths only)
├── phases/         p0..p12 lab modules
├── apps/           vulnerable lab apps (P0+)
├── tools/
│   ├── praxis/         Praxis CLI (in-tree, parent-tracked)
│   ├── PRAXIS-DARKAI.md
│   └── praxis-plugins/   DarkAI agents (future)
├── scripts/        lab-up, link-praxis, bootstrap helpers
└── artifacts/      SARIF baselines, logs (heavy outputs gitignored)
```

Study references stay local and out of this repo.

