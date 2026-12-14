# DarkAI Deploy v1

> **Status:** **Shipped** — primary lab runtime under D0-10 (2026-07-05). VM role plan preserved as historical mapping only.
> **Hardening policy:** D0-11 — scoped bind-mounts, non-root, `cap_drop: ALL`, `no-new-privileges`.

This document describes the container-first deployment shape for DarkAI: four logical roles as Docker services on one host, with optional AD-capstone bridge to reused CADRE AD.

## Goals

1. Keep RAM and disk low enough to run alongside your existing merged labs.
2. Preserve the original role separation (ops, llm, agents, infra) as logical services.
3. Reuse existing CADRE AD only for P10 capstone validation.
4. Keep VM fallback documented in `docs/lab-network-setup.md` appendix for reversibility.

## Role mapping

Historical VM names (fallback only) map to containers:

| Planned role (fallback VM) | Container service | Purpose |
|---|---|---|
| ops01 | darkai-ops | Praxis, runbooks, artifacts, orchestration shell |
| llm01 | darkai-llm | vulnerable chatbot and RAG app target |
| agent01 | darkai-agents | multi-agent runtime and A2A simulation |
| infra01 | darkai-infra | supply-chain simulation (Gitea) |

Capstone AD bridge: reuse CADRE AD with an OU-scoped account and constrained target OU.

## Deployment Artifacts

Location: `CADRE-DarkAI/Deploy_v1_docker/`

| File | Purpose |
|---|---|
| [INSTALL.md](INSTALL.md) | **Start here** — step-by-step install on Windows + Docker Desktop (no VMs) |
| [docker-compose.darkai-v1.yml](docker-compose.darkai-v1.yml) | Base compose stack |
| [docker-compose.darkai-v1.capstone.yml](docker-compose.darkai-v1.capstone.yml) | P10 capstone AD override |
| [.env.example](.env.example) | Env var template (copy to `.env`) |
| [darkai-v1.env.yml](darkai-v1.env.yml) | YAML twin of env values (review aid) |
| [docker/ops/Dockerfile](docker/ops/Dockerfile) | ops image (Node 20 + Praxis baked in) |
| [docker/ops/praxis-wrapper.sh](docker/ops/praxis-wrapper.sh) | `praxis` shim on PATH inside the ops container |
| [docker/llm/Dockerfile](docker/llm/Dockerfile) | llm image (Python 3.12 + chatbot deps) |
| [docker/agents/Dockerfile](docker/agents/Dockerfile) | agents image (real multi-agent runtime, `apps/multi-agent/app.py`) |
| [docker/agents/placeholder-server.py](docker/agents/placeholder-server.py) | Legacy P3 boot stub (not used by the current agents image) |

## Startup Profiles

The base stack uses Compose profiles to keep resource use low. The recommended
entry point on Windows is `scripts/lab-up.ps1 -TargetPhase <name>` (core / p2 / p3
/ p4 / p6 / p7 / p8 / ollama / observability / full), which maps to these
underlying compose profiles:

1. **Core (P0–P1):** darkai-ops + darkai-llm only.
2. **`p2plus` (P2):** adds darkai-sinks (Module5 XSS/SQLi/markdown).
3. **`p3plus` (P3):** adds darkai-agents (A2A / rogue agent).
4. **`p4plus` (P4):** adds darkai-rag (RAG poison / retrieval hijack).
5. **`p6plus` (P6):** adds darkai-mcp (MCP tool poison / SSTI).
6. **`p7plus` (P7):** adds darkai-infra (Gitea supply chain).
7. **`p8plus` (P8):** adds darkai-torchserve + darkai-mlflow (model stealing / sponge / ShellTorch / MLflow CVEs).
8. **`ollama`:** local model runtime (alternative to `LLM_BACKEND=stub`/`openai`).
9. **`observability`:** darkai-loki + darkai-promtail (log shipping for P12).
10. **P10 capstone:** apply capstone override file for AD connectivity variables.

## Reference Commands

