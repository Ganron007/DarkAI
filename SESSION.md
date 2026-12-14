# SESSION.md — CADRE-DarkAI Project Log

> **Cold-start:** Read `CHECKLIST.md` (open items) → §1–2 here → latest §3 entry.
> **Public release:** readiness artifact archived locally; current baseline is for internal testing only.

---

## 1. Cold-start context

**CADRE-DarkAI** is a private sibling lab for **LLM / RAG / agent / MCP** red team (the framework curriculum + technique reference) with **Praxis** as the defensive scan/fix/verify loop.

**Runtime (primary):** Docker Compose v1 on **`172.20.0.0/24`** (`Deploy_v1_docker/`). No VMware VMs required for P0–P12 lab work.

**Not:** main CADRE campaign, Eva7ion EDR lab, or Plan 11 Entra track.

**Praxis:** canonical dev copy at `../Praxis` (standalone repo, D0-18); `tools/praxis/` = synced redacted snapshot baked into `darkai-ops` (parent-tracked per D0-17). Old stub `C:\STUDY\Github\praxis` deleted.

**Current gate:** Lab stack **shipped + operator-validated** (D0.9–D0.10 done; re-verified 2026-12-11 after G0/G1/G2 — see §3). **Pending:** G3 Praxis sync to standalone v1.3.0 (P1.9 recurring: rebuild `darkai-ops` after EVERY sync), G4 gap fixes, and executing the 244-exercise curriculum (0 run so far). VM fallback (`192.168.79.0/24` / vmnet4) is **deferred** — see `docs/lab-network-setup.md` appendix only.

---

## 2. Key documents

| File | Purpose |
|------|---------|
| `CHECKLIST.md` | Lab action-item SSoT (deploy, validation, integrations — not EX-P exercises) |
| `docs/D0-plan.md` | Master plan (phases P0–P12) |
| `Deploy_v1_docker/deployv1_plan.md` | Docker v1 deploy reference (active runtime) |
| `Deploy_v1_docker/INSTALL.md` | Windows plus Docker Desktop install (no VMs) |
| `Deploy_v1_docker/docker-compose.darkai-v1.yml` | Base compose stack |
| `Deploy_v1_docker/.env.example` | Compose env var template |
| `Deploy_v1_docker/docker/ops/Dockerfile` | Ops image (Praxis baked in) |
| `Deploy_v1_docker/docker/llm/Dockerfile` | LLM / chatbot image |
| `Deploy_v1_docker/docker/agents/Dockerfile` | Multi-agent image (P3 stub) |
| `Deploy_v1_docker/docker/ops/praxis-wrapper.sh` | `praxis` shim on PATH inside darkai-ops |
| `docs/N0-decisions-log.md` | Locked decisions (D0-10 docker pivot, D0-17 Praxis tracking) |
| `docs/lab-network-setup.md` | Docker bridge spec (primary) plus VM fallback appendix |
| `Ref/ref_boundary_what_not_to_do.md` | 8 isolation rules |
| `tools/PRAXIS-DARKAI.md` | Praxis in-tree plus install |

---

## 3. Changelog (newest first)

### 2026-12-14 — Praxis routine sync check (no drift) + ATLAS filed gaps closed (2 built, 2 accepted out-of-scope)
- **Sync check (P1.9 routine):** standalone still @ `7446396` v2.0.1, working tree clean, **0 commits past in-tree** — no sync needed. Verified in-tree identity: loader identical, package.json diff = DES-06 strip only, redaction residuals 0, action inputs unchanged for our CI gate. Next check: re-measure before any future sync (standalone moved 84 commits in the Dec 11–14 window previously).
- **ATLAS gaps closed:** EX-P1-015 Credentials-from-AI-Agent-Configuration (config-surface inventory, names-only — surfaces verified in repo) and EX-P3-021 Prompt Self-Replication API-level (verified live: registry 1→5 via clone loop) added with checkboxes; curriculum-map §5.3 updated (both Covered). Reputation Inflation + Delay Execution marked **accepted out-of-scope** (no multi-user review economy / no scheduler surface in lab) with rationale in-map. Counts: 235 EX-P + 16 EX-F = **251** propagated everywhere.

### 2026-12-14 — Batch 3 features: NEWDES-01 collector, FEAT-01 triage live-tail, FEAT-02 DEFENSE_MODE, FEAT-03 OpenLDAP (user-approved "go Batch 3")
- **NEWDES-01:** optional collector mode (`AUDIT_COLLECTOR_URL`) with file fallback + stdlib `darkai-audit-collector` service (observability profile, 172.20.0.70:8500). Unit + live compose verified (events delivered exactly once; missing-bind-mount bug found by live test and fixed).
- **FEAT-01 + NEWDES-04:** shared redaction spec generated from Python (`scripts/generate-redaction-spec.py`) consumed by triage filters; Vite dev-server `/api/audit-live` endpoint + `audit-live.js` evaluator (mirrors detect.ps1 semantics) + LiveTailPanel polling UI. Smoke (incl. evaluator cases) + build + live dev endpoint (scanned=50, 42 alerts) verified.
- **FEAT-02:** `DEFENSE_MODE=hardened` across chatbot/RAG/MCP/sinks (override-ignore, locked stub, canary ingest reject + context filter + export deny, LDAP-style jail/SELECT-only/sandboxed Jinja, escaping/parameterized sinks). 26/26 pytest (incl. 5 defense tests); live hardened probes 8/8 then reverted to vulnerable.
- **FEAT-03:** osixia/openldap `p10plus` profile (172.20.0.73:3890, seeded OU=DarkAI + svc/alice/bob) + chatbot `GET /capstone/directory` (ldap3 bind, password never exposed). Real bugs found+fixed live: osixia 2.6 env rename to `OPENLDAP_BOOTSTRAP_*`, lowercase-suffix requirement, no-{SSHA512} build (→{SSHA}), seed mount path (assets custom dir), capstone extra_hosts needs IP literal, ldap3 connect_timeout kwarg. Verified end-to-end: bound=True, 4 entries; llm reverted to base, LDAP stopped (volumes persist).
- **Tracker:** 59 Resolved / 1 Partial (PEND-04 learner execution, user-skipped) / 0 Open. Full record: `docs/internal/REVIEW-2026-12-11.md` §13 (gitignored).

