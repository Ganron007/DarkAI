# Lab Network Setup — CADRE-DarkAI

> **Purpose:** VMware network specification for DarkAI isolation from main CADRE and Eva7ion.
>
> **Status:** **SPEC ONLY** — vmnet4 not yet configured on host; **no VMs created** (stop line per D0-03).

---

## Three labs at a glance

| | Main CADRE | Eva7ion | **DarkAI** |
|---|-----------|---------|------------|
| Subnet | `192.168.77.0/24` | `192.168.78.0/24` | **`192.168.79.0/24`** |
| VMware | vmnet2 | vmnet3 | **vmnet4** |
| Repo | `CADRE` (public) | `CADRE-Eva7ion` (private) | **`CADRE-DarkAI` (private)** |

**No routing between subnets. No vmnet bridging.**

---

## vmnet4 configuration (execute when §9 gate closes)

VMware Workstation → **Edit → Virtual Network Editor**

| Field | Value |
|-------|--------|
| Name | **VMnet4** |
| Type | NAT |
| Subnet IP | `192.168.79.0` |
| Subnet mask | `255.255.255.0` |
| NAT gateway | `192.168.79.2` |
| DHCP | **Disabled** (static IPs) |
| Host virtual adapter | Optional (No recommended for isolation) |

---

## Static IP plan

| VM | IP | OS | When | Role |
|----|-----|-----|------|------|
| **ops01** | `192.168.79.61/24` | Ubuntu 24.04 | P0 | Praxis, git, scripts, logging stack |
| **llm01** | `192.168.79.62/24` | Ubuntu 24.04 | P0 | Vulnerable LLM / RAG / MCP apps |
| **agent01** | `192.168.79.63/24` | Ubuntu 24.04 | P3 | Multi-agent / A2A |
| **infra01** | `192.168.79.64/24` | Ubuntu 24.04 | P8 | K8s / GitLab supply chain |
| **dc01** | `192.168.79.10/24` | Server 2025 | **P10 only** | `darkai.local` capstone AD |

Gateway: `192.168.79.2` · DNS: ops01 or `1.1.1.1` via NAT for package installs only.

---

## Host prerequisites

| Requirement | Notes |
|-------------|-------|
| RAM | **32 GB min** with ops01 + llm01; **48 GB** comfortable |
| VMware | Workstation 17+ (same as CADRE/Eva7ion) |
| Node | ≥18 on ops01 for Praxis (`scripts/link-praxis.sh`) |

---

## VM creation checklist (NOT STARTED)

Execute only after `docs/D0-plan.md` §9 gate + user **“go P0”**:

- [ ] vmnet4 configured and verified (`ping 192.168.79.2` from a test VM)
- [ ] Snapshot naming convention: `phase-00-clean`, `phase-00-complete`
- [ ] Create **ops01** (79.61) — Ubuntu 24.04, 8–16 GB RAM, 120 GB disk
- [ ] Create **llm01** (79.62) — Ubuntu 24.04, 16–32 GB RAM, 80 GB disk
- [ ] On ops01: clone DarkAI repo, run `./scripts/link-praxis.sh`, verify `praxis --help`
- [ ] Snapshot `phase-00-clean` on both VMs

**Do not create agent01, infra01, or dc01 until their phase.**

---

## STOP — current session

Repo scaffold and this network spec are complete. **VM creation is intentionally deferred** under D0-10 (docker v1 is the active track).

Next human step: review `Deploy_v1_docker/deployv1_plan.md` and run the P0 validation (`docker compose up`).

---

## Container deployment (D0-10 — active track)

Under the docker v1 track, the lab runs as a Docker Compose stack on an existing Linux host instead of VMware VMs. The vmnet4 spec above is preserved as the VM fallback.

| Field | Value |
|-------|-------|
| Stack dir | [`Deploy_v1_docker/`](../Deploy_v1_docker/) |
| Network driver | Docker bridge (`darkai-net`) |
| Subnet | `172.20.0.0/24` (default; override via `DARKAI_SUBNET` in `.env`) |
| Isolation | Bridge network is **not** bridged to vmnet2/3/4. Boundary rule §8.1 (no 77.x / 78.x) still holds — the `172.20.0.x` range is intentionally distinct from all VM subnets. |
| Capstone bridge | At P10, `darkai-*` containers must reach `192.168.77.10` (CADRE AD). The host must route to that subnet — verify with `docker exec darkai-llm ping 192.168.77.10` before relying on the override. |

### Container IP plan (matches compose defaults)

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
| BuildKit | Required (Dockerfile.dockerignore + `build:` contexts) |
| Host RAM | ≥8 GB free for core profile; ≥12 GB for p3plus; ≥14 GB for p7plus |
| Linux host | TBD via D0-12 (REMnux vs CADRE Linux VM) |
