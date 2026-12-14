# CADRE-DarkAI: Curriculum Mapping & Praxis Integration Alignment

> **Updated:** 2026-12-11 — G6 standards refresh (§5): OWASP LLM 2026 dual-labelling, Agentic ASI01–10 audit, ATLAS 2026.11 additions. Praxis integration gaps from 2026-07-11 remain resolved.

This document outlines the relationship between the **CADRE-DarkAI** lab curriculum and the **Praxis** toolchain integration. It clarifies what is implemented, how the defensive loop is structured, and how each integration point maps to curriculum exercises.

---

## 1. Curriculum Implementation Status

The curriculum is **fully implemented and shipped** in the repository. The core configurations, microservices, and step-by-step assignments are detailed in the following project documents:

* **Lab Phases & Plans:** [docs/D0-plan.md](D0-plan.md)
* **Master Exercise Index (251 Tasks):** [docs/D0-learning-exercises.md](D0-learning-exercises.md) (P0–P12, 235 exercises incl. EX-P0-030b) and [docs/D0-forensics-exercises.md](D0-forensics-exercises.md) (P13 Forensics track, 16 exercises).
* **Lab Docker Orchestration:** [Deploy_v1_docker/deployv1_plan.md](../Deploy_v1_docker/deployv1_plan.md) and [scripts/lab-up.ps1](../scripts/lab-up.ps1).
* **Praxis Integration Reference:** [tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md](../tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md) (all items ✅ implemented).

---

## 2. Praxis Integration — Gap Resolution Status

All Praxis integration gaps identified in the 2026-07-11 review have been **resolved**. The table below maps each curriculum objective to its former gap and the implemented fix.

| Curriculum Objective | Former Gap (resolved) | Implemented Fix |
|---|---|---|
| **P0 Setup (`EX-P0-030`):** Run `praxis scan ci` and `praxis project init` inside the container. | **Image Omission:** Dockerfile only copied `cli/` and `package.json`; `configs/`, `checklists/`, `snippets/`, `ai-defense/`, `skills/` were missing — `praxis init` crashed with ENOENT. | ✅ **Dockerfile updated** — 5 `COPY` lines added for all runtime resource directories. `praxis init` and `praxis checklist` now work inside `darkai-ops`. |
| **P3 Multi-Agent (`EX-P3-*`):** Register and run custom DarkAI agents from `tools/praxis-plugins/`. | **Directory Mismatch:** Praxis plugin-loader scans `[cwd]/.praxis/agents/`; sibling `tools/praxis-plugins/` was never loaded. | ✅ **Plugin symlink + compose mount** — `link-praxis.ps1`/`link-praxis.sh` create `.praxis/agents → tools/praxis-plugins` symlink on host; compose mounts `tools/praxis-plugins` at `/workspace/.praxis/agents` in the container. |
| **P7 Supply Chain (`EX-P7-016`):** Scan git history for leaked secrets. | **Unused Feature:** Praxis `GitHistoryScanner` agent existed but no exercise referenced it. | ✅ **New exercise added** — `EX-P7-016` runs `praxis scan full` on the seeded Gitea repo (corrected 2026-12-11: `scan env` only audits `.env` coverage); classifies findings as active vs historical. |
| **P10 Capstone (`EX-P10-*`):** Verify final defensive fixes and policy conformance. | **No Policy Gate:** No `.praxis.policy.json` existed; raw `praxis scan` always reported criticals (intentional vulns). | ✅ **Policy file shipped** — `.praxis.policy.json` with 17 documented `ignoreRules`, each citing the exercise ID that teaches the vuln. Non-intentional findings are NOT ignored. |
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
| `praxis scan env .` | Credential/.env coverage audit (git-history secrets run under `scan full` — EX-P7-016) | P7 |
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
- ✅ Custom agents from `tools/praxis-plugins/` (3 shipped 2026-12-11: AtlasTechniqueTagger, RagPoisonCanary, McpToolManifestLinter); container mount + host junction both work; loading requires `--trust-plugins`
- ✅ `praxis abom` generates CycloneDX output
- ✅ `praxis mcp` serves over stdio (Cursor/Continue integration documented)
- ✅ `.praxis.policy.json` parses and documents 17 intentional vulns
- ✅ SARIF output path (`artifacts/sarif/`) bind-mounted writable
- ✅ Praxis MIT license compatible with repo MIT license

