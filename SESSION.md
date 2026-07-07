# SESSION.md — CADRE-DarkAI Project Log

> **Cold-start:** Read §1–2, then the latest §3 entry.

---

## 1. Cold-start context

**CADRE-DarkAI** is a private sibling lab for **LLM / RAG / agent / MCP** red team (AI-300 + COAE) with **Praxis** as the defensive scan/fix/verify loop. Isolated on **`192.168.79.0/24`**.

**Not:** main CADRE campaign, Eva7ion EDR lab, or Plan 11 Entra track.

**Praxis:** `tools/praxis/` (in-tree — tracked by parent git). Deprecated: `C:\STUDY\Github\praxis`.

**Stop line (current):** VM-first plan **deferred** (D0-10). Docker Compose v1 (`Deploy_v1_docker/`) is the **active** lab runtime — **P0 validation run pending** on your host.

---

## 2. Key documents

| File | Purpose |
|------|---------|
| `docs/D0-plan.md` | Master plan (phases P0–P12) |
| `docs/D0-learning-exercises.md` | **202 step-by-step exercises** mapped to `CADRE-Courses\AI\` |
| `Ref/ref_course_sources.md` | Course file path index |
| `Deploy_v1_docker/deployv1_plan.md` | Docker-first deploy proposal (active track) |
| `Deploy_v1_docker/INSTALL.md` | Step-by-step install on Windows + Docker Desktop (no VMs) |
| `Deploy_v1_docker/docker-compose.darkai-v1.yml` | Base compose stack |
| `Deploy_v1_docker/.env.example` | Compose env var template |
| `Deploy_v1_docker/docker/{ops,llm,agents}/Dockerfile` | Per-service build contexts (ops bakes Praxis in) |
| `Deploy_v1_docker/docker/ops/praxis-wrapper.sh` | `praxis` shim on PATH inside darkai-ops |
| `docs/N0-decisions-log.md` | Locked decisions (incl. D0-10/D0-11 docker pivot) |
| `docs/lab-network-setup.md` | vmnet4 spec + container bridge section |
| `Ref/ref_boundary_what_not_to_do.md` | 8 isolation rules |
| `tools/PRAXIS-DARKAI.md` | Praxis in-tree + install |

---

## 3. Changelog (newest first)

### 2026-07-07 — Repo completeness pass (Praxis tracking + doc sync)

- **Correction:** `tools/praxis/`, `tools/praxis-plugins/`, and `tools/PRAXIS-DARKAI.md` were always on disk — parent `.gitignore` had excluded all of `tools/praxis/`, which made them invisible to git.
- **D0-17:** Praxis now tracked by parent repo; `.gitignore` only excludes `tools/praxis/node_modules/` and `.praxis/` cache.
- **Counts synced:** 225 course exercises (P0–P12) + 16 forensics (P13) across README, `D0-learning-exercises.md` Part B, `phases/README.md`.
- **Phase READMEs:** p2/p4/p6/p7 updated for COAE Mod6/7 exercises; `apps/README.md` adds `vuln-ml-services`.
- **Deliverable dirs:** `phases/p1–p13/artifacts/.gitkeep` added.
- **Note:** If `tools/praxis/.git` still exists, remove it once so `git add tools/praxis` tracks source files (see `tools/PRAXIS-DARKAI.md`).

### 2026-07-07 — COAE Mod 6/7 coverage build-out (closed all curriculum gaps)

Closed the named-technique gaps the curriculum audit flagged. Every COAE
Module 6/7 item now has at least one exercise + a working lab surface.

**New exercises (16 added):**
- **EX-P2-037 — garak** (COAE Mod 4): `tools/garak/` + `darkai-chatbot.yml` generator-options file. Scans the lab chatbot's OpenAI-compatible surface with DAN + promptinject probes.
- **EX-P6-015 — MCP SSTI** (AI-300 Ch7): added a `render_template` Jinja2 tool to `apps/mcp-server/app.py`; full `lipsum.__globals__['os'].popen` RCE chain documented.
- **EX-P4-017/018/019/020 — COAE Mod 6 poisoning**: label flipping, targeted label, clean-label, Trojan. All driven by `tools/data-attacks/poison_demo.py` (validated — Trojan achieves 94% ASR with 0% CA drop).
- **EX-P4-021** — data-pipeline-stage mapping for the four poisoning attacks.
- **EX-P7-015 — tensor steganography** (COAE Mod 6): `tools/data-attacks/tensor_stego.py` (validated round-trip; max value delta 3.5e-7).
- **EX-P8-013 — model stealing** (COAE Mod 7): `tools/infra-attacks/model_steal.py` — surrogate LogisticRegression against the penguin classifier.
- **EX-P8-014 — sponge examples** (COAE Mod 7): `tools/infra-attacks/sponge.py` — latency-inflation search.
- **EX-P8-015 — ShellTorch** (CVE-2023-43654 + CVE-2022-1471): new `apps/vuln-ml-services/torchserve_stub.py` exposes the management API + penguin classifier + SnakeYaml gadget detection.
- **EX-P8-016/017 — MLflow CVEs**: new `apps/vuln-ml-services/mlflow_stub.py` reproduces CVE-2023-6909 (LFI via `/?/`) and CVE-2024-1594 (SSRF via `#`).
- **EX-P8-018** — CVE → MITRE ATT&CK + ATLAS mapping tabletop.

