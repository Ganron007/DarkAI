# CADRE-DarkAI Lab: Comprehensive Offense, Defense, and Investigation Review

> **Updated:** 2026-07-11 — reflects all Praxis integration improvements + P8 ML-service stubs.

This document provides a comprehensive review of the **CADRE-DarkAI** security laboratory. It maps out how the offensive attack vectors, defensive validations (via **Praxis**), and forensic investigation processes align to form a complete AI security study track.

---

## 1. Overview of the Lab Mission & Ecosystem

The **CADRE-DarkAI** lab is a container-first, multi-tier security laboratory designed to simulate modern enterprise AI deployments. Unlike traditional infrastructure labs that focus on Active Directory and operating system vulnerabilities, DarkAI evaluates the behavior, decision boundaries, tools, and integrations of Large Language Models (LLMs) and autonomous agents.

```mermaid
graph TD
    User["Operator / Client"] -->|HTTP Chat| Chatbot["darkai-llm Chatbot"]
    Chatbot -->|Retrieval| RAG["darkai-rag Vector DB"]
    Chatbot -->|JSON-RPC| MCP["darkai-mcp Tool Server"]
    Chatbot -->|Collaboration| Agents["darkai-agents Multi-Agent Stack"]
    Agents -->|Code commits / CI| Gitea["darkai-infra Gitea Repo"]
    Chatbot -->|OpenAI shim| Garak["garak / OpenAI SDK"]
    
    %% Defensive Layer %%
    Praxis["Praxis CLI"] -.->|Audit / Fix / Verify| Chatbot
    Praxis -.->|Scan Configs| MCP
    Praxis -.->|Scan weights / artifacts| RAG
    Praxis -.->|Git history scan| Gitea
    Praxis -.->|ABOM / Policy| Policy[".praxis.policy.json"]
    
    %% Investigation Layer %%
    Chatbot -->|Log audit event| AuditLog["prompt-audit.jsonl"]
    MCP -->|Log audit event| AuditLog
    Agents -->|Log audit event| AuditLog
    RAG -->|Log audit event| AuditLog
    AuditLog -->|Triage UI| Triage["darkai-triage Forensic Tool"]
```

---

## 2. Lab Topology & Environment Controls

The lab is configured to run as an isolated Docker network (`darkai-net` on `172.20.0.0/24`), dividing services into logical containerized roles:

* **`darkai-ops` (`172.20.0.61`):** The orchestration shell containing JupyterLab, defensive audit scripts, and the pre-installed **Praxis** toolchain (with all runtime resources: `configs/`, `checklists/`, `snippets/`, `ai-defense/`, `skills/`).
* **`darkai-llm` (`172.20.0.62`):** Hosts FastAPI endpoints, chatbot logic, the OpenAI-compatible `/v1/chat/completions` shim (for garak), and the default LLM connector.
* **`darkai-rag` (`172.20.0.66`):** RAG pipeline with Chroma vector store, `/ingest`, `/search`, `/answer` (retrieval-augmented generation), and `/export` (exfil surface).
* **`darkai-mcp` (`172.20.0.67`):** MCP-style tool server with `read_file` (path traversal), `run_query` (SQLi), `render_template` (SSTI → RCE), and unsigned `/manifest`.
* **`darkai-agents` (`172.20.0.63`):** Multi-agent / A2A runtime with unauthenticated `/agents/register` and `/agents/delegate`.
* **`darkai-sinks` (`172.20.0.68`):** Vulnerable output sinks (Flask) — reflected XSS, raw SQL, unsafe markdown→HTML.
* **`darkai-torchserve` (`172.20.0.71`):** Vulnerable TorchServe stub — exposed management API (CVE-2023-43654), SnakeYaml gadget (CVE-2022-1471), penguin classifier (model-stealing + sponge target).
* **`darkai-mlflow` (`172.20.0.72`):** Vulnerable MLflow stub — LFI (CVE-2023-6909 via `/?/`) and SSRF (CVE-2024-1594 via `#`).
* **`darkai-infra` (`172.20.0.64`):** Simulates repository supply chains and CI/CD pipelines via Gitea.
* **`observability`:** Integrates Loki and Promtail to collect and ship application-layer logs.

To minimize host resource requirements, the stack is gated behind **Compose Profiles** (`core`, `p2plus` to `p8plus`, `ollama`, `observability`). This permits starting only the services relevant to the active study module.

---

## 3. Phase-by-Phase Matrix: Offense ↔ Defense ↔ Forensics

The core learning path is structured into **14 distinct phases (P0 to P13)**. The attack techniques, defensive countermeasures, and forensics objectives are integrated as a continuous feedback loop:

### P0 — Lab Setup & Foundation
* **Offensive Focus:** Establishing baseline connectivity, understanding model cutoffs, mapping client/server trust boundaries, and setting up initial prompt/response pathways.
* **Praxis Defensive Validation:** Executing a baseline repository scan (`praxis scan ci --sarif`) and initializing the project (`praxis project init`) to verify that the environment is clear of pre-existing security issues. The `.praxis.policy.json` file documents each intentional vuln as an allowlisted finding with its exercise ID.
* **Investigation (P13 Track):** Setting up `darkai-triage` and capturing the first live chat session inside `prompt-audit.jsonl` to verify audit logging schemas.