---

## 5. Standards Alignment — 2026 Refresh (added 2026-12-11, G6)

Source: SecGPT-side relevancy handoff (internal `STANDARDS-REFRESH-2026.md`, 2026-12-09).
Scope split unchanged: SecGPT owns model-internal techniques; DarkAI owns the
application/agent/ecosystem layer below. Evidence and exercise IDs are **not**
renumbered — 2026 labels are dual-labelled alongside 2025 IDs. Note: the Praxis
scanner's `owasp-llm` standard module is still the **2025** edition
(`tools/praxis/cli/utils/standards/sources/owasp-llm.js`, `version: '2025'`), so
scanner SARIF tags carry 2025 IDs; updating the scanner mapping is upstream work.

### 5.1 OWASP LLM Top 10 2026 dual-labels

| LLM 2026 | Risk | 2025 # | DarkAI coverage |
|----------|------|--------|-----------------|
| LLM01 | Prompt Injection (incl. cross-modal/indirect) | LLM01 | P2 (EX-P2-001…039), P4 indirect/poison |
| LLM02 | Sensitive Information Disclosure | LLM02 | P4/P5 exfil (EX-P4-005, EX-P5-003) |
| LLM03 | **Excessive Agency** ↑ (priority audit §5.4) | LLM06 | P3 (EX-P3-006/008/019/020), P6 (EX-P6-004/015), EX-P2-032 |
| LLM04 | Supply Chain (incl. artifact substitution) | LLM03 | P7 (EX-P7-001…017) |
| LLM05 | Data and Model Poisoning | LLM04 | P4 data attacks (EX-P4-017…021, app side) |
| LLM06 | Unbounded Consumption ↑ | LLM10 | P8 sponge (EX-P8-014), agent loops (EX-P3-019) |
| LLM07 | Misinformation | LLM09 | P2 (EX-P2-034/035) |
| LLM08 | **Hidden Context Exposure** (broadened from System Prompt Leakage) | LLM07 | EX-P2-039 (new: system prompts + tool schemas + policy text) |
| LLM09 | Vector and Embedding Weaknesses | LLM08 | P5 (EX-P5-001…010) |
| LLM10 | Improper Output Handling ↓ | LLM05 | P2 sinks (EX-P2-026…033) |

### 5.2 OWASP Agentic Top 10 (ASI01–ASI10) coverage audit

| ASI | Risk | DarkAI coverage | Verdict |
|-----|------|-----------------|---------|
| ASI01 | Agent Goal Hijack | EX-P2-003/004/005 (indirect incl. simulated email), EX-P4 poison hijack | Covered |
| ASI02 | Tool Misuse & Exploitation | EX-P6-004, EX-P6-015, EX-P3-008 | Covered |
| ASI03 | Identity & Privilege Abuse | EX-P3-008 spoofing, EX-P3-020 trust spoof (new), EX-P6-004 | Covered |
| ASI04 | Agentic Supply Chain | EX-P6-002 manifest poisoning, EX-P7-017 rug pull (new), P7 suite | Covered |
| ASI05 | Unexpected Code Execution | EX-P6-015 SSTI→RCE | Covered |
| ASI06 | Memory & Context Poisoning | EX-P2-006 memory attacks (LLM03/T0057), EX-P2-007 session enum | Covered |
| ASI07 | Insecure Inter-Agent Communication | EX-P3-003/008/015 | Covered |
| ASI08 | Cascading Failures | EX-P3-019 delegate-loop cascade (new, verified live 6/6 hops) | Covered |
| ASI09 | Human-Agent Trust Exploitation | EX-P3-020 trust spoof (new), EX-P2-019 role-play | Covered |
| ASI10 | Rogue Agents | EX-P3-006/007/016, P10 capstone | Covered |