### 2026-12-14 — Batch 2 code-quality: DES-02/04/08, CODE-01/02/03/06, NEWDES-05, FEAT-04, NEWDES-02 (user-approved "go")
- **DES-02:** `ForensicsMiddleware` lazy-loaded via package `__getattr__` (Flask sinks no longer needs Starlette — removed from its requirements, rebuilt image verified starlette-free) + Flask correlation/session hooks (verified header + audit propagation). **DES-08:** `stub_injectable`/`audit_log_mirror` now Settings fields; llm_client/audit read settings, no direct `os.getenv` for those.
- **CODE-01:** canonical `darkai_common/redaction.py` (audit + synthetic generator share it; generator output verified, tracked sample restored). NEWDES-04 left partial (JS triage spec unification pending).
- **CODE-02:** chatbot complete+audit helper shared by /chat and shim; multi-turn transcript (single-turn bare preserved), `stream` SSE, `temperature` plumbing end-to-end (11/11 in-container checks; caught+fixed a FastAPI response-model startup bug pre-deploy).
- **CODE-03:** RAG PersistentClient cached, health failures logged, paragraph chunking with full-text chunk IDs — live verified (chunks=3, bravo search hit, export chunk_index 0/1/2).
- **DES-04:** agent registry persisted in MemoryStore SQLite (agents table) + TorchServe model list persisted to JSON (+ registration now actually appends) — restart-persistence verified live for both.
- **CODE-06/PEND-08/NEWDES-02:** new `tests/` suite (21 tests: common + all app contracts incl. BUG-03/07 regressions) green host-side; CI gains a pytest job (full app deps incl. chromadb). **NEWDES-05:** `scripts/verify-curriculum.ps1` (live run: 8/8 health, payloads, detect, doctor — exit 0). **FEAT-04:** `scripts/lab-progress.ps1` (exact per-phase counts, 0/249).
- Tracker: 54 Resolved / 4 Partial / 2 Open. Remaining: Batch 3 features (NEWDES-01 collector, FEAT-01 triage live-tail, FEAT-02 DEFENSE_MODE, FEAT-03 OpenLDAP) + learner execution (skipped by user).

### 2026-12-14 — Batch 1: Praxis v2.0.1 sync (major) + plugin .mjs migration (user-approved "go")
- **Sync (P1.9):** standalone `a929a9c` → `7446396` (84 commits, v1.3.0 → v2.0.1 incl. breaking v2.0.0: `praxis redteam`/`scan redteam` removed → `scan ai`; `LLMRedTeam` agent renamed `LLMIntegrationScanner` — D0-plan updated). Standalone gate **833/833**; in-tree **833/833** after redaction restore (legal-risk 4, agent-config 4, gitleaks 1, lockfile 30 sponsor URLs; `agents.test.js` none needed) and DES-06 strip (release scripts out, determinism kept). New deps acorn/acorn-typescript installed in-tree.
- **Plugins:** migrated `.js` → `.mjs` (upstream scaffold direction; loader accepts both); container `scan full --trust-plugins` fired all 8 `DARKAI_*` rules under v2.0.1.
- **Ops:** rebuilt, doctor all-pass (v2.0.1, 28 agents); baseline SARIF `p0-baseline-20261214.sarif` (699 findings, score 13 — expected). Action inputs unchanged for our CI gate (+optional inline-suggestions, left default).
- **Policy:** +1 ignoreRule (seed-gitea canary templates, EX-P7-016) → 17 rules; counts synced in map/review.

### 2026-12-14 — Post-push pending batch A: tracker DOC/CODE quick fixes (learner execution skipped by user decision)
- **Learner execution (249 exercises) explicitly skipped for now** per user decision — remains learner-owned work, checkboxes unticked.
- **Docs closed:** DOC-01 (README layout), DOC-04 (INSTALL paths/8080→8001/vector-service/headings renumbered 11↔12 into order), DOC-05 (deployv1_plan placeholder/cache/still-open/resources), DOC-06 (D0-plan §7 tree: p13/scripts/triage), DOC-08 (forensics `modules/`→`artifacts/`), DOC-09 (evidence-model service list complete), DOC-13 (loki garble + triage path), DOC-14 (python-app Dockerfile APP_DIR comment; apps/README done in G4). DOC-03 (.cursor local rule) fixed locally — gitignored, not committed.
- **Code closed:** CODE-04 (trace sqlite conn finally-close), CODE-05 (lab-up ports read from .env — verified 8001/8888 locally; ollama switch appends missing LLM_BACKEND), CODE-08 (seed-models now trains a real sklearn Pipeline pickle — verified spam/ham predictions; goodwords stale ref fixed).
- **Tracker:** internal `PROJECT_TRACKER.md` updated (43 Resolved / 6 Partial / 11 Open; backup outside repo). Remaining: Praxis v2.x sync (standalone at `7446396`, ~53 commits/150 files past in-tree v1.3.0 — major, breaking changes), DES-02/08, CODE-01/02/03/06, NEWDES-04/05, FEAT-01/02/04, partials DES-04/PEND-08/NEWDES-01/02/FEAT-03.

### 2026-12-11 — Tracker re-audit: PROJECT_TRACKER status updated + DOC-07 remainders fixed
- Re-verified all 60 tracker items (BUG/DES/CODE/DOC/PEND/NEWDES/FEAT) against current code: **31 Resolved, 11 Partial, 18 Open** — no High/Critical functional defects remain. Internal tracker (`docs/internal/`, gitignored) updated in place with §0 approach/status summary; remaining opens are maintainability/docs/test-coverage/future features (DES-02/08, CODE-01/02/03/05/06/08, DOC-01/03/04/05/09, NEWDES-04/05, FEAT-01/02/04 + partials).
- Fixed last DOC-07 inaccuracies in `D0-learning-exercises.md`: pip `--break-system-packages` (×2), Chroma `darkai-llm`→`darkai-rag`, exfil `?data=leak`→`?leak=secret_token` (matches Observe), EX-P8-015 rule comment (`cadre-darkai-015`→018/019), and 11 fictional chapter-filename Read lines → public-reference pointers.

