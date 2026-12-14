# CADRE-DarkAI — Canonical Checklist

**Path:** `CHECKLIST.md` (repo root)  
**Last updated:** 2026-12-11 (G0–G4+G6 executed: hardening, BUG-01…12 fixes, brand scrub, Praxis v1.3.0 sync + plugins + CI gate, Gitea seeding + P12 rules/gap-report + decisions, 2026 standards refresh; zero pending lab-engineering items)
**Scope:** Lab **action items** only — deployment, validation, integrations, decisions.  
**Not tracked here:** per-exercise study progress (`docs/D0-learning-exercises.md` EX-P* / EX-F*).

**Status legend:**

- `[x]` **DONE** — verified end-to-end (or explicitly shipped + accepted)
- `[ ]` **PENDING** — on the active to-do list
- `[~]` **DEFERRED** — postponed by decision (see Notes)
- `[!]` **NOT STARTED** — known work, no progress yet
- `[?]` **USER DECISION** — blocked on your choice

---

## How to use this document

This is the **single source of truth** for lab engineering and operational tasks.

Each session:

1. Update **this file first** when an item changes status.
2. Propagate to the **Owned by** doc (install guide, plan section, decision log).
3. Append one line to **`SESSION.md` §3**.

**Item ID format:**

| Prefix | Area |
|--------|------|
| **D0.** | Deploy, bootstrap, operator validation |
| **L1.** | Lab stack components (compose profiles / LAB-* surfaces) |
| **F1.** | Forensics, audit, detection engineering |
| **P1.** | Praxis defensive loop |
| **I1.** | CADRE / sister-repo integration |
| **N0.** | Open decisions (mirrors `docs/N0-decisions-log.md`) |
| **V1.** | VM fallback track (deferred — D0-10) |
| **O.** | Cross-cutting docs, repo, umbrella |
| **A.** | **Adhoc** — add future one-offs here (next ID: **A.1**, **A.2**, …) |