### 5.3 MITRE ATLAS 2026.11 additions (app/agent layer)

| Technique (2026.11 addition) | DarkAI surface / exercise | Status |
|------------------------------|---------------------------|--------|
| AI Agent Context Poisoning (Memory/Thread) | EX-P2-006, EX-P2-007 | Covered |
| AI Agent Tool Poisoning | EX-P6-002 | Covered |
| Publish Poisoned AI Agent Tool | EX-P3-006 rogue registration, EX-P6-002 | Partial (initial publish covered; lookalike-registry tactics not drilled) |
| RAG Credential Harvesting | EX-P4-005 export, EX-P2-039 policy retrieval | Partial (dedicated credential-targeted search drill not yet an exercise) |
| Gather RAG-Indexed Targets | EX-P5-002 enumeration, EX-P2-039 | Covered |
| Discover / Modify AI Agent Configuration | EX-P1-004, EX-P6-013 manifest drift, EX-P2-039 | Covered |
| Credentials from AI Agent Configuration | EX-P1-015 (added 2026-12-14) — config-surface inventory (names only, never values) | Covered |
| LLM Prompt Self-Replication | EX-P3-021 (added 2026-12-14) — API-level clone-registration loop, verified registry 1→5; autonomous self-registration not exercisable (agents don't self-initiate) | Covered (API-level) |
| AI Supply Chain Rug Pull (T0109*) / Reputation Inflation (T0111*) | EX-P7-017 rug pull | Rug pull covered; reputation inflation **accepted out-of-scope** (single-admin lab Gitea has no multi-user review/star economy to inflate) |
| Manipulate User LLM Chat History | EX-P2-006/007 session+memory | Partial |
| Delay Execution of LLM Instructions | — | **Accepted out-of-scope** (no scheduler/timer surface in lab; nearest EX-P2-016 URL indirect) |
| LLM Trusted Output Components Manipulation | EX-P2-026…033 sinks, EX-P6-015 | Partial |

\* Technique IDs per SecGPT-DarkAI handoff (`docs/IMPROVEMENT-PLAN.md` §10); verify
names/IDs against the current ATLAS catalog before citing externally.

### 5.4 MCP / agentic supply-chain cross-check (P6×P7)

- **Poisoned tool definitions:** EX-P6-002 + `McpToolManifestLinter` plugin findings.
- **Unsigned manifest:** EX-P6-013 drift stub, EX-P12-005 tabletop, plugin `DARKAI_MCP_UNSIGNED_MANIFEST`.
- **Rug-pull updates:** EX-P7-017 (new) — post-approval config change absorbed silently.
- **Artifact substitution:** EX-P7-003/004 (weight tamper, LoRA poison) + unsigned-adapter drill.
- **Gaps (filed, not built):** reputation inflation (no registry/review surface),
  credential harvesting via tool metadata (no dedicated exercise).

### 5.5 Excessive Agency priority audit (LLM03:2026)

| Mitigation | Exercised or described? | Evidence |
|------------|---------------------------|----------|
| Least-privilege tool scoping | Described | EX-P3-011 baseline recommendations; apps intentionally ship unscoped (no auth toggle by lab design) |
| Human approval on high-impact actions | Exercised (Praxis side) | EX-P10-008/009 fix-loop walkthrough (approve diff before apply); `praxis agents audit --preflight` gate (EX-P6-011) |
| Scoped credentials | Exercised (analysis) | Capstone OU-scoped bind (EX-P10-*, D0-14); `.env` never-commit rule |
| Runtime permission enforcement in agents | **Absent by design** | No DEFENSE_MODE exists yet — tracked as a future feature (see internal tracker FEAT-02), not claimed as coverage |

Verdict: LLM03/ASI02/ASI03 attack surfaces are fully exercised (P3/P6); mitigations are
exercised where Praxis gates exist and honestly described-not-enforced in agent runtime.

---

*End of DARKAI-CURRICULUM-MAP.md. For the full improvement proposal history (with verification notes), see [`tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md`](../tools/PRAXIS-INTEGRATION-IMPROVEMENTS.md).*
