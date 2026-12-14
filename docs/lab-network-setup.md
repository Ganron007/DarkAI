# Lab Network Setup — CADRE-DarkAI

> **Purpose:** Network isolation spec for DarkAI vs main CADRE and Eva7ion.
>
> **Status:** **Docker v1 is the active runtime** (D0-10). VMware/vmnet4 content is **appendix only** — do not create VMs unless the fallback track is explicitly reactivated.

---

## Three labs at a glance

| | Main CADRE | Eva7ion | **DarkAI** |
|---|-----------|---------|------------|
| **Runtime** | VMware (vmnet2) | VMware (vmnet3) | **Docker Compose** (bridge `172.20.0.0/24`) |
| **Subnet** | `192.168.77.0/24` | `192.168.78.0/24` | **`172.20.0.0/24`** (active) |
| **Repo** | `CADRE` (public) | `CADRE-Eva7ion` (private) | **`CADRE-DarkAI` (private)** |

**No routing between lab subnets.** P10 capstone may bridge DarkAI containers to `192.168.77.10` only via `docker-compose.darkai-v1.capstone.yml` (OU-scoped; D0-14).

---

## Container deployment (primary — D0-10)

| Field | Value |
|-------|--------|
| Stack dir | [`Deploy_v1_docker/`](../Deploy_v1_docker/) |
| Install guide | [`Deploy_v1_docker/INSTALL.md`](../Deploy_v1_docker/INSTALL.md) |
| Network driver | Docker bridge (`darkai-net`) |
| Subnet | `172.20.0.0/24` (default; override via `DARKAI_SUBNET` in `.env`) |
| Isolation | Bridge is **not** joined to vmnet2/3/4. Do not attach DarkAI services to `77.x` or `78.x` except the blessed P10 capstone override. |
| Capstone bridge | At P10, `darkai-*` containers may reach `192.168.77.10` (CADRE AD). Verify with `docker exec darkai-llm ping 192.168.77.10` before relying on the override. |

### Container IP plan (compose defaults)

| Service | Container name | IP | Profile | Phase |
|---|---|---|---|---|
| ops | darkai-ops | `172.20.0.61` | core | P0 |
| llm | darkai-llm | `172.20.0.62` | core | P0 |
| agents | darkai-agents | `172.20.0.63` | p3plus | P3 |
| infra | darkai-infra | `172.20.0.64` | p7plus | P7 |

### Docker host prerequisites

| Requirement | Notes |
|---|---|
| Docker Engine | 24+ with Compose v2 (`docker compose`) |
| Docker Desktop | Windows path documented in `INSTALL.md` |
| BuildKit | Required (`build:` contexts + `Dockerfile.dockerignore`) |
| Host RAM | ≥8 GB free for `core`; ≥12 GB for `p3plus`; ≥14 GB for `p7plus`; ≥16 GB for `full` |
| Praxis | Baked into `darkai-ops` — optional host install via `scripts/link-praxis.ps1` |

### Operator bootstrap (current)

1. Copy `Deploy_v1_docker/.env.example` → `.env`
2. `.\scripts\lab-up.ps1 -TargetPhase core` from repo root
3. Confirm `/health` on port 8000 and `docker exec darkai-ops praxis --help`
4. Operator validation D0.9/D0.10 complete 2026-07-11 — see `INSTALL.md` §5

---

## Appendix A — VM fallback (deferred)

> **Do not execute** unless Docker track is abandoned. Preserved for reversibility (D0-10). Historical role names map to containers: ops01 → `darkai-ops`, llm01 → `darkai-llm`, agent01 → `darkai-agents`, infra01 → `darkai-infra`.

### vmnet4 specification

VMware Workstation → **Edit → Virtual Network Editor**

| Field | Value |
|-------|--------|
| Name | **VMnet4** |
| Type | NAT |
| Subnet IP | `192.168.79.0` |
| Subnet mask | `255.255.255.0` |
| NAT gateway | `192.168.79.2` |
| DHCP | **Disabled** (static IPs) |

### Static IP plan (fallback only)

| VM | IP | When | Role |
|----|-----|------|------|
| ops01 | `192.168.79.61/24` | P0 | Praxis, git, scripts |
| llm01 | `192.168.79.62/24` | P0 | Vulnerable LLM apps |
| agent01 | `192.168.79.63/24` | P3 | Multi-agent |
| infra01 | `192.168.79.64/24` | P8 | Supply chain |
| dc01 | `192.168.79.10/24` | P10 | `darkai.local` capstone AD |

### VM creation checklist (NOT STARTED — fallback only)

- [ ] vmnet4 configured (`ping 192.168.79.2` from a test VM)
- [ ] Create ops01 + llm01 per `docs/D0-plan.md` §4 (historical)
- [ ] Prefer Docker path instead unless explicitly reactivating VM fallback
