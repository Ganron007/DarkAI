# P10 — Capstone (Ch11)

**Override:** capstone compose + CADRE AD bridge

```powershell
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml -f docker-compose.darkai-v1.capstone.yml up -d
```

Set `CAPSTONE_AD_BIND_PASSWORD` in `.env` only on your machine.

Deliverables: `phases/p10/artifacts/`