```bash
cd Deploy_v1_docker
cp .env.example .env       # then edit .env

# Core (P0–P1): build + start ops + llm only
docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
docker compose ps          # healthchecks should report healthy

# Phase-gated expansion — use lab-up.ps1 on Windows, or compose profiles directly:
docker compose -f docker-compose.darkai-v1.yml --profile p2plus up -d --build   # P2 sinks
docker compose -f docker-compose.darkai-v1.yml --profile p3plus up -d --build   # P3 agents
docker compose -f docker-compose.darkai-v1.yml --profile p4plus up -d --build   # P4 rag
docker compose -f docker-compose.darkai-v1.yml --profile p6plus up -d --build   # P6 mcp
docker compose -f docker-compose.darkai-v1.yml --profile p7plus up -d           # P7 gitea
docker compose -f docker-compose.darkai-v1.yml --profile p8plus up -d --build   # P8 ml stubs

# All profiles at once (max resource use)
docker compose -f docker-compose.darkai-v1.yml \
  --profile p2plus --profile p3plus --profile p4plus --profile p6plus \
  --profile p7plus --profile p8plus --profile ollama --profile observability up -d

# P10 capstone mode (host MUST route to 192.168.77.10 — see Capstone section)
docker compose -f docker-compose.darkai-v1.yml -f docker-compose.darkai-v1.capstone.yml up -d

# Reset between phases (snapshot equivalent) — removes named volumes too
docker compose -f docker-compose.darkai-v1.yml down -v
```

Notes:
- BuildKit must be enabled (used by `Dockerfile.dockerignore` + build contexts).
- Rebuild after editing `apps/chatbot/requirements.txt` so deps bake in:
  `docker compose build darkai-llm`.

## Resource Shape (Draft Targets)

| Service | Draft memory limit | Draft cpu limit |
|---|---:|---:|
| darkai-ops | 1g | 1.0 |
| darkai-llm | 4g | 2.0 |
| darkai-agents | 2g | 1.0 |
| darkai-infra | 512m | 0.50 |

Always-on baseline (core profile) ≈ 4.5 GB RAM, expanding only as phase scope requires.

## Hardening Policy (D0-11)

Applied via compose anchors in `docker-compose.darkai-v1.yml`:

- **No repo-root bind-mount into vulnerable services.** `darkai-llm` and `darkai-agents` only see their own `apps/<service>/` subdir — they cannot read repo `.env`, `secrets/`, or Praxis source at runtime.
- **Non-root everywhere:** `user: "1000:1000"` (Gitea already enforces UID/GID 1000).
- **Capability drop:** `cap_drop: [ALL]` + `security_opt: [no-new-privileges:true]`.
- **Logging capped:** json-file driver, 10m × 3 files, to keep disk bounded.
- **Healthchecks:** llm (`/health`), agents (`/health`), infra (`/`), ops (process).
- **Build-based images:** deps pinned at build time — no `pip install` at every restart.

## Capstone Reuse Model (CADRE AD)

For P10 only:

1. Reuse existing CADRE DC endpoint (`192.168.77.10` by default).
2. Use dedicated service account for DarkAI app bind.
3. Scope permissions to a dedicated OU target path.
4. Keep credentials out of tracked files (load via `.env`; `CAPSTONE_AD_BIND_PASSWORD` is a secret).

Capstone variables are defined in the override file:
[docker-compose.darkai-v1.capstone.yml](docker-compose.darkai-v1.capstone.yml)

**⚠ Routing prerequisite:** the `darkai-net` bridge must be able to reach `192.168.77.10`. Verify before relying on the override:
```bash
docker exec darkai-llm ping -c 1 192.168.77.10
```
If the host can't route to the CADRE subnet, AD bind will silently fail. This is decision gate #4 (D0-14) plus a host-networking prerequisite.

## Decision Gates (resolved)