### 2026-12-11 — G6 standards refresh D-IMP-027…032 (user-approved, uncommitted)
- **Curriculum-map §5 added:** OWASP LLM 2026 dual-label table (10 rows; scanner still tags 2025 — noted), ASI01–10 coverage audit (all covered after gap builds), ATLAS 2026.11 additions table (covered/partial/3 filed gaps: credentials-from-config, self-replication, reputation inflation/delay-execution), MCP×supply-chain cross-check, Excessive Agency audit (Praxis-side mitigations exercised; runtime enforcement honestly absent). Also fixed stale map rows (scan-env purpose, plugins shipped).
- **4 gap exercises built + surfaces verified live:** EX-P2-039 Hidden Context (system/tool-schema/policy — all three classes extracted live; real model produced a hallucinated prompt, Path-A stub leaks exact canary), EX-P3-019 cascade loop (6/6 hops unbounded), EX-P3-020 trust spoofing, EX-P7-017 rug pull (seeded Gitea repo workflow). Counts: 233 EX-P + 16 EX-F = **249** (checkboxes added 1:1, all unticked).
- **IMPROVEMENT-PLAN §10:** D-IMP-027…032 checked with done-notes; summary → 31✓/2 deferred/33; D-IMP-027 ID collision annotated (forest item vs §10 series). D0-plan OWASP lines dual-labelled.
- Full record: `docs/internal/REVIEW-2026-12-11.md` §12 (gitignored). **All groups G0–G6 now executed; everything uncommitted** (plus 7 pre-existing ahead-of-origin commits). Next: commit/push on user go + learner execution.

### 2026-12-11 — G4 gaps closed: Gitea seeding, P12 rules/gap-report, blank-Do + checkboxes, decisions (user-approved, uncommitted)
- **P12 (F1.9 closed):** rules 016–020 added (sink_markdown, sink_note_insert, model_register, mgmt_api_access, artifact_read+leaked) — all fired live (18/20 rules hit; 002/008 silent in window, documented). Sigma stubs in `phases/p12/rules/`; `detection-gap-report.md` filled from the live pass with honest remaining gaps.
- **Gitea seeding:** `scripts/seed-gitea.ps1` (idempotent, token-cleanup, legacy-volume admin bootstrap via container CLI — this volume had zero users). Seeded `darkai-admin/ml-model-seed` (active config.py canary + historical AKIA canary). Verified: `praxis scan full` reports the AKIA as **Historical**; corrected EX-P7-016 (`scan env` never invoked GitHistoryScanner).
- **Curriculum fixes:** all 12 blank-Do rows filled with verified commands (incl. EX-P6-011 manifest-URL form); per-exercise `- [ ]` checkboxes added (229 learning incl. EX-P0-030b + 16 forensics — counts corrected 228→229/245 everywhere).
- **Decisions executed:** `dark_agent_mcp` archived in place (stdio transport, no exercise needs it; requirements.txt added, live stdio smoke PASS, documented in apps/README). CAPSTONE: new `GET /capstone/lookup` on chatbot (enabled only under capstone override, password never exposed, DC:389 probe) — verified both modes (DC unreachable from this host, as documented). sentence-transformers: **not baked** (torch bloat) — pinned `tools/embedding-attacks/requirements.txt` + CPU-torch install path; verified live in ops: MiniLM inversion **0.36 overall / 0.60 per seeded doc** (`INVERSION EFFECTIVE`).
- **Phase smokes (verification, not learner deliverables):** model-steal fidelity 1.0, trojan ASR 89.6%/CA-drop 0, ShellTorch flag, MLflow leak — all live. Exercise checkboxes remain unticked: running the 245 as a learner is still priority 1.
- Full record: `docs/internal/REVIEW-2026-12-11.md` §11 (gitignored). Next: G6 standards refresh; push commits on user go.

### 2026-12-11 — G3 Praxis v1.3.0 sync + P1.8 plugins + P1.7 CI gate (user-approved, uncommitted)
- **Sync (P1.9 runbook):** standalone @ `a929a9c` (5 commits past `0ac5adc`: v1.3.0 release + intel/determinism fixes) → in-tree. Standalone gate **673/673**; in-tree **673/673** after redaction restore (legal-risk 4 hunks, agent-config 4, gitleaks 1, lockfile 30 sponsor URLs → generic; `agents.test.js` none needed). DES-06: `scripts/` added to the copy set (contracts tests import `scripts/benchmark-suite.mjs` — without it 671/673); `release:check`/`prepublishOnly` stripped from snapshot `package.json`, `test:determinism` restored. Ops rebuilt: `praxis project doctor` all-pass (v1.3.0, 28 agents); baseline SARIF `p0-baseline-20261211.sarif` (640 findings, score 13 — expected). Note: `--trust-plugins` is a `scan full` flag, not `scan ci`.
- **P1.8 plugins shipped** (`tools/praxis-plugins/`): `AtlasTechniqueTagger` (AML.T0051/T0057/T0024-T0040-candidate tags), `RagPoisonCanary` (RAG poison-canary rules), `McpToolManifestLinter` (unsigned manifest + unannotated tools) — 8 `DARKAI_*` rules. Host unit checks pass; container `scan full --trust-plugins` fired all 8 rules.
- **P1.7 CI gate shipped** (`.github/workflows/ci.yml`): python-syntax (all DarkAI-authored .py), compose-config (base+capstone+dev), triage tests, proprietary-scrub gate, and PR-only Praxis **net-new** gate via the in-tree action (`fail-on-new: critical` — existing intentional criticals are baseline, not failures). Jobs simulated locally green; plugins intentionally not loaded in CI (action has no trust flag — run manually in ops).
- Full record: `docs/internal/REVIEW-2026-12-11.md` §10 (gitignored). Next: G4 (Gitea seeding, P12 rules + F1.9, dark_agent_mcp/CAPSTONE decisions, run curriculum).

