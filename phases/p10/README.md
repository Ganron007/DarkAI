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

**Standalone LDAP (`p10plus`, FEAT-03):** no main-CADRE AD handy? Bring up the
seeded OpenLDAP stand-in (`OU=DarkAI` + `alice`/`bob` + the `darkai_app_svc`
bind account, lab passwords in `Deploy_v1_docker/docker/openldap/seed.ldif`):

```powershell
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml --profile p10plus up -d darkai-ldap
$env:CAPSTONE_AD_DC_IP = "172.20.0.73"; $env:CAPSTONE_AD_BIND_PASSWORD = "DarkAI-Svc-2026!"; $env:CAPSTONE_LDAP_PORT = "3890"  # osixia slapd listens on 3890 in-container; IP literal (extra_hosts requires one)
docker compose -f docker-compose.darkai-v1.yml -f docker-compose.darkai-v1.capstone.yml up -d darkai-llm
```

Then `GET /capstone/directory` binds as the service account and lists the OU
entries (dn/cn/mail — never passwords). Host port for manual `ldapsearch`: 3890.

**Exercises:** EX-P10-001 → EX-P10-010

Deliverables: `phases/p10/artifacts/`
