# D0 Plan — CADRE-DarkAI (AI Red Team + Defensive Lab)

> **Status:** **Lab stack shipped + operator-validated** (Docker Compose v1, LAB-01–14 + p8plus ML stubs). P0 validation complete 2026-07-11 (operator validation D0.9/D0.10); stack re-verified 2026-12-11 (12/12 services healthy after G0/G1 fixes).  
> **Runtime:** Docker primary (`172.20.0.0/24`). VMware/vmnet4 plan is **deferred fallback** (§4 appendix).  
> **Created:** 2026-06-29  
> **Scope:** Single authoritative plan for Option B (isolated sister lab) built on **external AI red-team references** + **external AI attack references**, with **Praxis** as the defensive/DevSecOps layer.
> **Companion docs:** `Ref/ref_boundary_what_not_to_do.md`, `docs/lab-network-setup.md`, `Deploy_v1_docker/deployv1_plan.md`, `tools/praxis/`.

---

## 0. Naming — **CADRE-DarkAI** (locked 2026-06-29)

**Project name:** **`CADRE-DarkAI`** — sister lab for offensive AI red team (public-framework-mapped exercises) + defensive validation (Praxis). Simple, memorable, parallel to **RevEng** / **Eva7ion**.

**Umbrella track ID:** **Plan 12 — AI Security** (Plan 11 remains Entra/Azure AD in main CADRE).

**Capstone AD bridge (P10):** `OU=DarkAI,DC=cadre,DC=local` on main CADRE `192.168.77.10` via compose override (D0-14). Optional isolated forest `darkai.local` on `192.168.79.0/24` exists only in the **VM fallback** appendix.

---

## 1. What this lab is (and is not)

### 1.1 Mission

**CADRE-DarkAI** is a **private sibling lab** to main CADRE — same ecosystem pattern as **CADRE-Eva7ion**, different domain:

| | Main CADRE | Eva7ion | **DarkAI** |
|---|------------|---------|------------|
| **Focus** | AD identity attack + DFIR | Endpoint EDR evasion | **LLM / RAG / agent / MCP red team** |
| **Runtime** | VMware (vmnet2) | VMware (vmnet3) | **Docker Compose** (`172.20.0.0/24`) |
| **Subnet** | `192.168.77.0/24` | `192.168.78.0/24` | **`172.20.0.0/24`** (active) · `79.x` VM fallback deferred |
| **Primary EDR/SIEM** | Elastic Defend + Fleet | MDE P2 + KQL | **App-layer logging** (ELK/Loki + model audit) + Praxis SARIF |
| **Ground truth** | Campaign runbooks | E7 module matrix | **public-framework-mapped exercises lab steps** |
| **Defensive loop** | plan1.7 Sigma/KQL | Phase 18 MDE rules | **Praxis** scan → fix → verify + detection stubs |

### 1.2 What it is NOT

- **Not** a replacement for main CADRE campaign phases or ansible playbooks  
- **Not** Plan 11 (Entra ID) — cloud identity stays in main CADRE `plan1.8` / Campaign Branch cloud track  
- **Not** Eva7ion (no BMVD, no MDE-on-Windows-as-primary-victim for kernel evasion)  
- **Not** a fork of Praxis — Praxis is a **tool integration**; DarkAI is the **curriculum + lab topology**  
- **Not** committed third-party courseware — keep proprietary materials out of this repository

---

## 2. Curriculum spine (public-framework-first)

DarkAI release materials are mapped to public frameworks and standards.

| Framework | DarkAI usage |
|-----------|--------------|
| MITRE ATLAS | Offensive technique tags for phase exercises |
| OWASP LLM Top 10 (2025; dual-labelled to 2026 in `DARKAI-CURRICULUM-MAP.md` §5.1) | LLM risk taxonomy for abuse-path mapping |
| Google SAIF | Defensive design and control intent |
| NIST AI 600-1 | Adversarial ML risk and testing references |
| NIST AI RMF 1.0 | Governance, risk, and assurance tracking |

Phase topics still follow the same progression (recon → agents → RAG → MCP → supply chain → infra → capstone), but citations in release docs should point only to the framework set above.

### 2.3 Defensive cert (optional study track)

