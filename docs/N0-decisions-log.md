# N0 — Decisions log (CADRE-DarkAI)

| ID | Date | Decision | Rationale |
|----|------|----------|-----------|
| **D0-01** | 2026-06-29 | Lab name **CADRE-DarkAI** | User locked; Plan 12 umbrella track |
| **D0-02** | 2026-06-29 | **Praxis:** in-tree at `CADRE-DarkAI/tools/praxis/`; `npm link` via `scripts/link-praxis.*` | Moved from `C:\STUDY\Github\praxis`; **amended by D0-17** (parent tracks source, not nested-only) |
| **D0-03** | 2026-06-29 | **Pre-build stop line:** scaffold repo + network **spec**; **no VM creation** until §9 gate + user “go P0” | User directive — **superseded by D0-10** (docker v1; no VMware required) |
| **D0-04** | 2026-06-29 | Minimal VM set for P0–P2: **ops01 + llm01** only | RAM budget; expand at P3+ |
| **D0-05** | 2026-06-29 | Subnet **192.168.79.0/24** on **vmnet4** | Isolation from CADRE 77 / Eva7ion 78 |
| **D0-10** | 2026-07-05 | **VM-first approach deferred; Docker Compose v1 (`Deploy_v1_docker/`) adopted as primary lab runtime**, pending P0 validation | Host RAM constraint; profile-based startup keeps always-on footprint small; original VM plan preserved as fallback. Supersedes D0-04 for the active track. |
| **D0-11** | 2026-07-05 | **Container hardening + scoped bind-mounts** policy for docker v1 | Intentionally-vulnerable services (`darkai-llm`, `darkai-agents`) must NOT receive repo-root mounts; all services run non-root with `no-new-privileges` + `cap_drop: ALL`. |
| **D0-14** | 2026-07-07 | **Capstone AD bridge:** P10 may bridge to main CADRE `cadre.local` DC (`192.168.77.10`) via `docker-compose.darkai-v1.capstone.yml`, scoped to `OU=DarkAI,DC=cadre,DC=local` with an OU-scoped service account | Resolves contradiction between D0-plan rule §7 (no forest merge) and the shipped capstone override. Mirrors Ch11's pivot-into-parent-forest capstone shape. Read-mostly validation bridge only — no replication, no merge. Amends rule §7 (see exception note). |
| **D0-15** | 2026-07-07 | **Audit schema v2 is the source of truth;** all docs/sample logs conform to it | `apps/shared/darkai_common/audit.py` `AUDIT_SCHEMA_VERSION=2` defines the canonical fields; `telemetry-review-procedure.md`, `detection-gap-report.md`, and sample JSONL files updated to match. Stale v1 records replaced. |
| **D0-16** | 2026-07-07 | **Module 6/7 coverage closed** — every named technique now has an exercise + lab surface | garak (P2), MCP SSTI (P6), poisoning + stego (P4/P7), model steal / sponge / ShellTorch / MLflow CVEs (P8); `p8plus` compose profile |
| **D0-17** | 2026-07-07 | **Praxis tracked in parent git** — removed blanket `tools/praxis/` from `.gitignore`; ignore only `node_modules/` + `.praxis/` cache inside Praxis | User requires one local repo with everything needed for the lab; `darkai-ops` Dockerfile copies `tools/praxis/` at build time |
| **D0-18** | 2026-07-18 | **Praxis standalone repo at `CADRE-Platform/Praxis` is the canonical dev copy;** in-tree `tools/praxis/` is a synced snapshot (redaction layer preserved) | Active development, git history, and improvement tracking (ARCH-REVIEW / IMPROVEMENT-PLAN) live in the standalone repo; the in-tree copy is what `darkai-ops` bakes. Syncs flow **standalone → in-tree** and must preserve in-tree redactions (external repo-name references in `legal-risk-agent.js` / `agent-config-scanner.js` / `gitleaks.js` / `agents.test.js`, plus `package-lock.json` sponsor URLs — per scrub commits `9d7b857`/`68523c3`). Old `C:\STUDY\Github\praxis` stub confirmed deleted. Amends D0-02. |

## Resolved user decisions (formerly open — reconciled 2026-12-11 with `CHECKLIST.md` N0.*)

| ID | Topic | Decision |
|----|-------|----------|
| D0-06 | Private GitHub repo | **Resolved** — remote `Ganron007/DarkAI` exists (CHECKLIST N0.1); visibility per owner |
| D0-07 | LLM API vs Ollama (now: local-model vs API-backed `darkai-llm`) | **Resolved** — stub default; DeepSeek/MiMo via `OPENAI_BASE_URL`; Ollama profile optional (N0.2) |
| D0-08 | GPU / local models | **Resolved** — N/A under docker v1 unless using Ollama profile or heavy local inference |
| D0-09 | ELK vs Loki | **Resolved** — **Loki** via `observability` profile; main CADRE ELK stays on `.50` (N0.3) |
| D0-12 | Linux host for docker stack (REMnux vs CADRE Linux VM) | **Resolved** — Windows Docker Desktop is the current path (N0.5); Linux host optional future |
| D0-13 | Gitea (current) vs GitLab (D0-plan §4.3) for P7 supply chain | **Resolved** — Gitea shipped in compose (N0.4) |
| D0-14 | ~~Capstone AD OU path~~ **RESOLVED 2026-07-07** — `OU=DarkAI,DC=cadre,DC=local` approved; bridge blessed by rule §7 exception | Decision gate #4 in deployv1_plan.md |
