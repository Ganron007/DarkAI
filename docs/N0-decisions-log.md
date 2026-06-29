# N0 — Decisions log (CADRE-DarkAI)

| ID | Date | Decision | Rationale |
|----|------|----------|-----------|
| **D0-01** | 2026-06-29 | Lab name **CADRE-DarkAI** | User locked; Plan 12 umbrella track |
| **D0-02** | 2026-06-29 | **Praxis:** in-tree at `CADRE-DarkAI/tools/praxis/` with **nested git**; `npm link` via `scripts/link-praxis.*` | Same pattern as DFIR-Nexus in CADRE/tools; not main CADRE; moved from `C:\STUDY\Github\praxis` |
| **D0-03** | 2026-06-29 | **Pre-build stop line:** scaffold repo + network **spec**; **no VM creation** until §9 gate + user “go P0” | User directive |
| **D0-04** | 2026-06-29 | Minimal VM set for P0–P2: **ops01 + llm01** only | RAM budget; expand at P3+ |
| **D0-05** | 2026-06-29 | Subnet **192.168.79.0/24** on **vmnet4** | Isolation from CADRE 77 / Eva7ion 78 |

## Open (pending user)

| ID | Topic | Options |
|----|-------|---------|
| D0-06 | Private GitHub repo | Create when ready |
| D0-07 | LLM API vs Ollama on ops01 | Cloud keys / local only / hybrid |
| D0-08 | GPU passthrough to llm01 | Yes / no / later |
| D0-09 | ELK vs Loki on ops01 | Either per D0-plan |
