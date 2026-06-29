# CADRE-DarkAI

**Plan 12 — AI Security** · isolated sister lab to main CADRE (parallel to Eva7ion / RevEng).

| | |
|---|---|
| **Mission** | Offensive AI red team (Microsoft **AI-300** + HTB **COAE**) + defensive loop (**Praxis**) |
| **Subnet** | `192.168.79.0/24` (vmnet4) — not `77.x` / `78.x` |
| **Status** | **Pre-build** — repo scaffold + Praxis wired; **VMs not created** |
| **Plan** | [`docs/D0-plan.md`](docs/D0-plan.md) |
| **Session log** | [`SESSION.md`](SESSION.md) |
| **Isolation** | [`Ref/ref_boundary_what_not_to_do.md`](Ref/ref_boundary_what_not_to_do.md) |

## Quick start (no VMs yet)

1. Read `docs/D0-plan.md` §9 pre-build gate.
2. **Praxis:** in-tree at `tools/praxis/` (nested git). Install: `.\scripts\link-praxis.ps1`. See `tools/PRAXIS-DARKAI.md`.
3. When gate closes: follow `docs/lab-network-setup.md` → create VMs (not started).

## Layout

```
CADRE-DarkAI/
├── docs/           D0-plan, decisions, network spec
├── Ref/            boundary + course TOC refs (paths only)
├── phases/         p0..p12 lab modules
├── apps/           vulnerable lab apps (P0+)
├── tools/
│   ├── praxis/         Praxis CLI (nested git — ignored by parent)
│   ├── PRAXIS-DARKAI.md
│   └── praxis-plugins/   DarkAI agents (future)
├── scripts/        link-praxis, bootstrap helpers
└── artifacts/      SARIF baselines (gitignored heavy outputs optional)
```

Courseware stays in `CADRE-Courses\AI\` — cite paths only.