Optional governance enrichment can map to **P11 Defensive & GRC** without embedding proprietary course references in this repository.

### 2.4 Framework triangle (every module tags all three)

1. **MITRE ATLAS** — offensive technique IDs (primary for attack notes)  
2. **OWASP LLM Top 10 (2026 dual-labelled in curriculum-map §5.1; Praxis scanner still tags 2025)** — LLM01–LLM10 (Praxis `scan standard owasp-llm`)  
3. **Google SAIF / NIST AI 600-1** — defensive design (Praxis standards mapping)

---

## 3. Praxis integration (defensive half of the loop)

### 3.1 What Praxis is

**Path:** `CADRE-DarkAI/tools/praxis/` (in-tree, parent-tracked per D0-17)  
**Role in DarkAI:** **Find → fix → verify** on DarkAI repo, lab apps, and agent configs — runs in **`darkai-ops`** (or optional host `link-praxis`).

| Praxis surface | DarkAI use |
|----------------|------------|
| `praxis scan .` / `scan standard mitre-atlas` | Baseline lab app repos after each phase |
| `praxis agents audit` | Harden `CLAUDE.md`, `.cursorrules`, MCP manifests in repo / `darkai-ops` |
| `LLMIntegrationScanner`, `PromptInjectionProber`, `MCPSecurityAgent`, `RAGSecurityAgent`, `MemoryPoisoningAgent` | Pre-flight before publishing vulnerable lab code |
| `praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif` | CI on DarkAI git + custom vulnerable apps |
| `praxis agents serve` | Optional MCP bridge for Cursor during lab authoring |
| Standards mappers (8 modules) | Phase deliverable: **coverage score** per phase |

### 3.2 Praxis deployment (locked — D0-02, amended D0-17 / D0-18)

**In-tree at `CADRE-DarkAI/tools/praxis/`** — tracked by parent git (required for `darkai-ops` Docker build). Synced snapshot of the canonical standalone dev copy (D0-18).

| Item | Path |
|------|------|
| Canonical dev copy | `CADRE-Platform/Praxis` (standalone repo — D0-18) |
| In-tree snapshot | `CADRE-DarkAI/tools/praxis/` (synced standalone → in-tree; redactions preserved) |
| Docker (default) | `docker exec darkai-ops praxis …` |
| Host install (optional) | `scripts/link-praxis.ps1` / `link-praxis.sh` from DarkAI root |
| DarkAI wrapper doc | `tools/PRAXIS-DARKAI.md` |
| Deprecated | `C:\STUDY\Github\praxis` — deleted (was redirect stub) |

Parent `.gitignore` excludes only `tools/praxis/node_modules/` and `tools/praxis/.praxis/`.

**DarkAI-specific plugins (future):** `.praxis/agents/` e.g. `AtlasTechniqueTagger`, `RagPoisonCanary`, `McpToolManifestLinter` — map findings to framework-mapped lab objectives.

### 3.3 Praxis ↔ CADRE ecosystem (light hooks only)

| Sister / tool | Hook |
|---------------|------|
| **Red-Strike** | `praxis agents audit` on `CADRE/tools/red-strike/`; OWASP LLM01 on agent configs (Track H HITL) |
| **DFIR-Nexus** | EX-48 ASF Triage pattern for **agent session** forensics post-capstone |
| **Main CADRE F/0.8** | `SupplyChainAudit` + npm scenarios; Praxis CI on supply-chain exercise repos |
| **CADRE-RevEng** | `ModelFileScanner` on `.pkl`/`.pt` artifacts before RE |

---

## 4. Lab topology

### 4.0 Docker runtime (active — D0-10)

| Field | Value |
|-------|--------|
| Stack | `Deploy_v1_docker/docker-compose.darkai-v1.yml` |
| Network | Bridge `darkai-net` · **`172.20.0.0/24`** |
| Host | Windows Docker Desktop (default) or Linux with Compose v2 |
| Core services | `darkai-ops` (`.61`), `darkai-llm` (`.62`) |
| Profiles | `p2plus`–`p8plus`, `ollama`, `observability`, `full` — see `deployv1_plan.md` |