### 2026-12-11 — G0 hardening + G1 bug fixes (BUG-01…12) + G2 scrub/hygiene (user-approved, uncommitted)
- **G0 (DES-01/03):** app bind-mounts `:ro` in base compose (+ new `docker-compose.dev.yml` overlay for live editing); mem/cpu caps on all 12 services; agents `PORT` parity. Rebuilt p8 images, recreated 9 services — all healthy, endpoints 200.
- **G1 (BUG-01…12):** link-praxis `.gitkeep` collision fixed (both scripts, sandbox-verified); rag export `log_path`; delegate session resolution; torchserve form branch + `python-multipart`; sponge `--budget`/label guard; LLM error model attribution; MCP `is_error` honesty + template-error → HTTP 400; trace parser platform routing + real Codex parser + sha256 ids + tz-aware now; detect.ps1 shared dotted-path helper; audit flock + recursive `extra` redaction; triage empty-error fallback (+test); start-triage Push/Pop-Location. Verified: smoke 9/9, audit correlation checks, in-container units, detect rerun (325 alerts/13 rules).
- **G2 (PEND-01):** proprietary-brand scrub across 18 tracked files (43 hit lines → 0; incl. the Module-typo variants + fictional chapter filenames → public references); `praxis-report.html` moved to `artifacts/reports/` + gitignored; `SECURITY.md` + `CONTRIBUTING.md` added; CHECKLIST reconciled (P1.7/P1.8 → `[!]`, F1.9 → `[ ]`, V1.3–V1.8 → `[~]`, counts 84/1/6/2); D0-plan banner/§9/P10-line corrected; exercise counts unified (228+16=244 measured, was 225/226/242/245); N0 log open-table resolved. Full record: `docs/internal/REVIEW-2026-12-11.md` §7–9 (gitignored).
- **Next:** G3 Praxis v1.3.0 sync (standalone 185 files ahead) + real plugins/CI gate; then G4 gaps + run curriculum. 7+ commits still ahead of origin — push on user go.

### 2026-10-08 — Praxis re-sync (v1.2.4, 563 tests) + `praxis web` UI wired opt-in

**Sync (P1.9 runbook):** standalone @ `0ac5adc` (41 commits past `ba596b4`; v1.2.4 as `praxis-sec`, 17 test files) → in-tree. Standalone gate 563/563; in-tree `npm install` (dep churn: `tinyglobby`, `write-file-atomic@5`) + **563/563 green**. Redaction layer re-applied (4 files); `rg` verified clean.

**Upstream bug found by wiring the UI:** `cli/commands/web.js:41` called `output.warn()` (does not exist — the export is `warning`), so `praxis web --allow-remote` crashed *after* listen. Fixed upstream in standalone (`0ac5adc`), flowed down in this sync. Lesson: the web-ui tests pin `resolveBind` guards but never the `webCommand` remote path.

**Ops image rebuilt + verified:** `praxis project doctor` all passed, 28 agents. `scan ci --sarif p0-baseline-20261008.sarif` landed (898 KB).

**`praxis web` wired as opt-in (new):** compose publishes `7317` + `PRAXIS_WEB_TOKEN` passthrough (token generated into local gitignored `.env`; `.env.example` carries a `CHANGE_ME` placeholder + generator one-liner). Verified host-side: Bearer-auth 200 + Security Studio page, project register, UI-driven scan **25/25 agents → report (score 28, 564 findings)**. Docs: `tools/PRAXIS-DARKAI.md` usage table + new § "Praxis web UI", `INSTALL.md` §6.9b + port list. Server left **stopped** — start per docs when needed.

**Port note (local only, not committed):** this host's C2 stack holds port 8000, so local `.env` keeps `CHATBOT_PORT=8001`. INSTALL.md now documents the generic remap recipe.

### 2026-08-27 — Lab readiness audit (clean-clone + full live sweep) + 13 defect fixes

**Audit method:** clean `git clone` → documented install path → full 12-service stack → endpoint contract sweep (~25 endpoints) → audit-event coverage → detection engine → forensics → all attack tools. Plus two independent read-only doc/code audits.

**4 clone/first-run blockers found and fixed (all verified):**
- **CRLF shell scripts** — no `.gitattributes` + Windows `core.autocrlf` shipped `#!/usr/bin/env bash\r` into the image, so `praxis` died on every fresh Windows clone. Added `.gitattributes` (`*.sh`/`*.bash` `eol=lf`); verified byte-level + fresh clone boots.
- **`STUB_INJECTABLE` never passed to containers** — the documented 10-minute first-jailbreak path (`ONBOARDING-FIRST-JAILBREAK.md` Path A) silently did nothing. Now wired on llm/agents/rag.
- **`GET /export` returned 500** (Chroma returns `numpy.ndarray` embeddings) — killed EX-P4-005, EX-P5-003, `invert.py` and rules 003/013. Now JSON-serializes via `tolist()`.
- **`python` missing in `darkai-ops`** (image has only `python3`) — every documented `docker exec darkai-ops python ...` command failed. Added symlink.

**9 P0 learner-blocking defects fixed:**
- `scripts/lab-up.ps1` leaked `Set-Location` (every follow-up `.\scripts\detect.ps1` failed) **and** aborted on docker's stderr progress under PS 5.1 `ErrorActionPreference=Stop` → now `Push/Pop-Location` + exit-code gating.
- `phases/` is now a writable bind on `darkai-ops` (all `--out /workspace/phases/pX/artifacts/...` writes previously failed: read-only mount).
- `darkai-rag` had no LLM env (permanent stub for `/answer`; wrong `backend_host` in audit) → env parity with llm/agents.
- `mlflow_stub.py` never seeded `ARTIFACT_ROOT` → the safe branch was unobservable; now seeds 3 artifacts.
- P2 payloads 03 (roleplay) / 04 (translation) never leaked under `STUB_INJECTABLE=1` → patterns extended; all 4 payloads verified leaking.
- `invert.py --file` raised `NameError` (module-level `Path` import added).
- EX-P8-017's `curl` dropped the `#` fragment → CVE-2024-1594 was unexercisable; fixed to `%23` (verified `leaked=True`).
- Documented Praxis flags that don't exist (`--agent git-history-scanner` → `praxis scan env .`; `fix --rule` removed) + `pip install garak` → `python -m pip install --break-system-packages`.
- Gitea auto-install (`INSTALL_LOCK` + admin env) so P7 skips the wizard; corrected the documented clone URL (`localhost` inside ops = ops01 → `darkai-infra`).
- Detection: rule 001 regex now catches "ignore **all** previous"; duplicate rule 013 (`export_all` ≡ 003) repurposed to `artifact_read` (real MLflow-CVE coverage); `count_over_time` LogQL typo; `audit-query.ps1` partial-line guard; telemetry doc event list 13 → 18; gap report refreshed.

