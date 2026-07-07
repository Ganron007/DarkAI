# CADRE-DarkAI

**Plan 12 — AI Security** · isolated sister lab to main CADRE (parallel to Eva7ion / RevEng).

| | |
|---|---|
| **Mission** | Offensive AI red team (Microsoft **AI-300** + HTB **COAE**) + defensive loop (**Praxis**) |
| **Subnet (VM fallback)** | `192.168.79.0/24` (vmnet4) — not `77.x` / `78.x` |
| **Subnet (active — docker v1)** | `172.20.0.0/24` (Docker bridge) — see `Deploy_v1_docker/` |
| **Status** | **Lab stack shipped (2026-07-07)** — LAB-01–14 + COAE Mod6/7 surfaces; P0 validation pending |
| **Plan** | [`docs/D0-plan.md`](docs/D0-plan.md) |
| **Learning exercises** | [`docs/D0-learning-exercises.md`](docs/D0-learning-exercises.md) (**225** ex — AI-300 + HTB COAE + SecAI+) |
| **Forensics (P13)** | [`docs/D0-forensics-exercises.md`](docs/D0-forensics-exercises.md) + [`tools/darkai-triage/`](tools/darkai-triage/) |
| **Deploy (active track)** | [`Deploy_v1_docker/deployv1_plan.md`](Deploy_v1_docker/deployv1_plan.md) |
| **Install guide (Windows + Docker)** | [`Deploy_v1_docker/INSTALL.md`](Deploy_v1_docker/INSTALL.md) |
| **Session log** | [`SESSION.md`](SESSION.md) |
| **Isolation** | [`Ref/ref_boundary_what_not_to_do.md`](Ref/ref_boundary_what_not_to_do.md) |

## Quick start (docker v1 — no VMs)

```powershell
.\scripts\lab-up.ps1 -Profile core
```

Then study from [`docs/D0-learning-exercises.md`](docs/D0-learning-exercises.md) **EX-P0-007**.

1. Read [`docs/D0-plan.md`](docs/D0-plan.md) §9 pre-build gate (note D0-10 docker pivot).
2. **Praxis:** `docker exec darkai-ops praxis scan .` after ops container is up.
3. Chatbot: `http://localhost:8000/docs` · Audit log: `artifacts/logs/prompt-audit.jsonl`
4. Phase profiles: `.\scripts\lab-up.ps1 -Profile p2|p3|p4|p6|p7|p8|ollama|observability|full`
5. **Forensics:** `.\scripts\start-triage.ps1` → drop `artifacts/logs/prompt-audit.jsonl` into UI; study `docs/D0-forensics-exercises.md`
6. Capstone: see [`Deploy_v1_docker/INSTALL.md`](Deploy_v1_docker/INSTALL.md) §6.10

## Layout

```
CADRE-DarkAI/
├── Deploy_v1_docker/   Compose stack + INSTALL.md (active runtime)
├── docs/               D0-plan, exercises, forensics, decisions
├── Ref/                boundary + course path index
├── phases/             p0..p13 study modules + deliverable folders
├── apps/               vulnerable lab apps (chatbot, RAG, MCP, ML stubs, …)
├── tools/
│   ├── praxis/             Praxis CLI (in-tree — tracked by parent git)
│   ├── praxis-plugins/     DarkAI-specific agents (future)
│   ├── darkai-triage/      P13 forensics UI (ASF Triage fork)
│   ├── garak/ data-attacks/ infra-attacks/ evasion/ detection/ forensics/
│   └── PRAXIS-DARKAI.md
├── scripts/            lab-up, triage, evidence, jupyter, link-praxis
└── artifacts/          SARIF, audit logs, models, forensics samples
```

**Praxis** lives at `tools/praxis/` (required for `darkai-ops` image build). **Do not** remove it — parent `.gitignore` only excludes `node_modules/` and `.praxis/` cache inside that tree.

Courseware stays in `CADRE-Courses\AI\` — cite paths only.