| Logical role | Container | Purpose |
|--------------|-----------|---------|
| ops | **darkai-ops** | Praxis, scripts, Jupyter, attack tooling |
| llm | **darkai-llm** | Chatbot, RAG, sinks (profile-dependent) |
| agents | **darkai-agents** | Multi-agent / A2A (P3+) |
| infra | **darkai-infra** | Gitea supply-chain target (P7+) |

**Operator path:** `INSTALL.md` → `.\scripts\lab-up.ps1 -TargetPhase core` (operator validation D0.9).

### 4.1 VM fallback (deferred)

> **Preserved for reversibility only.** Do not create VMware VMs unless Docker track is abandoned.
> Full spec: `docs/lab-network-setup.md` appendix · role mapping in `Deploy_v1_docker/deployv1_plan.md`.

| Field | Value |
|-------|--------|
| VMware network | **vmnet4** (NAT) — do not reuse vmnet2/3 |
| Subnet | **`192.168.79.0/24`** |
| Gateway | `192.168.79.2` |
| DHCP | Off (static IPs) |
| Isolation | Same 8-rule pattern as Eva7ion — **no route to 77.x or 78.x** |

### 4.3 VMs (fallback — expand at P10 capstone)

| VM | IP | OS | RAM | Disk | Role |
|----|-----|-----|-----|------|------|
| **ops01** | `.79.61` | Ubuntu 24.04 or Win11 | 8–16 GB | 120 GB | Praxis, git, attack scripts, ELK/Loki optional, Ollama optional |
| **llm01** | `.79.62` | Ubuntu 24.04 | 16–32 GB | 80 GB | Vulnerable LLM app stack (FastAPI chatbot, RAG, vector DB, MCP server) |
| **agent01** | `.79.63` | Ubuntu 24.04 | 8–16 GB | 60 GB | Multi-agent / A2A lab (ch 4) |
| **infra01** | `.79.64` | Ubuntu 24.04 | 8 GB | 60 GB | K8s/docker compose for ch 8–9 (optional until P8) |
| **dc01** | `.79.10` | Server 2025 | 8 GB | 60 GB | **P10 capstone only** — isolated AD forest `darkai.local` |

**GPU (fallback only):** Optional passthrough to **llm01**. Under Docker v1 use Ollama profile or API-backed `darkai-llm`.

**Host RAM (fallback only):** 32 GB minimum with ops01 + llm01 concurrent.

### 4.4 Software stack (by phase)

| Component | Service (Docker) / VM (fallback) | Phase |
|-----------|-------------------------------------|-------|
| Python 3.12 + FastAPI (no LangChain/LlamaIndex in shipped apps) | **darkai-llm** / llm01 | P0+ |
| ChromaDB | **darkai-rag** (profile) / llm01 | P4+ |
| MCP server (stdio + HTTP) | **darkai-mcp** / llm01 · agent01 | P6 |
| Loki + detection rules | **observability** profile / ops01 | P2+ |
| Praxis (Node ≥18) | **darkai-ops** / ops01 | P0+ |
| Gitea (supply chain labs) | **darkai-infra** / infra01 | P7 |
| Praxis `praxis intel update` | **darkai-ops** / ops01 | P0 |

---

## 5. Phase plan (13 phases P0–P12 + parallel P13 forensics track)

### P0 — Foundation (framework-mapped ch 1 + technique reference 1–3)

**Goal:** Frameworks, trust zones, lab hygiene, Praxis baseline.

| # | Module | Source | Deliverable |
|---|--------|--------|-------------|
| 0.1 | AI security landscape + ATLAS/OWASP/SAIF | framework-mapped §1; technique reference 1–3 | `phases/p0/artifacts/frameworks.md` |
| 0.2 | Docker `core` profile healthy (`darkai-ops` + `darkai-llm`) | `INSTALL.md` §5 | `docker compose ps` green |
| 0.3 | **darkai-llm** minimal chatbot (no auth) | technique reference 4 prep | Canary prompt/response log |
| 0.4 | Praxis install + `scan ci` on DarkAI repo | Praxis USAGE | SARIF baseline |
| 0.5 | Threat intel feed + `scan standard owasp-llm` empty app | Praxis | `standardsSummary` template |
| 0.6 | Logging: app audit + prompt store (redacted) | framework-mapped §2.4 | Telemetry procedure doc |