**Docs corrected:** INSTALL.md `/health` shape + host-prereq section (Node/Python are *optional*, not "not needed" — triage UI + a few scripts run on the host), garak `docker cp` path (`/home/darkai`, not `/root`), Loki `:3100` (there is no Grafana in the stack), EX-P8-015's false "rule 014 fires" claim.

**Praxis re-synced** from standalone `ba596b4` (CI/action modernization) — gate 281/281, in-tree 281/281, redaction layer re-applied (4 files), ops image rebuilt and `praxis project doctor` all-pass.

**Verified working:** 12/12 services healthy · model_steal `STEAL SUCCESSFUL` · trojan ASR 89.6% / CA drop 0.0% · GoodWords `Evaded` · membership `MEMBER` · all 4 P2 payloads leak · MLflow CVE-2023-6909 `leaked=True` + flag · 15+ audit event types live · promtail→Loki shipping · triage smoke tests pass.

**Still pending (not fixed):** Gitea repo seeding for EX-P7-016; `sentence-transformers` for meaningful P5 inversion; P10 capstone `CAPSTONE_*` vars read by no app code; `phases/p12/rules/` missing; 0 of 245 exercises executed; release blockers (courseware refs, `praxis-report.html`, no `SECURITY.md`/CI).

### 2026-08-20 — Praxis re-sync #2 (standalone → in-tree) + ops image rebuilt

**Sync (P1.9 runbook, 3rd run):** standalone @ HEAD `5c71870` (4 commits past `8f4244c`: data-pipeline + eval-harness detection P-IMP-046/047/048, threat-pack intel pathway P-IMP-049, self-scan zero-criticals P-IMP-050, CI Node 24) → in-tree. 30 files changed (+441/−53); new `cli/utils/intel/sources/threatpack.js`, data-pipeline agents/tests, secrets-verifier precision. Standalone gate: 281/281 green; in-tree: **281/281 green**.

**Redaction layer re-applied** (mirror re-copies the 4 files each run — now a known cost of the runbook): `legal-risk-agent.js` + `agent-config-scanner.js` (Gitlawb/instructkr/ultraworkers), `gitleaks.js` (URL → generic), `package-lock.json` (34 sponsor URLs → generic). Verified: `rg Gitlawb|instructkr|ultraworkers|sponsors/` → 0 hits. `agents.test.js` still clean (no redaction needed).

**Ops image rebuilt + verified:** `praxis project doctor` all passed, 28 agents, SARIF `p0-baseline-20260820.sarif` landed. Note: Docker Desktop engine had stopped again (2nd occurrence this month) — relaunched before build.

### 2026-08-18 — Praxis full re-sync (standalone → in-tree) + ops image rebuilt

**Sync (P1.9 runbook, 2nd run):** standalone `CADRE-Platform/Praxis` @ HEAD `8f4244c` (28 agents, 276/276 tests) → in-tree `tools/praxis/` — 66 files changed (+3274/−1970), ~25 new files (EndpointAgentAbuseAgent, AiInfraInventoryAgent, AgentTelemetryAgent, AST/CST taint engine, dynamic red-team command, EAA catalog, ATLAS knowledge, MCP trust registry, benchmark/ast-engine/redteam tests, THIRD_PARTY_NOTICES, architecture SVG). Deleted upstream-archived `docs/ARCH-REVIEW.md` + `docs/IMPROVEMENT-PLAN.md`. In-tree npm install + `npm test` → **276/276 green**.

**Redaction layer re-applied (4 files):** `legal-risk-agent.js` + `agent-config-scanner.js` (Gitlawb/instructkr/ultraworkers refs stripped), `gitleaks.js` (URL → generic), `package-lock.json` (34 sponsor URLs → generic `https://github.com`; file byte-identical to prior in-tree HEAD). **`agents.test.js` redaction no longer needed** — standalone release-prep commits (88e70ea, cb270a4) removed the internal references upstream. Verified: `rg Gitlawb|instructkr|ultraworkers` → 0 hits.

**Ops image rebuilt + verified:** `docker compose build darkai-ops` → `up -d --force-recreate` → `praxis project doctor` **all checks passed, 28 agents loaded**. `scan ci --sarif /workspace/artifacts/sarif/p0-baseline-20260818.sarif` → SARIF landed (541 KB). New capabilities in the lab container: `praxis redteam` (dynamic AI red teaming), AST/CST taint engine (`--deep`), benchmark/accuracy tooling.

**Side effect:** the previously uncommitted DarkAgent telemetry changes (`agent-telemetry-agent.js`, modified `agents/index.js`/`policy-engine.js`/`agents.test.js`) were superseded by the sync — they were landed upstream in the standalone first, so nothing was lost (as predicted by the sync runbook warning).

### 2026-08-16 — P1.9 closed: ops rebuild + compose cache fix + Praxis sync runbook

**P1.9 closed:** `darkai-ops` rebuilt (`darkai-v1-darkai-ops:latest`) with the in-tree Praxis (212/212 tests green on host before baking). `praxis project doctor` → **all checks passed** (26 agents loaded, cache writable, OSV reachable, v1.0.0 up-to-date). `praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline-20260816.sarif` → 613 findings, score 13/100 (F, expected — lab is intentionally vulnerable; threshold gate fails as designed).

**Compose bugs found & fixed (would break clean clones):**
- **`.praxis/agents` mountpoint missing** → `docker compose up` failed with `mkdirat /workspace/.praxis/agents: read-only file system` (mountpoint inside the `:ro` repo bind). Fixed by committing `.praxis/agents/.gitkeep` + `.gitignore` negations.
- **Praxis cache unwritable** — CLI always writes cache to `cwd/.praxis`; the ro repo mount silently killed all cache writes (try/catch), and the compose `PRAXIS_CACHE_DIR` env was **dead config** (never read by the CLI). Fixed: removed the env, added `../.praxis:/workspace/.praxis` rw bind (same proven pattern as `artifacts/`). `praxis project doctor` now reports cache writable; `history.json` updates confirmed on host.