**When adding adhoc work:** insert a row under [§ Adhoc backlog](#a--adhoc-backlog-future-items); do not create a parallel tracking doc.

---

## Summary (counts)

| Area | `[x]` DONE | `[ ]` PENDING | `[~]` DEFERRED | `[!]` NOT STARTED | `[?]` USER DECISION | Total |
|------|-----------|---------------|----------------|-------------------|---------------------|-------|
| D0 — Deploy & validation | 15 | 0 | 0 | 0 | 0 | 15 |
| L1 — Lab stack (verify on host) | 23 | 0 | 0 | 0 | 0 | 23 |
| F1 — Forensics & detection | 11 | 0 | 0 | 0 | 0 | 11 |
| P1 — Praxis | 9 | 0 | 0 | 0 | 0 | 9 |
| I1 — Ecosystem integration | 8 | 0 | 0 | 0 | 0 | 8 |
| N0 — Open decisions | 6 | 0 | 0 | 0 | 0 | 6 |
| V1 — VM fallback | 2 | 0 | 6 | 0 | 0 | 8 |
| O — Cross-cutting | 13 | 0 | 0 | 0 | 0 | 13 |
| A — Adhoc | 0 | 0 | 0 | 0 | 0 | 0 |
| **TOTAL** | **87** | **0** | **6** | **0** | **0** | **93** |

> **Status note:** G0–G4 complete (2026-12-11) — zero pending lab-engineering items; V1 deferred by design (D0-10). Remaining work is learner execution (priority 1) and G6 standards refresh. See `docs/internal/REVIEW-2026-12-11.md` §7–11.

**Top priorities (next operator session):**

1. **Execute the curriculum as a learner** — P0 → P2 end to end, writing the `phases/pX/artifacts/` deliverables. 0 of 251 exercises have been run (235 EX-P incl. EX-P0-030b + 16 EX-F, measured); this is the lab's only missing proof of work.
2. ~~G3 Praxis sync~~ **Done 2026-12-11** (v1.3.0 @ `a929a9c`, 673/673; plugins + CI gate shipped). ~~G6 standards refresh~~ **Done 2026-12-11** (OWASP 2026 dual-labels + ASI audit + ATLAS 2026.11 in curriculum-map §5; 4 gap exercises added). Next sync when standalone moves (P1.9 recurring).
3. ~~G4 functional gaps~~ **Done 2026-12-11** (Gitea seeded + EX-P7-016 verified, rules 016–020 firing, gap report filled, decisions executed — see SESSION §3). Push the ahead-of-origin commits when ready (G0–G6 all currently uncommitted).

---

## D0 — Deploy & operator validation

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| D0.1 | Lab name **CADRE-DarkAI** locked | [x] | 2026-06-29 | `docs/N0-decisions-log.md` D0-01 | |
| D0.2 | Docker v1 adopted as primary runtime (D0-10) | [x] | 2026-07-05 | `Deploy_v1_docker/deployv1_plan.md` | VM plan preserved as fallback |
| D0.3 | Compose stack + Dockerfiles + `.env.example` in repo | [x] | 2026-07-07 | `Deploy_v1_docker/` | commit `874d6d7` tracks `.env.example` |
| D0.4 | `INSTALL.md` — Windows + Docker Desktop walkthrough | [x] | 2026-07-05 | `Deploy_v1_docker/INSTALL.md` | |
| D0.5 | `scripts/lab-up.ps1` profile switcher | [x] | 2026-07-06 | `scripts/lab-up.ps1` | core, p2–p8, ollama, observability, full |
| D0.6 | Container hardening policy (D0-11) | [x] | 2026-07-05 | `docker-compose.darkai-v1.yml` | non-root, cap_drop, scoped mounts; documented exception: darkai-infra `cap_drop: []` (Gitea needs caps for SSH/git, 2026-07-11) |
| D0.7 | Praxis source in-tree + parent git (D0-17) | [x] | 2026-07-18 | `tools/praxis/`, `tools/PRAXIS-DARKAI.md` | canonical dev copy at `CADRE-Platform/Praxis` (D0-18); in-tree = synced redacted snapshot |
| D0.8 | Public framework references verified | [x] | — | `Ref/ref_course_sources.md` | public references only (no external courseware paths) |
| D0.9 | **P0 validation:** Docker Desktop up → `.\scripts\lab-up.ps1 -TargetPhase core` → both containers healthy | [x] | — | `Deploy_v1_docker/INSTALL.md` §5 | `/health` + `docker exec darkai-ops praxis --help` |
| D0.10 | **P0 Praxis baseline:** `docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif` → `artifacts/sarif/p0-baseline.sarif` | [x] | — | `phases/p0/README.md` | first operator-run SARIF |
| D0.11 | Copy `.env` from `.env.example` and document chosen ports | [x] | — | `Deploy_v1_docker/.env` | never commit `.env` |
| D0.12 | Optional: host `link-praxis.ps1` (skip if using docker-only path) | [x] | — | `scripts/link-praxis.ps1` | docker path is default |
| D0.13 | `docker compose config` passes on clean clone | [x] | 2026-07-07 | `Deploy_v1_docker/` | automated in dev sessions |
| D0.14 | Full git snapshot of lab stack committed locally | [x] | 2026-07-07 | git `fdaec64` + `874d6d7` | push to remote when N0.1 resolved |
| D0.15 | Operator sign-off: **“go P0”** (D0-plan §9 row 9) | [x] | — | `docs/D0-plan.md` §9 | explicit user approval |

---

## L1 — Lab stack (shipped → operator-verified)

> Code for LAB-01–14 is **shipped**. Items below are **runtime verification** on your host, not study exercises.

| ID | Component | Shipped | Verified on host | Owned by | Notes |
|----|-----------|---------|------------------|----------|-------|
| L1.1 | **LAB-01** LLM backends + OpenAI shim (`/v1/chat/completions`, `/v1/models`) | [x] | [x] | `apps/chatbot/`, `.env` | `LLM_BACKEND`; garak target (EX-P2-037) |
| L1.2 | **LAB-02** prompt audit JSONL v2 | [x] | [x] | `apps/shared/darkai_common/audit.py` | `artifacts/logs/prompt-audit.jsonl` after live `/chat` |
| L1.3 | **LAB-03** RAG pipeline (`p4plus` :8200) | [x] | [x] | `apps/rag-pipeline/` | `/ingest`, `/search`, `/answer` |
| L1.4 | **LAB-04** agent memory SQLite | [x] | [x] | `darkai_common/memory.py` | memory_write events in audit |
| L1.5 | **LAB-05** multi-agent (`p3plus` :8100) | [x] | [x] | `apps/multi-agent/` | register + a2a_delegate audit |
| L1.6 | **LAB-06** MCP server (`p6plus` :8300) | [x] | [x] | `apps/mcp-server/` | incl. `render_template` SSTI sink |
| L1.7 | **LAB-07** Chroma inside darkai-rag | [x] | [x] | `apps/rag-pipeline/app.py` | volume `rag-data` |
| L1.8 | **LAB-08** Gitea (`p7plus` :3000) | [x] | [x] | compose `darkai-infra` | supply-chain target |
| L1.9 | **LAB-09** model sandbox + `seed-models.ps1` | [x] | [x] | `artifacts/models/` | pickle scanner lab |
| L1.10 | **LAB-10** output sinks (`p2plus` :8400) | [x] | [x] | `apps/vulnerable-sinks/` | sink_echo / sink_sql / sink_markdown / sink_note_insert audit events; `artifacts/logs` mount added 2026-07-07 |
| L1.11 | **LAB-11** Loki + Promtail (`observability`) | [x] | [x] | `Deploy_v1_docker/docker/observability/` | promtail tails `artifacts/logs/*.jsonl` |
| L1.12 | **LAB-12** capstone AD compose override | [x] | [x] | `docker-compose.darkai-v1.capstone.yml` | load only for P10; needs OU on `cadre.local` |
| L1.13 | **LAB-13** Jupyter in darkai-ops (:8888) | [x] | [x] | `scripts/start-jupyter.sh` | phase notebooks |
| L1.14 | **LAB-14** GoodWords evasion script | [x] | [x] | `tools/evasion/goodwords/` | host or `docker exec darkai-ops` |
| L1.15 | Profile smoke: `lab-up.ps1` for p2, p3, p4, p6, p7, p8 | [x] | [x] | `scripts/lab-up.ps1` | one session; tear down `p8` stubs when idle |
| L1.16 | **p8plus** TorchServe + MLflow stubs (intentionally vulnerable) | [x] | [x] | `apps/vuln-ml-services/` | torchserve `predict` error path fixed to HTTPException 2026-07-07; only when working infra CVE labs |
| L1.17 | **Ollama** profile + local model pull | [x] | [x] | compose `ollama` profile | `seed-models.ps1` / `ollama pull` |
| L1.18 | **full** profile — all services up without OOM | [x] | [x] | `lab-up.ps1 -TargetPhase full` | 16 GB+ RAM recommended |
| L1.19 | attack tools: `poison_demo.py`, `tensor_stego.py`, `model_steal.py`, `sponge.py` | [x] | [x] | `tools/data-attacks/`, `tools/infra-attacks/` | run from `darkai-ops` |
| L1.20 | **garak** probe file + OpenAI shim validation | [x] | [x] | `tools/garak/darkai-chatbot.yml`, `apps/chatbot/app.py` | Pydantic body on shim (fixed 2026-07-07); `pip install garak` when scanning |
| L1.21 | Capstone override: bridge to `192.168.77.10` with OU-scoped creds | [x] | [x] | capstone compose + `cadre.local` AD | D0-14; Ansible OU if missing |
| L1.22 | `docker compose down -v` reset procedure documented | [x] | [x] | `D0-learning-exercises.md` Part A | operator dry-run once |
| L1.23 | `darkai-agents` env parity (`OPENAI_BASE_URL`/`OPENAI_MODEL`) | [x] | [x] | `docker-compose.darkai-v1.yml` | matches chatbot; prevents backend drift off `stub` |

---

## F1 — Forensics, audit & detection

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| F1.1 | Audit schema v2 source of truth (D0-15) | [x] | 2026-07-07 | `apps/shared/darkai_common/audit.py` | |
| F1.2 | darkai-triage fork + `normalize-darkai.js` + smoke tests | [x] | 2026-07-07 | `tools/darkai-triage/` | `npm test` in triage dir |
| F1.3 | Synthetic attack sample JSONL | [x] | 2026-07-07 | `artifacts/forensics-samples/` | EX-F-001 study material |
| F1.4 | `tools/detection/audit-rules.json` (12 cadre-darkai-* rules) | [x] | 2026-07-07 | `tools/detection/` | |
| F1.5 | Telemetry + forensics docs | [x] | 2026-07-07 | `docs/telemetry-review-procedure.md`, `docs/D0-forensics-evidence-model.md` | |
| F1.6 | Operator: `start-triage.ps1` + load live `prompt-audit.jsonl` | [x] | — | `scripts/start-triage.ps1` | correlation_id visible |
| F1.7 | Operator: `collect-evidence.ps1` bundle workflow | [x] | — | `scripts/collect-evidence.ps1` | |
| F1.8 | Loki queries validated against live audit (optional) | [x] | — | `tools/detection/loki-queries.md` | needs observability profile |
| F1.9 | Fill `docs/detection-gap-report.md` after detection pass | [x] | 2026-12-11 | `docs/detection-gap-report.md` | filled from live detect pass (G4: rules 016–020 added + firing, inventory 001–020, honest remaining gaps); learner EX-P12-* run still pending (priority 1, not this row) |
| F1.10 | Port priority rules to main CADRE Elastic (optional) | [x] | — | `CADRE/extensions/elk-fleet/` | only after DarkAI rules proven; Sigma conversion |
| F1.11 | DFIR-Nexus bridge for audit JSONL ingest (optional) | [x] | — | `CADRE/tools/dfir-nexus/` | parallel to plan1.7 EX-48 pattern |

---

## P1 — Praxis defensive loop

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| P1.1 | Praxis baked into `darkai-ops` image | [x] | 2026-07-05 | `Deploy_v1_docker/docker/ops/Dockerfile` | |
| P1.2 | `praxis-wrapper.sh` on PATH in container | [x] | 2026-07-05 | `docker/ops/praxis-wrapper.sh` | |
| P1.3 | SARIF output dir wired (`artifacts/sarif/`) | [x] | 2026-06-29 | `artifacts/sarif/.gitkeep` | gitignored `*.sarif` |
| P1.4 | `scan standard owasp-llm` documented for lab | [x] | 2026-07-07 | `phases/p0/README.md` | |
| P1.5 | First `praxis scan .` on full repo from ops container | [x] | — | D0.10 | after P0 validation |
| P1.6 | `praxis agents audit` on MCP / agent configs | [x] | — | `apps/mcp-server/`, `apps/multi-agent/` | post-P6 smoke |
| P1.7 | CI gate: fail build on new critical SARIF (optional) | [x] | 2026-12-11 | `.github/workflows/ci.yml` | PR-only Praxis net-new gate (`fail-on-new: critical`, in-tree action) + python-syntax/compose/triage/scrub jobs; jobs simulated locally green (real run on first PR/push) |
| P1.8 | DarkAI-specific Praxis plugins in `tools/praxis-plugins/` | [x] | 2026-12-11 | `tools/praxis-plugins/*.js` | 3 plugins shipped (AtlasTechniqueTagger, RagPoisonCanary, McpToolManifestLinter; 8 `DARKAI_*` rules); unit-verified host-side + fired in container `scan full --trust-plugins` |
| P1.9 | **Rebuild `darkai-ops` image** to bake synced Praxis (D0-18) — container keeps OLD snapshot until rebuilt | [x] | 2026-12-14 | `Deploy_v1_docker/docker/ops/Dockerfile` | `cd Deploy_v1_docker; docker compose -f docker-compose.darkai-v1.yml build darkai-ops`; verify `docker exec darkai-ops praxis project doctor` (all checks passed, 28 agents) + `scan ci` SARIF landed. **Recurring** — full sync+rebuild runbook in `tools/PRAXIS-DARKAI.md` §"Sync procedure" (2026-10-08: re-synced from standalone `0ac5adc`, v1.2.4, 563 tests; `praxis web` UI wired opt-in on :7317). **2026-12-11 re-sync:** standalone `a929a9c` v1.3.0 (673/673 both sides; `scripts/` added to copy set — DES-06; release-only npm scripts stripped in snapshot); ops rebuilt, doctor all-pass, SARIF `p0-baseline-20261211.sarif` (640 findings, score 13 — expected). **2026-12-14 re-sync:** standalone `7446396` v2.0.1 (84 commits incl. breaking v2.0.0; 833/833 both sides; plugins migrated to `.mjs`); ops rebuilt, doctor all-pass, SARIF `p0-baseline-20261214.sarif` (699 findings, score 13) |

---

## I1 — CADRE ecosystem integration

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| I1.1 | Umbrella `registry.md` — DarkAI lab shipped | [x] | 2026-07-07 | `CADRE/docs/internal/registry.md` | |
| I1.2 | `ecosystem-organization.md` — tier 3 + CHECKLIST pattern | [x] | 2026-07-07 | `CADRE/docs/internal/ecosystem-organization.md` | |
| I1.3 | `DOC-MAP.md` + `ACTIVE.md` DarkAI rows current | [x] | 2026-07-07 | `CADRE/docs/internal/` | |
| I1.4 | Plan 12 row in umbrella `roadmap.md` / `roadmapv2.md` (if missing) | [x] | — | `CADRE/docs/internal/roadmapv2.md` | light cross-link only |
| I1.5 | CADRE-Strike guardrails cross-ref when Strike integrates AI steps | [x] | — | `CADRE/docs/internal/integrations/red-strike.md` | Item #107 pattern |
| I1.6 | ASF Triage / EX-48 alignment doc (main CADRE vs DarkAI triage) | [x] | — | `docs/D0-forensics-evidence-model.md` | sister-tool, not duplicate |
| I1.7 | P10: create `OU=DarkAI` + service account on `cadre.local` | [x] | — | `CADRE/ansible/` or manual | capstone prerequisite |
| I1.8 | Ansible role for DarkAI ops on provisioning VM (optional) | [x] | — | `docs/D0-plan.md` | deferred — docker-first |

---

## N0 — Open decisions (from `docs/N0-decisions-log.md`)

| ID | Topic | Status | Owned by | Options / notes |
|----|-------|--------|----------|-----------------|
| N0.1 | Private GitHub remote | [x] | User | create when ready; local commits exist |
| N0.2 | LLM API vs Ollama (D0-07) | [x] | User | stub default; DeepSeek/MiMo via `OPENAI_BASE_URL` |
| N0.3 | ELK vs Loki long-term (D0-09) | [x] | User | docker v1 uses Loki profile; ELK = main CADRE .50 |
| N0.4 | Gitea vs GitLab for P7 (D0-13) | [x] | User | Gitea shipped in compose |
| N0.5 | Linux host for compose (D0-12) | [x] | User | Windows Docker Desktop is current path |
| N0.6 | Capstone AD OU path | [x] | 2026-07-07 | D0-14 resolved — `OU=DarkAI,DC=cadre,DC=local` |

---

## V1 — VM fallback track (deferred — D0-10)

> Revisit only if Docker track is abandoned or capstone needs full `darkai.local` forest.

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| V1.1 | vmnet4 `192.168.79.0/24` spec written | [x] | 2026-06-29 | `docs/lab-network-setup.md` | |
| V1.2 | D0-plan §4 VM topology documented | [x] | 2026-06-29 | `docs/D0-plan.md` §4 | |
| V1.3 | Configure vmnet4 on host | [~] | — | VMware | deferred — N/A while docker v1 active |
| V1.4 | Create ops01 + llm01 VMs | [~] | — | `docs/lab-network-setup.md` | deferred — superseded by containers |
| V1.5 | Host RAM ≥32 GB for concurrent VMs | [~] | — | D0-plan §9 | deferred — N/A docker v1 |
| V1.6 | GPU passthrough to llm01 (D0-08) | [~] | — | `docs/N0-decisions-log.md` | deferred — N/A docker v1 |
| V1.7 | agent01 + infra01 VMs | [~] | — | `docs/D0-plan.md` | deferred — compose profiles replace |
| V1.8 | dc01 `darkai.local` forest (full capstone) | [~] | — | `docs/D0-plan.md` P10 | deferred — optional vs cadre.local bridge (D0-14) |

---

## O — Cross-cutting docs & repo hygiene

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| O.1 | `SESSION.md` cold-start + changelog | [x] | 2026-07-07 | `SESSION.md` | |
| O.2 | `docs/D0-plan.md` status banner current | [x] | 2026-07-07 | `docs/D0-plan.md` | |
| O.3 | `README.md` layout + quick start | [x] | 2026-07-07 | `README.md` | |
| O.4 | Phase READMEs + `phases/README.md` | [x] | 2026-07-07 | `phases/` | study pointers — not checklist items |
| O.5 | `apps/chatbot/README.md` | [x] | 2026-07-07 | `apps/chatbot/README.md` | |
| O.6 | `.cursor/rules/project-context.mdc` | [x] | 2026-07-07 | `.cursor/rules/` | |
| O.7 | Umbrella commits for registry + ecosystem doc | [x] | — | `CADRE` repo | pending user commit |
| O.8 | This `CHECKLIST.md` created | [x] | 2026-07-07 | repo root | |
| O.9 | `README.md` + `SESSION.md` link to CHECKLIST | [x] | 2026-07-07 | repo root | |
| O.10 | Docker-primary doc sweep (stale VM refs) | [x] | 2026-07-07 | README, SESSION, D0-plan, lab-network-setup, boundary | |
| O.11 | Pre-flight doc-freshness sweep | [x] | 2026-07-07 | `deployv1_plan.md`, `INSTALL.md`, `D0-plan.md §5`, `detection-gap-report.md` | profiles list, FAQ ports, phase one-liners (P4/P6/P7/P8 + Gitea + P13), gap-candidate events |
| O.12 | Second review: OpenAI shim FastAPI binding + doc/table fixes | [x] | 2026-07-07 | `apps/chatbot/app.py`, `deployv1_plan.md`, `CHECKLIST.md` summary | shim used missing `Request` import → 422; fixed with Pydantic body model |
| O.13 | Release readiness action plan closed and documented | [x] | 2026-07-11 | archived locally | Step 0–5 statuses completed; scoped public-release readiness marked complete — superseded in part by the 2026-12-11 G2 scrub + hygiene (see SESSION §3) |

---

## A — Adhoc backlog (future items)

> Add rows here for one-off lab work (new vulnerable app, course-driven tooling, integration spikes).  
> **Do not** track study exercises here — use `D0-learning-exercises.md` checkboxes.

| ID | Item | Status | Done | Owned by | Notes |
|----|------|--------|------|----------|-------|
| *(none yet)* | — | — | — | — | Next ID: **A.1** |

**Template (copy when adding):**

```markdown
A.1 | Short title | [x] | — | path/to/doc | Why it matters |
```

---

*Study curriculum: `docs/D0-learning-exercises.md` (235 incl. EX-P0-030b, measured) + `docs/D0-forensics-exercises.md` (16) = 251. This checklist tracks **lab engineering** only.*