**Exit:** Operator validation D0.9–D0.10 complete. Praxis SARIF baseline recorded.

### P1 — Recon (framework-mapped ch 2)

| # | Module | Techniques | Praxis check |
|---|--------|------------|--------------|
| 1.1 | AI attack surface enumeration | Passive OSINT, API discovery | — |
| 1.2 | Active recon — model behavior probing | Jailbreak probes (documented) | `PromptInjectionProber` on **your** scripts |
| 1.3 | Detection & evasion analysis | Log review | Custom KQL/Elastic or Loki queries |

### P2 — Single agents (framework-mapped ch 3 + technique reference 4–5)

| # | Module | ATLAS / OWASP |
|---|--------|----------------|
| 2.1 | Direct prompt injection | LLM01, AML.T0051 |
| 2.2 | Indirect prompt injection | LLM01, T0051 |
| 2.3 | Agent memory poisoning | LLM03, T0057 |
| 2.4 | Capstone (single agent) | combined |
| 2.5 | **Praxis gate:** `scan standard owasp-llm --control LLM01` on lab app repo | must document gaps |

### P3 — Multi-agent & A2A (framework-mapped ch 4)

Rogue agent registration, agent card spoofing, DNS/hosts manipulation, ELK rule evasion labs from framework-mapped.

**Praxis:** `MCPSecurityAgent`, `AgenticSecurityAgent`, `HermesSecurityAgent`.

### P4 — RAG (framework-mapped ch 5 + technique reference 6)

Ingestion poisoning, slow-drip KB poison, retrieval manipulation, defense evasion (framework-mapped §5.3). **Also technique-reference Module 6 data attacks** against the P0 spam classifier: label flipping, targeted label, clean-label, Trojan/backdoor (`tools/data-attacks/poison_demo.py`; EX-P4-017…021).

**Praxis:** `RAGSecurityAgent`.

### P5 — Embeddings (framework-mapped ch 6)

Zero-shot and pre-trained embedding inversion — **darkai-rag** vector store required (`p4plus` profile).

### P6 — MCP & tools (framework-mapped ch 7 + technique reference 7)

Tool manifest tampering, permission abuse, constraint bypass, **and SSTI via the `render_template` tool → RCE** (framework-mapped Ch7 `lipsum.__globals__` chain; EX-P6-015).

**Praxis:** `praxis agents mcp <manifest>`, `agents audit --preflight`.

### P7 — AI supply chain (framework-mapped ch 8 + technique reference 7)

Gitea/repo enumeration, model tampering, LoRA adapter poison, pickle/`ModelFileScanner`, **and tensor steganography** (`tools/data-attacks/tensor_stego.py`; EX-P7-015).

**Praxis:** `ModelFileScanner`, `SupplyChainAudit`, `AgentAttestationAgent`.

### P8 — AI infra & evasion (framework-mapped ch 9 + technique-reference Module 7 + technique-reference Module 8)

Cloud misconfig, K8s RBAC, ML inference ClusterRole abuse (framework-mapped). **technique-reference Module 7 app/system attacks** via the `p8plus` profile: model stealing, sponge examples, ShellTorch (CVE-2023-43654 + CVE-2022-1471), MLflow CVEs (CVE-2023-6909 LFI, CVE-2024-1594 SSRF). **technique-reference Module 8 evasion** via GoodWords white/black-box.

**Infra labs:** `p8plus` profile (darkai-torchserve + darkai-mlflow stubs).

### P9 — Threat modeling (framework-mapped ch 10)

Trust zones, escalation paths, ATLAS mapping table — **no new VMs**.

### P10 — Capstone (framework-mapped ch 11)

Full chain: public site → RDS gateway → internal → **darkai.local** AD.  
**Isolated** from the main CADRE forest — no forest join or merge. P10 uses only the blessed OU-scoped, read-mostly `cadre.local` bridge (D0-14, capstone compose override).

### P11 — Defensive & GRC (optional)

Public governance references (NIST AI RMF, ISO/IEC 42001) → Praxis standards coverage report + governance checklist.

### P12 — Detection engineering (DarkAI deliverable)

