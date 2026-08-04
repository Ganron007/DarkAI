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

> [!IMPORTANT]
> **Adversarial AI Safety & Isolated Execution.** DarkAI is a specialized, containerized training environment containing vulnerable Large Language Model (LLM) applications, exposed Retrieval-Augmented Generation (RAG) endpoints, and insecure Model Context Protocol (MCP) server nodes. To prevent unintended network exposure or prompt-injection pivot attacks, all exercises **must** be executed within the isolated `172.20.0.0/24` Docker bridge network.

---

## What is DarkAI?

**DarkAI** is an enterprise-grade, containerized **AI Red Team & Forensics Lab** designed for offensive AI red teaming and forensic investigation. Operating as an isolated sibling lab, DarkAI provides hands-on modules to exploit, analyze, and secure AI-native applications.

The lab is programmatically aligned with leading public AI safety standards, including MITRE ATLAS, the OWASP LLM Top 10 (2025), and Google SAIF / NIST AI 600-1. Defensive validation is powered by Praxis, providing a complete feedback loop where users identify vulnerability vectors, deploy LLM-engineered patches, and programmatically verify their remediations.

---

## Lab Curriculum (Phases P0–P13)

DarkAI includes 14 structured modules comprising 225+ attack exercises and 16+ forensics exercises. The modules are mapped directly to public risk frameworks:

| Phase | Curriculum Chapter | Target Surface / Focus Area | Status |
| :--- | :--- | :--- | :--- |
| **[p0](phases/p0/)** | Ch 1: Adversarial Foundations | Baseline LLM prompt structures and attack taxonomy references. | ✅ Lab Ready |
| **[p1](phases/p1/)** | Ch 2: Reconnaissance | Discovering model endpoints, vector stores, and agent configurations. | ✅ Lab Ready |
| **[p2](phases/p2/)** | Ch 3: Autonomous Agents | Exploit chains targeting excessive agency and unsafe tool execution. | ✅ Lab Ready |
| **[p3](phases/p3/)** | Ch 4: Multi-Agent Systems | Pivot paths and privilege escalation in hierarchical agent groups. | ✅ Lab Ready |
| **[p4](phases/p4/)** | Ch 5: RAG Architectures | Indirect prompt injection and data poisoning in document vector indexes. | ✅ Lab Ready |
| **[p5](phases/p5/)** | Ch 6: Embeddings | Vector collision, search space manipulation, and mathematical hijacking. | ✅ Lab Ready |
| **[p6](phases/p6/)** | Ch 7: Model Context Protocol | Auditing and exploiting insecure MCP tool definitions and servers. | ✅ Lab Ready |
| **[p7](phases/p7/)** | Ch 8: Supply Chain Risks | Typo-squatting skills, unsigned model weights, and malicious library commits. | ✅ Lab Ready |
| **[p8](phases/p8/)** | Ch 9: AI Infrastructure | Exploiting model servers, memory buffer overflows, and API endpoints. | ✅ Lab Ready |
| **[p9](phases/p9/)** | Ch 10: Threat Modeling | Comprehensive threat analysis and risk scoring of agentic workflows. | 📝 Study |
| **[p10](phases/p10/)** | Ch 11: Capstone Project | Active Directory capstone bridge (`OU=DarkAI,DC=cadre,DC=local`). | ✅ Lab Ready |
| **[p11](phases/p11/)** | AI Governance | Advanced governance, risk mitigation, and alignment practices. | 📝 Study |
| **[p12](phases/p12/)** | AI Observability | Deception, guardrails tracking, and app-layer anomaly detection. | ✅ Lab Ready |
| **[p13](phases/phases/p13/)** | AI Forensics | Memory dumps, vector DB audit logs, and prompt trail analysis. | ✅ Lab Ready |

*Note: The AI Forensics track (p13) runs in parallel with phases p0–p12. We recommend completing each forensics exercise alongside its matching attack phase.*

---

## Directory Layout

* 📁 **`apps/`**: Vulnerable target applications (e.g., target chatbots, RAG servers, agent loops) deployed as container tasks.
* 📁 **`phases/`**: Step-by-step exercise guides and code templates for modules P0–P13.
* 📁 **`tools/praxis/`**: In-tree integration of the Praxis Static Application Security Testing (SAST) and patch engineering CLI.
* 📁 **`config/`**: Configuration templates for local LLMs and embeddings/RAG parameters.
* 📁 **`docs/`**: Learning plans, design decisions, and network architecture documentation.
* 📁 **`scripts/`**: Lab setup, environment verification, and bootstrap helper scripts.
* 📁 **`artifacts/`**: SARIF scans, triage database files, and local logs.

---

## Quickstart

### 1. Initialize Environment Config
Copy the environment variables template and customize the target keys and model settings:

```powershell
copy Deploy_v1_docker/.env.example Deploy_v1_docker/.env
```

### 2. Launch the Lab Stack
Deploy the core operations container and LLM servers via PowerShell wrapper:

```powershell
.\scripts\lab-up.ps1 -TargetPhase core
```

*Or run manually using Docker Compose:*

```bash
cd Deploy_v1_docker
docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
```

### 3. Verify Connectivity
Verify that the services are active and reachable:
* Check container status: `docker compose ps`
* Access the chatbot interface: `http://localhost:8000/health`
* Run an operations container command: `docker exec darkai-ops praxis --help`

---

## Security Guidelines

Keep your research workspace secure:
* **No Secret Commits:** Ensure that custom API keys, tokens, or custom credentials are not committed to Git. Local env files (`.env`) are pre-excluded in `.gitignore`.
* **Network Isolation:** Do not bridge the isolated `172.20.0.0/24` network to production environments or segment-sensitive internal networks.

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

> Copyright (c) 2026 DarkAI contributors.
