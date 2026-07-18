# Boundary with Main CADRE — What NOT to Do (8 rules)

> **Sibling lab** — same ecosystem pattern as **CADRE-Eva7ion**, different domain (AI app security vs EDR evasion).

---

## Relationship at a glance

| Aspect | Main CADRE | Eva7ion | **DarkAI** |
|--------|------------|---------|------------|
| **Runtime** | VMware (vmnet2) | VMware (vmnet3) | **Docker Compose** (`172.20.0.0/24`) |
| **Subnet** | `192.168.77.0/24` | `192.168.78.0/24` | **`172.20.0.0/24`** (active) · `79.x` VM fallback deferred |
| **Focus** | AD + DFIR | EDR evasion | **LLM / RAG / agents / MCP** |
| **Primary defense loop** | plan1.7 Sigma/KQL | MDE KQL | **Praxis SARIF + app logs** |
| **AD capstone** | cadre.local forests | Optional dc01 Phase 15 | **OU=DarkAI on cadre.local** (P10 bridge, D0-14) |

---

## The 8 rules

1. **Do not attach DarkAI containers to `192.168.77.0/24` or `192.168.78.0/24`.** Active lab uses Docker bridge **`172.20.0.0/24`**. P10 may reach `192.168.77.10` only via `docker-compose.darkai-v1.capstone.yml` (D0-14).

2. **Do not bridge vmnet2, vmnet3, or vmnet4** into the Docker bridge. No host routes between lab subnets.

3. **Do not import main CADRE Elastic Sigma rules without an explicit conversion step.** DarkAI detections are app-layer + Praxis SARIF first.

4. **Do not share Azure/OpenAI API tenants** with production M365/MDE used for Eva7ion if billing/isolation matters — use dedicated AI API keys (track in `docs/license-tracker.md`).

5. **Do not commit** course PDFs/HTML, API keys, poisoned model weights, or capstone AD credentials.

6. **Do not publish** working jailbreak payloads to **public** main CADRE — keep in private DarkAI repo.

7. **Do not merge** DarkAI capstone identity into main CADRE ansible playbooks beyond the blessed OU-scoped bridge (D0-14).

8. **Do not copy** Eva7ion drivers/BMVD or main CADRE campaign payloads into DarkAI — wrong threat model.

---

## Praxis scope

- **Praxis runs in DarkAI** at `tools/praxis/` (in-tree snapshot, parent-tracked; canonical dev copy at `CADRE-Platform/Praxis` per D0-18). Old stub `C:\STUDY\Github\praxis` deleted.
- **Not** deployed via main CADRE ansible unless user explicitly scopes umbrella integration later.

---

## Cross-repo references (cite only)

| Tool / sister | Hook |
|---------------|------|
| **Red-Strike** (`CADRE/tools/red-strike/`) | `praxis agents audit` on agent configs (Track H) |
| **DFIR-Nexus** | EX-48-style agent session forensics post-capstone |
| **Public framework references** | MITRE ATLAS + OWASP LLM Top 10 + Google SAIF + NIST AI 600-1 |

---

*See `docs/D0-plan.md` §8 for full draft.*