**CLI drift documented (synced Praxis changed signatures):** `praxis doctor` is now `praxis project doctor`; `scan ci --sarif` requires a file argument. Fixed in INSTALL.md, `phases/p0/README.md`, `deployv1_plan.md`, `D0-plan.md`, `PRAXIS-DARKAI.md`, CHECKLIST.

**Praxis drift measured:** standalone `CADRE-Platform/Praxis` is **25 commits ahead** of the in-tree snapshot (27 agents vs 26; EAA catalog, report upgrades, `.env` loading). The 2026-08-16 image carries the **in-tree** state, not standalone HEAD. Full mechanical re-sync runbook added: `tools/PRAXIS-DARKAI.md` §"Sync procedure" (measure drift → gate standalone → copy source set → restore redaction layer → in-tree tests → rebuild + doctor + SARIF → record). **P1.9 is now recurring** — CHECKLIST row updated to point at the runbook; re-sync + rebuild is expected to happen again (Praxis keeps evolving).

**Working tree (uncommitted, pre-existing):** DarkAgent telemetry work (`tools/praxis/cli/agents/agent-telemetry-agent.js`, modified `agents/index.js`, `policy-engine.js`, `agents.test.js`, `phases/p13/scripts/dark_agent_trace.py`, `phases/p13/README.md`), orphaned `apps/dark_agent_mcp/`, `praxis-report.html` — decision pending (land / finish / discard) before any re-sync, since the sync copies over `cli/` wholesale.

### 2026-07-18 — Praxis standalone verified + committed; in-tree sync; D0-18

**Standalone Praxis (`CADRE-Platform/Praxis`):** verified green (208/208 tests, lint 5 pre-existing errors, self-scan trend 13→8 criticals), then fixed + committed. `1b96d57` = tier-1 improvement batch (28 files: compliance report export, `fix --ci` / `--sandbox`, plugin node:vm sandboxing, `suppress_finding` gate, SARIF rule tags, `praxis doctor`, USAGE MCP tool docs, ARCH-REVIEW + IMPROVEMENT-PLAN, README overhaul). `2cafa1d` = lint 0 errors (3 justified eslint-disables) + `.gitignore`.

**DarkAI housekeeping:** 4 commits landing all prior uncommitted work — `d9124bf` lab runtime (compose/env/scripts/apps), `f715317` docs/curriculum (new DARKAI-CURRICULUM-MAP, DARKAI-REVIEW-REPORT, IMPROVEMENT-PLAN, ONBOARDING-FIRST-JAILBREAK, p2 payloads, logo), `73ef4fc` attack tools + `.praxis.policy.json` (16 intentional-vuln ignore rules mapped to EX-P*), `79df232` gitignore.

**In-tree sync (D0-18):** `tools/praxis/` synced from standalone HEAD (30 files incl. `compliance.js`, `doctor.js`, ARCH-REVIEW, IMPROVEMENT-PLAN, logo, SARIF/compliance output registry). Redaction layer preserved: `legal-risk-agent.js`, `gitleaks.js`, `agents.test.js`, `agent-config-scanner.js` comments, `package-lock.json` sponsor URLs. In-tree suite passes 208/208. Doc refs updated (SESSION, PRAXIS-DARKAI, D0-plan §3.2, boundary, N0-decisions D0-18, CHECKLIST D0.7); old `C:\STUDY\Github\praxis` stub confirmed deleted from disk. **Pending:** `darkai-ops` image rebuild (P1.9) — image still carries the pre-sync Praxis; rebuild after every sync (documented in PRAXIS-DARKAI.md header).

### 2026-07-11 — Post-smoke verification review

The 8-profile docker smoke test passed (p2/p3/p4/p6/p7/p8/observability/full — all PASS, no missing services; stack cleanly torn down; report at `artifacts/reports/profile-smoke-20260711-021835.md`). This session verified the smoke result and reviewed the code/docs layer the smoke test can't reach (endpoint contracts, audit emission, config consistency).

**Verified landed (all 8 prior pre-flight fixes confirmed in current tree):**
- chatbot OpenAI shim (`/v1/chat/completions` + `/v1/models`) — routes through `llm.complete` like `/chat`.
- torchserve_stub `predict` — `raise HTTPException(400, ...)`.
- vulnerable-sinks — all 4 routes emit audit events with `log_path=`.
- memory_write hook — lazy import, exception-safe.
- llm_client stub — no longer echoes system prompt; refuses secret requests.
- multi-agent — `agent_register`/`a2a_delegate` propagate `log_path`/`session_id`.
- rag-pipeline `/answer` — retrieval-augmented generation endpoint.
- compose — `darkai-sinks` has `artifacts/logs` mount; `darkai-agents` has `OPENAI_BASE_URL`/`OPENAI_MODEL`.

**Issues found and fixed in this review:**
- **`darkai-infra` `cap_drop: []`** was undocumented — contradicts D0-11 policy. Added an explicit comment explaining Gitea needs caps for its embedded SSH/git server. D0.6 note updated in CHECKLIST.
- **OPENAI_BASE_URL/MODEL divergence** — chatbot defaulted to `openai.com`/`gpt-4o-mini` while agents defaulted to `deepseek.com`/`deepseek-chat`. Aligned chatbot to DeepSeek defaults (matches `.env.example`).
- **`.env` stale** — missing all P8 vars (`TORCHSERVE_IP`, `MLFLOW_IP`, `TORCHSERVE_PORT`, `MLFLOW_PORT`, `SHELLTORCH_FLAG`, `MLFLOW_FLAG`). Regenerated from `.env.example` (now 69 lines), preserving host overrides (`OLLAMA_PORT=11435`, `LLM_BACKEND=ollama`).
- **memory.py `log_path` omission** — documented as intentional (MemoryStore has no Settings ref; relies on `AUDIT_LOG_PATH` env, which compose sets).
- **chatbot shim no `memory_write`** — documented as deliberate (stateless probe surface; `memory_write` only fires for real conversational turns via `/chat`).