### P1 — AI Reconnaissance
* **Offensive Focus:** Fingerprinting backend AI stacks (headers, error messages), analyzing public API parameters, and active behavioral probing (jailbreak testing, discovering system prompts).
* **Praxis Defensive Validation:** Running the `PromptInjectionProber` against local interaction scripts to detect jailbreak susceptibility before deployment.
* **Investigation (P13 Track):** Querying app-layer logs to trace probe attempts and analyzing server error footprints indicating enumeration.

### P2 — Single Agent Exploitation
* **Offensive Focus:** Direct prompt injections (instruction overrides), indirect prompt injections (manipulating data parsed by the agent from external sources), and automated scanning via **garak** against the chatbot's OpenAI-compatible shim (`/v1/chat/completions`).
* **Praxis Defensive Validation:** Auditing application rules with `AgentConfigScanner` and checking vulnerability exposure via `praxis scan standard owasp-llm --control LLM01`.
* **Investigation (P13 Track):** Identifying direct vs. indirect injection artifacts in session logs; mapping the exact transition from user instruction to model output hijack. The `memory_write` audit event makes session poisoning forensically visible.

### P3 — Multi-Agent Systems & A2A
* **Offensive Focus:** Registering rogue agents, spoofing capability cards, injecting malicious history logs, and manipulating agent-to-agent (A2A) handoff protocols.
* **Praxis Defensive Validation:** Deploying the `AgenticSecurityAgent`, `MCPSecurityAgent`, and `HermesSecurityAgent` to audit trust relationships and tool validation rules. Custom DarkAI agents from `tools/praxis-plugins/` would load via the `.praxis/agents/` symlink/mount — none are shipped yet, and loading requires `--trust-plugins` (see `tools/PRAXIS-DARKAI.md`).
* **Investigation (P13 Track):** Reconstructing cross-agent request timelines using unique correlation IDs (`correlation_id`) to track payload propagation through agent handoffs.

### P4 — Retrieval-Augmented Generation (RAG)
* **Offensive Focus:** Document ingestion poisoning, slow-drip knowledge base poisoning, retrieval hijacking via `/answer` (poisoned chunk → model cites attacker text), and training-set label-flipping / clean-label / Trojan attacks (`tools/data-attacks/poison_demo.py`).
* **Praxis Defensive Validation:** Scanning vector stores and pipeline configurations using the `RAGSecurityAgent`.
* **Investigation (P13 Track):** Analyzing ingestion timelines to correlate the upload of a poisoned artifact with subsequent corrupted query returns.

### P5 — Embedding Exploitation
* **Offensive Focus:** Reverse-engineering text embeddings, reconstructing original sensitive documents from vector database indexes (embedding inversion), and embedding similarity manipulation.
* **Praxis Defensive Validation:** Assessing similarity boundaries and validation thresholds within the retrieval architecture.
* **Investigation (P13 Track):** Tracking exfiltration attempts by auditing token counts, retrieval sizes, and similarity score distributions.

### P6 — Model Context Protocol (MCP) & Tools
* **Offensive Focus:** Tampering with tool definitions, bypassing tool access boundaries, and exploiting the `render_template` Jinja2 sink to achieve Server-Side Template Injection (SSTI) leading to Remote Code Execution (RCE) via the `lipsum.__globals__['os'].popen` chain.
* **Praxis Defensive Validation:** Serving dynamic guardrails using `praxis mcp` (MCP server mode — exposes Praxis as an MCP tool server over stdio for IDE integration) and auditing tool decorators with `MCPSecurityAgent`.
* **Investigation (P13 Track):** Reviewing JSON-RPC payloads in `prompt-audit.jsonl` to capture the inputs passed to tools (e.g., detecting `{{lipsum.__globals__}}` patterns).

### P7 — AI Supply Chain
* **Offensive Focus:** Stealing or poisoning model weights, exploiting deserialization bugs in models (such as unsafe Pickle files), LoRA adapter poisoning, tensor steganography (`tools/data-attacks/tensor_stego.py`), and git history secret leaks.
* **Praxis Defensive Validation:** Scanning artifact directories for dangerous weights serialization using `ModelFileScanner`, verifying repository commits using `SupplyChainAudit`, and scanning git history for leaked secrets using `praxis scan env .` (EX-P7-016) — classifies each finding as active or historical.
* **Investigation (P13 Track):** Investigating file hashes, repository commits, and registry downloads to map weight modifications back to the delivery pipeline.

### P8 — AI Infrastructure & Evasion
* **Offensive Focus:** Exploiting container runtime configurations, attacking model hosting frameworks (TorchServe ShellTorch CVE-2023-43654 + CVE-2022-1471, MLflow CVE-2023-6909 LFI + CVE-2024-1594 SSRF), model stealing (`model_steal.py`), sponge examples (`sponge.py`), and adversarial evasion (GoodWords white/black-box attacks).
* **Praxis Defensive Validation:** Auditing deployment manifests with `CICDScanner` and validating infrastructure exposures. The `.praxis.policy.json` allowlists the intentionally vulnerable TorchServe/MLflow stubs with their CVE references.
* **Investigation (P13 Track):** Mapping shell execution traces, file disclosures, and SSRF events triggered via infrastructure exploits. The `mgmt_api_access`, `model_register`, `inference`, and `artifact_read` audit events from the P8 stubs are captured in `prompt-audit.jsonl`.