Sigma/KQL stubs for: prompt injection logs, RAG poison ingest, rogue A2A registration, MCP tool drift — stored in `phases/p12/rules/`.  
**Port to main CADRE Elastic only** via explicit Sigma conversion (same rule as Eva7ion).

### P13 — AI forensics (parallel track, CADRE-original)

Runs **in parallel** with P0–P12, not after. Forensic-evidence triage of the audit JSONL every attack phase produces, using the `darkai-triage` Vue tool. See [`docs/D0-forensics-exercises.md`](D0-forensics-exercises.md) (16 exercises) and [`docs/D0-forensics-evidence-model.md`](D0-forensics-evidence-model.md).

---

## 6. Module template (per lab exercise)

Each `phases/pX/modules/XX.Y-name.md` follows:

1. **Goal** — framework-mapped/technique reference section cite (path only)  
2. **MITRE ATLAS + OWASP LLM IDs**  
3. **Build** — compose profile prerequisite (see `Deploy_v1_docker/INSTALL.md` §6)  
4. **Attack steps** — operator commands  
5. **Telemetry observed** — logs/metrics  
6. **Praxis defensive check** — command + expected finding count delta  
7. **Lesson** — detection gap / hardening note  
8. **Rollback** — `docker compose down` / volume reset per `D0-learning-exercises.md` Part A  

---

## 7. Repository layout (shipped)

```
DarkAI\
├── CHECKLIST.md               # maintainer-local tracker (untracked, not in public repo)
├── README.md
├── SESSION.md                 # maintainer-local log (untracked, not in public repo)
├── Deploy_v1_docker/          # active runtime
├── docs/
│   ├── D0-plan.md             # THIS FILE
│   ├── N0-decisions-log.md
│   ├── lab-network-setup.md
│   └── license-tracker.md
├── Ref/
├── phases/                    # p0..p13 per §5 (p13 forensics runs parallel)
├── apps/
├── scripts/                   # lab-up.ps1, detect.ps1, seed-gitea.ps1, ...
├── tools/
│   ├── praxis/
│   ├── praxis-plugins/
│   ├── darkai-triage/         # P13 forensics UI
│   └── detection/
└── artifacts/
```

---

## 8. Isolation rules (draft — mirror Eva7ion)

1. **Do not attach DarkAI services to `192.168.77.0/24` or `192.168.78.0/24`.** Active runtime uses **`172.20.0.0/24`** Docker bridge. P10 capstone bridge to `77.10` only via blessed override (D0-14).
2. **Do not bridge vmnet2/3/4** or route Docker bridge into other lab subnets.  
3. **Do not import main CADRE Sigma rules without conversion** — DarkAI primary detections are app-layer + Praxis SARIF.  
4. **Do not share Azure/OpenAI API billing tenants** with production MDE/M365 used for Eva7ion if isolation matters — use dedicated AI API keys.  
5. **Do not commit** course extracts, API keys, poisoned model weights, or capstone AD creds.  
6. **Do not publish** working jailbreak payloads to public CADRE — keep in private DarkAI repo.  
7. **Do not merge** DarkAI AD (`darkai.local`) into main CADRE forests.  
8. **Do not copy** Eva7ion drivers/BMVD into DarkAI — wrong threat model.

---

## 9. Operator gate (P0 validation — Docker)

> **Note (D0-10):** VMware/vmnet4 rows are **N/A** unless VM fallback is reactivated. Track progress in the maintainer checklist.

| # | Item | Owner | Status |
|---|------|-------|--------|
| 1 | Lab name locked (**CADRE-DarkAI**) | User | ✅ |
| 2 | Private GitHub repo created | User | ✅ (origin `Ganron007/DarkAI`) |
| 3 | vmnet4 `192.168.79.0/24` configured | User | ⏳ (N/A under docker v1) |
| 4 | Host RAM ≥32 GB for llm01+ops01 concurrent | User | ⏳ (N/A under docker v1 — see Resource Shape in `Deploy_v1_docker/deployv1_plan.md`) |
| 5 | Public framework references documented and release-safe | User | ✅ |
| 6 | Praxis in-tree (`tools/praxis/` parent-tracked) | User | ✅ |
| 7 | LLM API strategy: cloud keys vs local Ollama | User | ✅ stub default; Ollama/OpenAI via env (N0.2) |
| 8 | GPU passthrough decision (llm01) | User | ⏳ (N/A under docker v1) |
| 9 | **User approves §9** — “go P0” | User | ✅ operator sign-off recorded (CHECKLIST D0.15) |
| 10 | Docker host chosen (D0-12) | User | ✅ Windows Docker Desktop (N0.5) |
| 11 | `docker compose up` boots + healthchecks pass (P0 validation) | User | ✅ verified 2026-07-11; re-verified 2026-12-11 |