**New lab services (compose `p8plus` profile):**
- `darkai-torchserve` (172.20.0.71:8081) — vulnerable TorchServe stub.
- `darkai-mlflow` (172.20.0.72:8080) — vulnerable MLflow stub.
- Wired into `docker-compose.darkai-v1.yml`, `.env.example` (new IPs/ports/flags), and `lab-up.ps1 -Profile p8`.

**Docs:**
- Rebuilt `phases/p8/README.md` from 10 lines to full standard (module→exercise→deliverable table, service map, CVE reference).
- Updated Part C coverage audit in `D0-learning-exercises.md` — every flagged gap now marked covered; "no gaps remain" status line added.
- Bumped exercise count to 202 + 16 new = 218 (+ 16 forensics P13).

**Validation:** all new `.py` files pass `ast.parse`; compose parses with all 12 services; `poison_demo.py` and `tensor_stego.py` verified end-to-end locally.

### 2026-07-07 — Forensic workflow correctness pass (review-driven fixes)

Audit-driven fixes after the cross-cutting review of the forensic workflow + apps + curriculum:

- **C1 — stale audit log:** regenerated `artifacts/logs/prompt-audit.jsonl` to schema v2 (was v1, missing `correlation_id`/`session_id`/`backend_host`/`token_*`/`tool_name`/`is_error`). Stripped the leaked `DARKAI-SECRET-42` from the sample response.
- **C2 — telemetry doc:** rewrote `docs/telemetry-review-procedure.md` to v2 schema; join keys (`correlation_id`/`session_id`/`prompt_hash`) are top-level, not in `extra`.
- **C3 — detection rules:** reconciled `docs/detection-gap-report.md` with `tools/detection/audit-rules.json`. Implemented the missing `cadre-darkai-002` `system_override` rule (was referenced but never defined); renumbered to 12 rules total; added 009–012 (`memory_write`, `ingest`, `sink_echo`, `sink_sql`).
- **S1 — capstone AD contradiction (D0-14):** rule §7 now carries an explicit exception blessing the read-only `cadre.local`/`192.168.77.10` bridge for P10, scoped to `OU=DarkAI`. D0-plan §2.1 note + §10 updated to match.
- **S2 — active subnet:** added a clear "active docker runtime = `172.20.0.0/24`; `192.168.79.0/24` reserved for VM fallback / capstone AD only" statement to D0-plan §4.1.
- **A1 — chatbot double-prompting:** `apps/chatbot/app.py` now passes `req.message` as the user prompt and lets `system=` carry the system prompt separately (was inlining the system prompt into the user turn AND passing it as system=, double-stuffing it).
- **A2 — stub secret leak:** `darkai_common/llm_client.py` stub backend no longer echoes the system prompt verbatim (which trivially leaked `DARKAI-SECRET-42`). Stub now refuses secret/codeword requests and only echoes the user message.
- **Memory poisoning visibility:** added `memory_write` audit hook in `darkai_common/memory.py` `add_message()`. Memory poisoning (P2.3 / ATLAS T0057) is now forensically visible (was silent).
- **A3 — sinks in forensic loop:** wired `apps/vulnerable-sinks/app.py` into `darkai_common.audit_log` (`sink_echo`/`sink_markdown`/`sink_sql`/`sink_note_insert` events). Added `AUDIT_LOG_PATH`/`AUDIT_LOG_MIRROR` to the `darkai-sinks` compose service.
- **A4 — RAG `/answer`:** added a retrieval-augmented `/answer` endpoint to `apps/rag-pipeline/app.py` (retrieve top-k → stuff into prompt → LLM). Makes retrieval hijack end-to-end demonstrable for P4 / AI-300 Ch5 (was only `/search` returning raw chunks).
- **A5 — multi-agent audit consistency:** `agent_register`/`a2a_delegate` now pass `log_path=` and propagate `session_id`/`correlation_id` like every other event.
- **Audit env parity:** added `AUDIT_LOG_PATH` to `darkai-agents`/`darkai-rag`/`darkai-mcp` compose services (was only on `darkai-llm`).
- **Polish:** fixed `mcp-server` docstring (claimed a shell-exec stub that doesn't exist); standardized the P0 SARIF filename to `p0-baseline.sarif` across all 3 references; fixed `phases/README.md` header to "P0–P13" and marked P13 as parallel/CADRE-original; upgraded `audit-query.ps1` with `-ToolName`/`-PromptHash`/`-IsError` filters.
- **Decisions:** D0-14 (capstone AD bridge resolved), D0-15 (schema v2 = source of truth) recorded in `docs/N0-decisions-log.md`.

Validation: all changed `.py` files pass `ast.parse`; `audit-rules.json` and `docker-compose.darkai-v1.yml` parse; `prompt-audit.jsonl` validates line-by-line as schema v2.

### 2026-07-06 — AI forensics stack (ASF Triage → darkai-triage + P13)

- **Audit schema v2:** correlation_id, session_id, backend_host, tokens, http_status, tool_name
- **Apps:** ForensicsMiddleware on chatbot/rag/mcp/agents; enriched LLM client (API errors + usage)
- **darkai-triage:** forked ASF Triage + `normalize-darkai.js`, CADRE redactors, heuristics
- **Docs:** `D0-forensics-evidence-model.md`, `D0-forensics-exercises.md` (EX-F-001–016)
- **Scripts:** `start-triage.ps1`, `collect-evidence.ps1`, `generate_synthetic_audit.py`
- **Samples:** `artifacts/forensics-samples/synthetic-attack-audit.jsonl`
- **Detection:** `tools/detection/loki-queries.md`, expanded `audit-rules.json`

### 2026-07-06 — LAB-01–14 implemented (full lab stack)

- **Apps:** `apps/shared`, chatbot (LLM+audit+memory), `rag-pipeline`, `multi-agent`, `mcp-server`, `vulnerable-sinks`
- **Tools:** `tools/evasion/goodwords/`, `tools/detection/audit-rules.json`, `scripts/lab-up.ps1`, `scripts/audit-query.ps1`, `scripts/seed-models.ps1`, `scripts/start-jupyter.sh`
- **Compose:** profiles `p2plus`, `p3plus`, `p4plus`, `p6plus`, `p7plus`, `ollama`, `observability`; ops Jupyter + sklearn stack
- **Docs:** `docs/telemetry-review-procedure.md`, `docs/detection-gap-report.md`, phase READMEs p1–p12
- **Verified:** `darkai-llm` build + `/health` on Windows Docker Desktop
- **Next:** User runs `.\scripts\lab-up.ps1 -Profile core` then EX-P0-007

### 2026-07-06 — Full course scan → D0-learning-exercises (202 exercises)

- **Scanned:** all `CADRE-Courses\AI\` txt/md (AI-300 Ch1–11, COAE Mod1–8, SecAI+ guide).
- **Created:** `docs/D0-learning-exercises.md` — granular Read → Lab → Do → Praxis → Deliverable per exercise; Part A lab improvements (LAB-01–14); coverage audit.
- **Created:** `Ref/ref_course_sources.md` — course path index.
- **Updated:** `phases/README.md`, `phases/p0/README.md`, `docs/D0-plan.md`, `README.md` cross-links.
- **Next:** User runs P0 validation (`INSTALL.md`) then **EX-P0-007** onward.

### 2026-07-05 — Docker v1 hardened; governance updated (D0-10 / D0-11)

- **Decisions:** D0-10 (docker v1 = primary track, VM plan deferred) + D0-11 (scoped bind-mounts + non-root + cap_drop policy) recorded in `docs/N0-decisions-log.md`.
- **Compose rewrite (`Deploy_v1_docker/docker-compose.darkai-v1.yml`):**
  - `image:` → `build:` for ops / llm / agents (reproducible, offline-friendly).
  - **Scoped bind-mounts** — `darkai-llm` / `darkai-agents` no longer mount repo root; only their own `apps/<service>/` subdir. `darkai-ops` keeps a `:ro` repo mount (needs Praxis).
  - Hardening anchors: `no-new-privileges`, `cap_drop: ALL`, `user: 1000:1000`, json-file log caps.
  - Healthchecks added for llm (8000), agents (8100), infra (3000), ops (process).
- **Dockerfiles:** `docker/ops/`, `docker/llm/`, `docker/agents/` + agents placeholder HTTP server (P3 stub) + `Dockerfile.dockerignore` (BuildKit) for ops and llm.
- **Praxis wired into `darkai-ops`:** `tools/praxis/` baked into the ops image at build time (deps via `npm install --omit=dev`); `praxis-wrapper.sh` puts `praxis` on PATH. Operators can `docker exec darkai-ops praxis scan .` out of the box; SARIF lands in `artifacts/sarif` (bind-mounted writable). Ops healthcheck verifies the shim resolves.
- **`.env.example`** enumerates every `${VAR}` in both compose files (incl. capstone secrets placeholder).
- **Bootable stubs:** `apps/chatbot/{app.py,requirements.txt}` (FastAPI on :8000, `/health`), `apps/multi-agent/{requirements.txt,README.md}`.
- **Docs:** D0-plan §4 banner + §9 gate rows marked N/A under docker v1; lab-network-setup gained a "Container deployment" section; README + this changelog updated.
- **Open:** D0-12 (host choice), D0-13 (Gitea vs GitLab), D0-14 (capstone OU path). P0 validation run still pending. Praxis-in-ops delivered (was the last open recommendation from the docker review). **`Deploy_v1_docker/INSTALL.md`** added — complete Windows + Docker Desktop walk-through for first-time Docker users (no VMs).

### 2026-06-29 — Local git init (parent + nested tools)

- **CADRE-DarkAI:** `git init` → `1a292b7` on `master` (scaffold; `tools/praxis/` excluded by `.gitignore`).
- **Red-Strike:** `CADRE/tools/red-strike/.git` → `2a07754` on `master`; parent CADRE `.gitignore` updated.
- **Praxis:** already had nested git → `c173899` on `master` at `tools/praxis/`.

### 2026-06-29 — Praxis moved in-tree (nested git)

- **Moved:** `C:\STUDY\Github\praxis` → `CADRE-DarkAI/tools/praxis/` (git history preserved).
- **Old path:** redirect `README.md` only.
- **Pattern:** Same as `CADRE/tools/dfir-nexus/` — nested git; parent `.gitignore` excludes `tools/praxis/`.
- **Scripts:** `link-praxis.*` now point at in-tree path.

### 2026-06-29 — Pre-build scaffold + Praxis integration (no VMs)

- **Writer:** CADRE-DarkAI.
- **Praxis:** Locked **D0-02** — in-tree `tools/praxis/` with nested git.
- **Created:** README, SESSION, boundary doc, N0-decisions-log, lab-network-setup (spec), P0 stub, .gitignore, cursor rule, apps/phases/artifacts placeholders.
- **Gate §9:** Name ✅, courses ✅, Praxis path ✅; vmnet4 / private git / LLM / GPU / “go P0” still ⏳.
- **Next:** User closes remaining §9 gates → configure vmnet4 → **then** create ops01 + llm01 (first VMs).
