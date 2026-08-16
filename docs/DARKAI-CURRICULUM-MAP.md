# CADRE-DarkAI: Curriculum Mapping & Praxis Integration Alignment

> **Updated:** 2026-07-11 — all Praxis integration gaps resolved.

This document outlines the relationship between the **CADRE-DarkAI** lab curriculum and the **Praxis** toolchain integration. It clarifies what is implemented, how the defensive loop is structured, and how each integration point maps to curriculum exercises.

---

## 1. Curriculum Implementation Status

The curriculum is **fully implemented and shipped** in the repository. The core configurations, microservices, and step-by-step assignments are detailed in the following project documents:

* **Lab Phases & Plans:** [docs/D0-plan.md](D0-plan.md)
* **Master Exercise Index (242 Tasks):** [docs/D0-learning-exercises.md](D0-learning-exercises.md) (P0–P12, 226 exercises) and [docs/D0-forensics-exercises.md](D0-forensics-exercises.md) (P13 Forensics track, 16 exercises).
* **Lab Docker Orchestration:** [Deploy_v1_docker/deployv1_plan.md](../Deploy_v1_docker/deployv1_plan.md) and [scripts/lab-up.ps1](../scripts/lab-up.ps1).
* **Praxis Integration Reference:** [tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md](../tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md) (all items ✅ implemented).

---

## 2. Praxis Integration — Gap Resolution Status

All Praxis integration gaps identified in the 2026-07-11 review have been **resolved**. The table below maps each curriculum objective to its former gap and the implemented fix.

| Curriculum Objective | Former Gap (resolved) | Implemented Fix |
|---|---|---|
| **P0 Setup (`EX-P0-030`):** Run `praxis scan ci` and `praxis project init` inside the container. | **Image Omission:** Dockerfile only copied `cli/` and `package.json`; `configs/`, `checklists/`, `snippets/`, `ai-defense/`, `skills/` were missing — `praxis init` crashed with ENOENT. | ✅ **Dockerfile updated** — 5 `COPY` lines added for all runtime resource directories. `praxis init` and `praxis checklist` now work inside `darkai-ops`. |
| **P3 Multi-Agent (`EX-P3-*`):** Register and run custom DarkAI agents from `tools/praxis-plugins/`. | **Directory Mismatch:** Praxis plugin-loader scans `[cwd]/.praxis/agents/`; sibling `tools/praxis-plugins/` was never loaded. | ✅ **Plugin symlink + compose mount** — `link-praxis.ps1`/`link-praxis.sh` create `.praxis/agents → tools/praxis-plugins` symlink on host; compose mounts `tools/praxis-plugins` at `/workspace/.praxis/agents` in the container. |
| **P7 Supply Chain (`EX-P7-016`):** Scan git history for leaked secrets. | **Unused Feature:** Praxis `GitHistoryScanner` agent existed but no exercise referenced it. | ✅ **New exercise added** — `EX-P7-016` runs `praxis scan . --agent git-history-scanner`; classifies findings as active vs historical. |
| **P10 Capstone (`EX-P10-*`):** Verify final defensive fixes and policy conformance. | **No Policy Gate:** No `.praxis.policy.json` existed; raw `praxis scan` always reported criticals (intentional vulns). | ✅ **Policy file shipped** — `.praxis.policy.json` with 15 documented `ignoreRules`, each citing the exercise ID that teaches the vuln. Non-intentional findings are NOT ignored. |
| **P13 Forensics (`EX-F-*`):** Triage session traces + structural audit. | **No BOM/ABOM:** No compliance artifacts generated for the multi-agent stack. | ✅ **ABOM script wired** — `scripts/generate-bom.ps1` runs `praxis abom` → `artifacts/abom.json` (CycloneDX). `praxis mcp` (MCP server mode) documented for IDE integration. |

---

## 3. Defensive Loop Architecture

The lab implements a continuous **Offense → Defense → Investigation** loop. Each phase has a Praxis defensive checkpoint and a forensic triage step:

```
Attack (offensive exercise)
  → Audit event emitted to prompt-audit.jsonl (schema v2)
    → Praxis scan validates the finding (scan / agents audit / owasp-llm)
      → darkai-triage UI correlates the event in the timeline
        → Policy file (.praxis.policy.json) documents whether the vuln is intentional
          → ABOM (artifacts/abom.json) tracks all agents/tools/dependencies
```

### Praxis commands available in `darkai-ops`

| Command | Purpose | Phase |
|---------|---------|-------|
| `praxis scan .` | Baseline repository scan | P0 |
| `praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif` | CI SARIF baseline → `artifacts/sarif/` | P0 |
| `praxis scan standard owasp-llm` | OWASP LLM Top 10 scan on lab apps | P2+ |
| `praxis agents audit` | MCP / agent config hardening | P3, P6 |
| `praxis scan . --agent git-history-scanner` | Git history secret scanning | P7 |
| `praxis abom /workspace -o /workspace/artifacts/abom.json` | CycloneDX Agent Bill of Materials | All |
| `praxis mcp` | Serve Praxis as MCP server (IDE integration) | All |
| `praxis checklist` (interactive — use `-it`) | Launch-day security checklist | P0 |
| `praxis project init` | Scaffold `.praxis/` config + agent templates | P0 |

### Policy-as-Code

[`.praxis.policy.json`](../.praxis.policy.json) ships with the lab. It documents every intentional vulnerability as an `ignoreRule` entry with:
- the rule name (e.g. `hardcoded-secret`, `path-traversal`, `ssti`)
- the file path
- the exercise ID that teaches the vuln
- a human-readable reason
- `expires: "lab-only"` (never expires in lab context)

Non-intentional findings are NOT ignored and should be fixed. This is itself educational — students see a real policy file that documents security debt and its remediation path.

---

## 4. What's Verified Working (2026-07-11)

- ✅ All 8 docker profiles pass smoke test (p2/p3/p4/p6/p7/p8/observability/full)
- ✅ `praxis` on PATH inside `darkai-ops` via `praxis-wrapper.sh`
- ✅ `praxis init` works (configs/ now copied into image)
- ✅ `praxis checklist` works (checklists/ now copied; use `docker exec -it`)
- ✅ Custom agents from `tools/praxis-plugins/` load in both host and container
- ✅ `praxis abom` generates CycloneDX output
- ✅ `praxis mcp` serves over stdio (Cursor/Continue integration documented)
- ✅ `.praxis.policy.json` parses and documents 15 intentional vulns
- ✅ SARIF output path (`artifacts/sarif/`) bind-mounted writable
- ✅ Praxis MIT license compatible with repo MIT license

---

*End of DARKAI-CURRICULUM-MAP.md. For the full improvement proposal history (with verification notes), see [`tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md`](../tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md).*