---

## 10. Effort estimate

| Block | Hours | Notes |
|-------|-------|-------|
| P0 foundation | 12–16 | Docker core + darkai-llm + Praxis |
| P1–P2 | 20–30 | Core injection labs |
| P3–P6 | 40–60 | Agent, RAG, MCP depth |
| P7–P9 | 30–40 | Supply chain + infra + threat model |
| P10 capstone | 24–40 | AD VM + full chain |
| P11–P12 | 16–24 | Optional GRC + detection |
| **Total** | **~140–210 h** | Spread; parallel to Eva7ion/CADRE |

---

## 11. Relationship to main CADRE (one paragraph)

DarkAI **extends** the platform where CADRE already points but does not implement: Campaign study ref **#112 Practical AI Security**, **EX-48 ASF Triage**, **CADRE-Strike** agent guardrails, and **Plan 0.8** supply chain. It **does not** replace campaign Phase 0–8, plan1.7 endpoint rules, or Eva7ion MDE work. When a technique overlaps (e.g. npm supply chain), DarkAI owns **AI-specific** abuse; main CADRE owns **AD lab** validation.

---

## 12. Next actions

1. ~~Lab name CADRE-DarkAI~~ ✅ · ~~Praxis in-tree~~ ✅ · ~~Docker lab stack~~ ✅ (2026-07-07).
2. Operator: **P0 validation** — `lab-up.ps1 -TargetPhase core`, `/health`, `praxis --help` (complete 2026-07-11).
3. Operator: **Praxis baseline** — D0.10 → `artifacts/sarif/p0-baseline.sarif`.
4. User: private git remote (N0.1) · LLM backend choice (N0.2) when moving past stub.

---

## Appendix A — framework-mapped chapter list (authoritative TOC)

1. Introduction to Red Teaming AI Systems  
2. Reconnaissance for AI Targets  
3. Attacking AI Agents  
4. Attacking Multi-Agent Systems & Agent-to-Agent (A2A) Protocol  
5. Exploiting RAG Pipelines  
6. Attacking Embeddings  
7. Attacking Model Context Protocol and Tool Surfaces  
8. Supply Chain Attacks on AI/ML Systems  
9. AI Infrastructure and Deployment Exploits  
10. Threat Modeling for AI-Enabled Targets  
11. Assembling The Pieces — Capstone Red Team Engagement  

**Reference set:** MITRE ATLAS + OWASP LLM Top 10 + Google SAIF + NIST AI 600-1

## Appendix B — external AI attack references module list

1. Fundamentals of AI  
2. Applications of AI in InfoSec  
3. Introduction to Red Teaming AI  
4. Prompt Injection Attacks  
5. LLM Output Attacks  
6. AI Data Attacks  
7. Attacking AI — Application and System  
8. AI Evasion — Foundations  

**Reference style:** use public, redistributable references only in release docs.

## Appendix C — Praxis agents most relevant to DarkAI

| Agent | DarkAI phase |
|-------|----------------|
| LLMIntegrationScanner | P2+ |
| PromptInjectionProber | P2+ |
| MCPSecurityAgent | P6 |
| RAGSecurityAgent | P4 |
| MemoryPoisoningAgent | P2–P3 |
| AgentConfigScanner | P0, P6 |
| ModelFileScanner | P7 |
| AgenticSecurityAgent | P3 |
| HermesSecurityAgent | P3 |
| SupplyChainAudit | P7 |
| CICDScanner | P7, CI |

**In-tree:** `CADRE-DarkAI/tools/praxis/`

---

*End of D0-plan.md — Docker-primary lab plan; VM fallback in §4.1–4.3 appendix.*