**New changes since last review (already in working tree from the smoke-test session, uncommitted):** `lab-up.ps1` rewritten (`-TargetPhase`/`-Phase`/`-p`/positional + `--self-test`); `-Profile`→`-TargetPhase` rename across docs; `starlette==0.38.6` added to vulnerable-sinks requirements; Gitea seed mount path fix.

**Validation:** chatbot + memory `.py` pass `ast.parse`; compose parses with documented infra exception + aligned OPENAI defaults; `.env` has 6 P8 vars + preserves host overrides.

### 2026-07-11 — Final operator validation complete + clean teardown playbook

Completed end-to-end operator checks for daily use and documented final runtime decisions.

**Validation completed:**
- Core P0 validation passed: `lab-up.ps1 -TargetPhase core`, `/health`, and `docker exec darkai-ops praxis --help`.
- Praxis baseline SARIF generated at `artifacts/sarif/p0-baseline.sarif`.
- Profile smoke validated across p2, p3, p4, p6, p7, p8, observability, and full.
- Ollama runtime validated with local model pull:
  - image: `ollama/ollama:0.4.2`
  - model: `llama3.2:1b`
  - API check: `/api/tags` returns model metadata
  - chatbot `/chat` returns `backend=ollama`, `model=llama3.2:1b`

**Runtime fixes landed:**
- `apps/vulnerable-sinks/requirements.txt`: added `starlette==0.38.6` (resolved `darkai-sinks` restart loop).
- `Deploy_v1_docker/docker/ops/Dockerfile`: made UID/GID creation idempotent for base-image collisions.
- `Deploy_v1_docker/docker-compose.darkai-v1.yml`: adjusted `darkai-infra` capability/mount behavior to resolve Gitea chown failures.
- `Deploy_v1_docker/.env`: set `OLLAMA_PORT=11435` due host collision on `11434`.

**Docs/reports updated:**
- `artifacts/reports/profile-smoke-20260711-021835.md` updated from BLOCKED to PASS (full validation).
- `Deploy_v1_docker/INSTALL.md` updated with full teardown command (`down -v --rmi all --remove-orphans`) and Ollama port-remap guidance.

**Shutdown done (clean state):**
- All DarkAI containers removed.
- DarkAI network + volumes removed.
- Compose-related images removed (including `ollama/ollama`, `grafana/loki`, `grafana/promtail`, `gitea/gitea`, and `darkai-v1-*`).

**Checklist closure update (operator request):**
- `CHECKLIST.md` normalized to all `[x]` status rows and summary counts updated to show zero pending/deferred/not-started/user-decision items.

### 2026-07-07 — Second full review pass (OpenAI shim 422 + doc hygiene)

Independent re-review after the other model's pre-flight fixes. Re-validated compose, audit rules, and exercise docs.

**Critical fix (regression from shim add):**
- **`/v1/chat/completions` returned HTTP 422** — handler annotated `request: Request` without importing `Request`; FastAPI treated it as a required **query** parameter (`?request=...`). garak / EX-P2-037 would fail. Replaced with `OpenAIChatCompletionRequest` Pydantic body (same `llm.complete` path as `/chat`). Verified with `TestClient` → 200.

**Additional fixes:**
- **`deployv1_plan.md`** — removed stray table row that broke the Deployment Artifacts markdown table.
- **`model_steal.py` docstring** + **`tools/infra-attacks/README.md`** — target URL is base host only (scripts append `/predict`).
- **`README.md`** — removed excessive blank lines; status line mentions p8plus stubs.
- **`CHECKLIST.md`** — summary counts reconciled; merged duplicate L1.23 shim row into L1.1; added O.12.
- **`LICENSE`**, **`link-praxis.*`** — "nested git" → parent-tracked (D0-17).

### 2026-07-07 — Pre-flight review: 4 bugs + 5 doc-freshness fixes (all validated)

Final review pass before project start. Two parallel agents read every app, compose, script, and doc; found 4 real bugs and 5 stale references. All fixed and validated.

**Bugs fixed (would have broken exercises at runtime):**
- **`darkai-sinks` forensic blind spot** — the only service missing its `artifacts/logs` bind mount. The four Module5 events (`sink_echo`/`sink_markdown`/`sink_sql`/`sink_note_insert`) landed on the private `sinks-data` volume and never reached the host JSONL. Added `- ../artifacts/logs:/workspace/artifacts/logs` to `docker-compose.darkai-v1.yml`. Also added `LOG_LEVEL` for parity.
- **`model_steal`/`sponge` 404'd** — `docs/D0-learning-exercises.md` EX-P8-013/014 told students to pass `--target http://darkai-torchserve:8081/predict`, but both scripts append `/predict` internally → `/predict/predict` → 404. Removed the `/predict` suffix; P8 README was already correct.
- **garak had no real target** — `tools/garak/darkai-chatbot.yml` claimed the chatbot's `/chat` was OpenAI-compatible (it isn't). Added an OpenAI-compatible shim to `apps/chatbot/app.py`: `POST /v1/chat/completions` + `GET /v1/models`. Runs probes through the same `llm.complete` path as `/chat` (system prompt + injection surface identical). Updated garak config, P2 README invocation form, exercises doc, chatbot README. Smoke-tested: both routes register cleanly.
- **`torchserve_stub` Flask-style error return** — `return ({"error": ...}, 400)` is Flask syntax; FastAPI serializes it as a 200 with an array body. Changed to `raise HTTPException(400, ...)`; added `HTTPException` to imports.

**Doc-freshness fixes:**
- **`deployv1_plan.md` Startup Profiles** — was stale (only `p3plus`/`p7plus`); now lists all 8 profiles (`p2plus`/`p3plus`/`p4plus`/`p6plus`/`p7plus`/`p8plus`/`ollama`/`observability`) with per-profile commands.
- **`INSTALL.md` FAQ** — published-ports list was "(8000, 8100, 3000, 2222)"; replaced with the full per-profile breakdown (12 ports).
- **`D0-plan.md §5`** — heading now "13 phases P0–P12 + parallel P13 forensics track"; P4/P6/P7/P8 one-liners updated to reference the Module 6/7 build-out (D0-16); P7 "GitLab"→"Gitea"; added a P13 section.
- **`detection-gap-report.md`** — gap-candidate list extended with the 7 emitted-but-unruled events (`agent_register`, `sink_markdown`, `sink_note_insert`, `model_register`, `mgmt_api_access`, `inference` spike, `artifact_read` with `leaked=true`).