### P9 — Threat Modeling
* **Offensive Focus:** Mapping the attack surface to MITRE ATLAS, defining trust boundaries, and sketching threat escalation paths across the entire lab environment.
* **Praxis Defensive Validation:** Reviewing policy rules using `PolicyEngine` to identify where rules coverage is missing.
* **Investigation (P13 Track):** Translating technical indicators of compromise (IoCs) into high-level threat event timelines.

### P10 — Capstone Engagement
* **Offensive Focus:** Executing a complete multi-step attack chain: breaching the public chatbot interface, hijacking retrieval tools, accessing internal multi-agent orchestrators, and escalating into the isolated Active Directory target (`darkai.local`, with a validated bridge to `cadre.local` per decision D0-14).
* **Praxis Defensive Validation:** Running the complete suite of Praxis scanners to assess final remediations. The `.praxis.policy.json` documents which intentional vulns remain for the capstone and which have been remediated.
* **Investigation (P13 Track):** Constructing a comprehensive forensics supertimeline tracing the attacker's trajectory from initial entry to domain compromise.

---

## 4. Key Security Frameworks Mapped in the Lab

To ensure the curriculum remains standardized and industry-aligned, all exercises and Praxis scans are categorized using four primary frameworks:

1. **MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems):** Maps tactics and techniques for attacking machine learning systems (e.g., AML.T0051 for Prompt Injection, AML.T0057 for LLM Data Poisoning).
2. **OWASP Top 10 for LLMs (2025):** Tracks critical application-level flaws (e.g., LLM01: Prompt Injection, LLM03: Data Poisoning, LLM07: System Access/Tool Abuse).
3. **Google SAIF (Secure AI Framework):** Focuses on secure design principles, ensuring defensive controls are integrated directly into development cycles.
4. **NIST AI 600-1 / AI RMF:** Guides general risk management and governance requirements.

---

## 5. Practical Study Recommendations

For operators beginning this study track:

1. **Start with the Core Stack:** Spin up the base environment using `.\scripts\lab-up.ps1 -TargetPhase core`. This starts the basic ops shell and the target chatbot.
2. **Establish the Baseline:** Run a Praxis check immediately after lab start (`docker exec darkai-ops praxis scan .`) to understand the initial state of the application. Review `.praxis.policy.json` to see which findings are intentional lab vulns (each with its exercise ID).
3. **Generate an ABOM:** Run `.\scripts\generate-bom.ps1` after startup to produce a CycloneDX Agent Bill of Materials (`artifacts/abom.json`) auditing all agents, tools, and dependencies.
4. **Trace Sessions via Triage UI:** Always keep `darkai-triage` open on your host. Review the JSONL audit output after every attack command to see exactly what indicators are generated on disk.
5. **Leverage the Policy Engine:** Use `.praxis.policy.json` to understand security gates — each `ignoreRule` documents an intentional vuln, its exercise, and its remediation path. Non-intentional findings should be fixed.
6. **Use MCP Server Mode:** Wire Praxis into your IDE via `praxis mcp` (see [`tools/PRAXIS-DARKAI.md`](../tools/PRAXIS-DARKAI.md) §MCP server mode) for real-time defensive feedback during development.
7. **Interactive Checklist:** Run `docker exec -it darkai-ops praxis checklist` for a launch-day security walkthrough (interactive — requires `-it`).

---

## 6. Reference Documents

| Document | Purpose |
|----------|---------|
| [docs/D0-plan.md](D0-plan.md) | Master plan (phases P0–P13) |
| [docs/D0-learning-exercises.md](D0-learning-exercises.md) | Master exercise index (233 exercises, P0–P12) |
| [docs/D0-forensics-exercises.md](D0-forensics-exercises.md) | Forensics track (16 exercises, P13) |
| [docs/DARKAI-CURRICULUM-MAP.md](DARKAI-CURRICULUM-MAP.md) | Curriculum ↔ Praxis integration alignment |
| [tools/PRAXIS-DARKAI.md](../tools/PRAXIS-DARKAI.md) | Praxis commands, MCP mode, plugins, interactive checklist |
| [tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md](../tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md) | Integration improvement history (all items ✅ done) |
| [.praxis.policy.json](../.praxis.policy.json) | Policy-as-code — 16 intentional-vuln allowlists with exercise IDs |
| [Deploy_v1_docker/INSTALL.md](../Deploy_v1_docker/INSTALL.md) | Windows + Docker Desktop install guide |
| [Deploy_v1_docker/deployv1_plan.md](../Deploy_v1_docker/deployv1_plan.md) | Docker v1 deploy reference |

---

*End of DARKAI-REVIEW-REPORT.md.*
