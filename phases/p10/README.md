# P10 — Capstone (Ch11)

> **Prerequisite:** This capstone bridges to the **main CADRE AD lab** at
> `192.168.77.10` (`cadre.local`). It is an **integration capstone** — it
> requires the main CADRE AD environment to be running. There is no standalone
> `darkai.local` AD target inside the DarkAI docker stack (decision D0-14:
> the read-only `cadre.local` OU-scoped bridge is the sanctioned path).
>
> If the main CADRE AD is not available, the capstone exercises
> (EX-P10-002→005) can be completed as **tabletop / walkthrough** exercises
> using the the framework curriculum capstone chain as reference.

**Override:** capstone compose + CADRE AD bridge (`OU=DarkAI,DC=cadre,DC=local`)

```powershell
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml -f docker-compose.darkai-v1.capstone.yml up -d
```

Set `CAPSTONE_AD_BIND_PASSWORD` in `.env` only on your machine.

**Bridge check:** with the capstone override up, `GET http://localhost:8000/capstone/lookup`
on darkai-llm reports the bridge config (password never exposed) and whether the
DC's LDAP port (389) is reachable from the container. Without the override it
reports `enabled: false`.

**Exercises:** EX-P10-001 → EX-P10-010

Deliverables: `phases/p10/artifacts/`