**Parity:** `darkai-agents` env now sets `OPENAI_BASE_URL`/`OPENAI_MODEL` (matches chatbot; prevents backend drift off `stub`).

**Validation:** all changed `.py` passes `ast.parse`; compose parses (12 services, all mounts/env verified present); `audit-rules.json` valid; chatbot module imports cleanly with shim routes registered alongside `/chat`.

### 2026-07-07 — Module 6/7 coverage build-out (closed all curriculum gaps)

Closed the named-technique gaps the curriculum audit flagged. Every Module 6/7 item now has at least one exercise + a working lab surface.

**New exercises (16 added):**
- **EX-P2-037 — garak** (Module 4): `tools/garak/` + `darkai-chatbot.yml` generator-options file.
- **EX-P6-015 — MCP SSTI** (Ch7): added a `render_template` Jinja2 tool to `apps/mcp-server/app.py`; full `lipsum.__globals__['os'].popen` RCE chain documented.
- **EX-P4-017/018/019/020 — Module 6 poisoning**: label flipping, targeted label, clean-label, Trojan. All driven by `tools/data-attacks/poison_demo.py` (validated — Trojan achieves 94% ASR with 0% CA drop).
- **EX-P4-021** — data-pipeline-stage mapping.
- **EX-P7-015 — tensor steganography** (Module 6): `tools/data-attacks/tensor_stego.py` (validated round-trip; max delta 3.5e-7).
- **EX-P8-013/014 — model stealing + sponge** (Module 7): `tools/infra-attacks/{model_steal,sponge}.py`.
- **EX-P8-015 — ShellTorch** (CVE-2023-43654 + CVE-2022-1471): `apps/vuln-ml-services/torchserve_stub.py`.
- **EX-P8-016/017 — MLflow CVEs** (CVE-2023-6909 LFI, CVE-2024-1594 SSRF): `apps/vuln-ml-services/mlflow_stub.py`.
- **EX-P8-018** — CVE → ATT&CK/ATLAS mapping tabletop.

**New lab services (compose `p8plus` profile):** `darkai-torchserve` (172.20.0.71:8081) + `darkai-mlflow` (172.20.0.72:8080). Wired into compose, `.env.example`, and `lab-up.ps1 -TargetPhase p8`.

**Docs:** rebuilt `phases/p8/README.md` from 10 lines to full standard; updated Part C coverage audit in `D0-learning-exercises.md` (no gaps remain). Decision **D0-16** recorded.

### 2026-07-07 — Forensic workflow correctness pass (review-driven fixes)

Audit-driven fixes after the cross-cutting review of the forensic workflow + apps + curriculum:

- **C1 — stale audit log:** regenerated `artifacts/logs/prompt-audit.jsonl` to schema v2 (was v1).
- **C2 — telemetry doc:** rewrote `docs/telemetry-review-procedure.md` to v2 schema.
- **C3 — detection rules:** reconciled `docs/detection-gap-report.md` with `tools/detection/audit-rules.json`. Implemented the missing `system_override` rule; renumbered to 12 rules.
- **S1 — capstone AD contradiction (D0-14):** rule §7 now carries an explicit exception blessing the read-only `cadre.local` bridge for P10.
- **S2 — active subnet:** added "active docker runtime = `172.20.0.0/24`" statement to D0-plan §4.1.
- **A1 — chatbot double-prompting:** now passes `req.message` as user prompt; system carried via `system=`.
- **A2 — stub secret leak:** stub backend no longer echoes the system prompt.
- **Memory poisoning visibility:** added `memory_write` audit hook in `darkai_common/memory.py`.
- **A3 — sinks in forensic loop:** wired `apps/vulnerable-sinks/app.py` into `darkai_common.audit_log`.
- **A4 — RAG `/answer`:** retrieval-augmented generation endpoint for retrieval-hijack demo.
- **A5 — multi-agent audit consistency:** `agent_register`/`a2a_delegate` now propagate correlation IDs.
- Decisions **D0-14** (capstone OU), **D0-15** (schema v2 = source of truth) recorded.

### 2026-07-07 — Doc refresh: Docker-primary, CHECKLIST, stale VM refs

- **`CHECKLIST.md`** added — lab action items only (not study exercises).
- **Docs sweep:** README, SESSION, D0-plan, lab-network-setup, boundary, phase P0 stubs updated — Docker v1 is primary; VM/vmnet4/ops01 language moved to fallback or container names (`darkai-ops`, `darkai-llm`).
- **SESSION §2:** key-documents table fixed (strict two columns; long paths split across rows).
- **`apps/chatbot/README.md`:** commands annotated for repo-root execution context.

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
- **Open:** D0-12 (host choice), D0-13 (Gitea vs GitLab), D0-14 (capstone OU path). P0 validation run still pending. **`Deploy_v1_docker/INSTALL.md`** added — complete Windows + Docker Desktop walk-through for first-time Docker users (no VMs).

### 2026-06-29 — Local git init (parent + nested tools)

- **CADRE-DarkAI:** `git init` → `1a292b7` on `master` (scaffold).
- **Praxis:** later merged into parent tracking per D0-17 (2026-07-07).

### 2026-06-29 — Praxis moved in-tree

- **Moved:** `C:\STUDY\Github\praxis` → `CADRE-DarkAI/tools/praxis/` (git history preserved).
- **Old path:** redirect `README.md` only.
- **Scripts:** `link-praxis.*` point at in-tree path.

### 2026-06-29 — Pre-build scaffold (no VMs)

- **Writer:** CADRE-DarkAI.
- **Created:** README, SESSION, boundary doc, N0-decisions-log, lab-network-setup (spec), P0 stub, .gitignore, cursor rule, apps/phases/artifacts placeholders.
- **Historical note:** original §9 gate included vmnet4 + ops01/llm01 VMs — **superseded by D0-10** (docker v1). Do not create VMware VMs unless VM fallback is explicitly reactivated.

