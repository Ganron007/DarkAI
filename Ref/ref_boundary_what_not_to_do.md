# Boundary with Main CADRE — What NOT to Do (8 rules)

> **Sibling lab** — same ecosystem pattern as **CADRE-Eva7ion**, different domain (AI app security vs EDR evasion).

---

## Relationship at a glance

| Aspect | Main CADRE | Eva7ion | **DarkAI** |
|--------|------------|---------|------------|
| **Subnet** | `192.168.77.0/24` | `192.168.78.0/24` | **`192.168.79.0/24`** |
| **VMware** | vmnet2 | vmnet3 | **vmnet4** |
| **Focus** | AD + DFIR | EDR evasion | **LLM / RAG / agents / MCP** |
| **Primary defense loop** | plan1.7 Sigma/KQL | MDE KQL | **Praxis SARIF + app logs** |
| **AD forest** | cadre.local / child / range | Optional dc01 Phase 15 | **darkai.local** (P10 capstone only) |

---

## The 8 rules

1. **Do not use `192.168.77.0/24` or `192.168.78.0/24`.** DarkAI uses **`192.168.79.0/24` only.**

2. **Do not bridge vmnet2, vmnet3, or vmnet4.** No host routes between lab subnets.

3. **Do not import main CADRE Elastic Sigma rules without an explicit conversion step.** DarkAI detections are app-layer + Praxis SARIF first.

4. **Do not share Azure/OpenAI API tenants** with production M365/MDE used for Eva7ion if billing/isolation matters — use dedicated AI API keys (track in `docs/license-tracker.md`).

5. **Do not commit** course PDFs/HTML, API keys, poisoned model weights, or capstone AD credentials.

6. **Do not publish** working jailbreak payloads to **public** main CADRE — keep in private DarkAI repo.

7. **Do not merge** `darkai.local` into main CADRE forests or ansible playbooks.

8. **Do not copy** Eva7ion drivers/BMVD or main CADRE campaign payloads into DarkAI — wrong threat model.

---

## Praxis scope

- **Praxis runs in DarkAI** at `tools/praxis/` (in-tree, parent-tracked). Deprecated stub: `C:\STUDY\Github\praxis`.
- **Not** deployed via main CADRE ansible unless user explicitly scopes umbrella integration later.

---

## Cross-repo references (cite only)

| Tool / sister | Hook |
|---------------|------|
| **Red-Strike** (`CADRE/tools/red-strike/`) | `praxis agents audit` on agent configs (Track H) |
| **DFIR-Nexus** | EX-48-style agent session forensics post-capstone |
| **CADRE-Courses/AI/** | AI-300 + COAE source paths |

---

*See `docs/D0-plan.md` §8 for full draft.*