1. **D0-12** — RESOLVED: Windows Docker Desktop is the current host path; a Linux host remains optional future work.
2. `darkai-llm` backend — RESOLVED: stub default, Ollama profile for local models, OpenAI-compatible API via env (D0-plan §9 row 7).
3. **D0-13** — RESOLVED: Gitea shipped in compose (`darkai-infra`).
4. **D0-14** — RESOLVED: `OU=DarkAI,DC=cadre,DC=local` accepted as the standard capstone bridge (see Capstone Reuse Model above); a standalone `p10plus` LDAP option also ships (FEAT-03).

## Delivered vs Still Open

**Delivered in this revision:**
- ✅ Per-service Dockerfiles (`docker/{ops,llm,agents}/Dockerfile`) — `build:` replaces `image:` + runtime install.
- ✅ **Praxis baked into `darkai-ops`** — `tools/praxis/` copied + deps installed at build time; `praxis` on PATH via `docker/ops/praxis-wrapper.sh`. Operators can `docker exec darkai-ops praxis scan .` out of the box. SARIF lands in `/workspace/artifacts/sarif` (bind-mounted writable).
- ✅ `.env.example` aligned to the YAML template.
- ✅ Healthchecks for llm, agents, infra, ops (ops healthcheck also verifies the `praxis` shim resolves).
- ✅ Hardening: scoped bind-mounts, non-root, `cap_drop: ALL`, `no-new-privileges`, log caps.
- ✅ Bootable `apps/chatbot` stub (`app.py` + `requirements.txt`, FastAPI on :8000).
- ✅ Capstone AD routing prerequisite documented.
- ✅ `docker compose down -v` cleanup procedure (snapshot equivalent).

**Since delivered (were "still open" in earlier revisions):**
- ✅ Log shipping: `observability` profile (Loki + Promtail tailing `artifacts/logs/*.jsonl`).
- ✅ Local-model runtime: `ollama` profile + `LLM_BACKEND=ollama` (or OpenAI-compatible API via env).

**Still open:**
- ⏳ P12 detection engineering rework for container stdout (vs VM filebeat).

## Praxis inside darkai-ops

The `darkai-ops` image bakes Praxis in at build time (`tools/praxis/` + `npm install --omit=dev`) and exposes it on PATH via `docker/ops/praxis-wrapper.sh`. The repo is bind-mounted read-only at `/workspace`; SARIF/report output goes to `/workspace/artifacts/sarif` (bind-mounted writable).

Canonical commands (from the host, against a running `darkai-ops`):

```bash
# Verify Praxis is wired
docker exec darkai-ops praxis --help

# Baseline scan of the repo (P0.4 deliverable)
docker exec darkai-ops praxis scan .

# CI scan with SARIF output -> host: artifacts/sarif/darkai-baseline.sarif
docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/darkai-baseline.sarif

# OWASP LLM Top 10 against lab apps (P2+)
docker exec darkai-ops praxis scan standard owasp-llm

# Harden agent / MCP configs (P6)
docker exec darkai-ops praxis agents audit
```

Notes:
- The `darkai-ops` healthcheck confirms `praxis` resolves on PATH — if `docker compose ps` shows it healthy, Praxis is wired.
- Praxis cache lives at `/workspace/.praxis` (host bind-mounted rw from `../.praxis`, beside the read-only repo mount, so cache writes persist on the host); clear that local cache directory to reset.
- To run Praxis interactively: `docker exec -it darkai-ops bash` then `praxis <verb>`.

## darkai-agents runtime

The `darkai-agents` container runs the real P3 multi-agent runtime (`apps/multi-agent/app.py` — unauthenticated register/run/delegate, EX-P3-*). The older `docker/agents/placeholder-server.py` is a legacy boot stub kept for reference; the current agents Dockerfile does not use it.

## Existing Plan Context

1. Master plan: [docs/D0-plan.md](../docs/D0-plan.md) (§4 banner notes docker pivot)
2. Decisions: [docs/N0-decisions-log.md](../docs/N0-decisions-log.md) (D0-10, D0-11)
3. Network baseline: [docs/lab-network-setup.md](../docs/lab-network-setup.md) (now incl. container section)

*End of deployv1_plan.md — proposal, active under D0-10.*
