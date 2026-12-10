# DarkAI

<p align="center">
  <img src="assets/darkai-logo.svg" alt="DarkAI Logo" width="620">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Platform-Docker%20Compose-blue.svg" alt="Platform: Docker Compose">
  <img src="https://img.shields.io/badge/Subnet-172.20.0.0%2F24-success.svg" alt="Subnet: 172.20.0.0/24">
  <img src="https://img.shields.io/badge/Status-Lab%20Stack%20Shipped-yellow.svg" alt="Status: Lab Stack Shipped">
</p>

Part of the [CADRE](https://github.com/Ganron007/CADRE) platform (Plan 12 — AI security) — an isolated Docker AI red-team lab, not fed by the main AD range.

> [!NOTE]
> **Feature testing in progress.** DarkAI’s Docker lab stack is shipped and usable for curriculum practice, but phase exercises, ops-image Praxis bake, and end-to-end validations are still being exercised. Expect compose profiles, apps, and checklists to keep evolving.

> [!IMPORTANT]
> **Adversarial AI Safety & Isolated Execution.** DarkAI is a specialized, containerized training environment containing vulnerable Large Language Model (LLM) applications, exposed Retrieval-Augmented Generation (RAG) endpoints, and insecure Model Context Protocol (MCP) server nodes. To prevent unintended network exposure or prompt-injection pivot attacks, all exercises **must** be executed within the isolated `172.20.0.0/24` Docker bridge network.

---

## What is DarkAI?

**DarkAI** is a containerized **AI Red Team & Forensics Lab** for offensive AI practice and forensic investigation. As an isolated sibling lab in the CADRE platform, it provides hands-on modules to exploit, analyze, and secure AI-native applications.

The curriculum maps to public AI safety standards — MITRE ATLAS, OWASP LLM Top 10 (2025), and Google SAIF / NIST AI 600-1. Defensive validation uses [Praxis](https://github.com/Ganron007/Praxis): find vulnerabilities, apply LLM-guided patches, and verify remediations in a loop.

---

## Lab Curriculum (Phases P0–P13)

Fourteen modules: 233 attack exercises and 16 forensics exercises (249 total), mapped to the frameworks above. Phases **p9** and **p11** are study-only (no live lab containers).

| Phase | Curriculum Chapter | Target Surface / Focus Area |
| :--- | :--- | :--- |
| **[p0](phases/p0/)** | Ch 1: Adversarial Foundations | Baseline LLM prompt structures and attack taxonomy references |
| **[p1](phases/p1/)** | Ch 2: Reconnaissance | Discovering model endpoints, vector stores, and agent configurations |
| **[p2](phases/p2/)** | Ch 3: Autonomous Agents | Exploit chains targeting excessive agency and unsafe tool execution |
| **[p3](phases/p3/)** | Ch 4: Multi-Agent Systems | Pivot paths and privilege escalation in hierarchical agent groups |
| **[p4](phases/p4/)** | Ch 5: RAG Architectures | Indirect prompt injection and data poisoning in document vector indexes |
| **[p5](phases/p5/)** | Ch 6: Embeddings | Vector collision, search space manipulation, and mathematical hijacking |
| **[p6](phases/p6/)** | Ch 7: Model Context Protocol | Auditing and exploiting insecure MCP tool definitions and servers |
| **[p7](phases/p7/)** | Ch 8: Supply Chain Risks | Typo-squatting skills, unsigned model weights, and malicious library commits |
| **[p8](phases/p8/)** | Ch 9: AI Infrastructure | Exploiting model servers, memory buffer overflows, and API endpoints |
| **[p9](phases/p9/)** | Ch 10: Threat Modeling | Comprehensive threat analysis and risk scoring of agentic workflows |
| **[p10](phases/p10/)** | Ch 11: Capstone Project | Active Directory capstone bridge (`OU=DarkAI,DC=cadre,DC=local`) |
| **[p11](phases/p11/)** | AI Governance | Advanced governance, risk mitigation, and alignment practices |
| **[p12](phases/p12/)** | AI Observability | Deception, guardrails tracking, and app-layer anomaly detection |
| **[p13](phases/p13/)** | AI Forensics | Memory dumps, vector DB audit logs, and prompt trail analysis |

The AI Forensics track (p13) runs in parallel with phases p0–p12 — complete each forensics exercise alongside its matching attack phase.

---

## Directory Layout

* **`Deploy_v1_docker/`** — Compose stack, Dockerfiles, and `.env.example` (primary runtime)
* **`apps/`** — Vulnerable target apps (chatbot, RAG, agents) deployed as containers
* **`phases/`** — Exercise guides and templates for modules P0–P13
* **`tools/praxis/`** — In-tree Praxis SAST / fix / verify CLI (synced from the Praxis sibling)
* **`docs/`** — Plans, decisions log, and network architecture
* **`scripts/`** — Lab bootstrap and verification helpers (`lab-up.ps1`)
* **`artifacts/`** — Local SARIF, logs, and triage outputs (gitignored where sensitive)
* **`config/`** — LLM and embeddings/RAG parameter templates

---

## Quickstart

### 1. Initialize Environment Config

```powershell
copy Deploy_v1_docker\.env.example Deploy_v1_docker\.env
```

### 2. Launch the Lab Stack

```powershell
.\scripts\lab-up.ps1 -TargetPhase core
```

Or with Compose directly:

```bash
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
```

### 3. Verify Connectivity

* Containers: `docker compose -f Deploy_v1_docker/docker-compose.darkai-v1.yml ps`
* Chatbot health: `http://localhost:8000/health`
* Praxis in ops: `docker exec darkai-ops praxis --help`

Full walkthrough: [`Deploy_v1_docker/INSTALL.md`](Deploy_v1_docker/INSTALL.md).

---

## Security Guidelines

* **No secret commits** — keep API keys and credentials in `.env` (gitignored).
* **Network isolation** — do not bridge `172.20.0.0/24` to production or the main CADRE `192.168.77.0/24` lab without an explicit capstone override.

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

> Copyright (c) 2026 CADRE-DarkAI contributors.
