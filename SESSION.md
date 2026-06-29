# SESSION.md — CADRE-DarkAI Project Log

> **Cold-start:** Read §1–2, then the latest §3 entry.

---

## 1. Cold-start context

**CADRE-DarkAI** is a private sibling lab for **LLM / RAG / agent / MCP** red team (AI-300 + COAE) with **Praxis** as the defensive scan/fix/verify loop. Isolated on **`192.168.79.0/24`**.

**Not:** main CADRE campaign, Eva7ion EDR lab, or Plan 11 Entra track.

**Praxis:** `tools/praxis/` (nested git). Deprecated: `C:\STUDY\Github\praxis`.

**Stop line (current):** Pre-VM — network spec written; **no VMware VMs created**.

---

## 2. Key documents

| File | Purpose |
|------|---------|
| `docs/D0-plan.md` | Master plan (phases P0–P12) |
| `docs/N0-decisions-log.md` | Locked decisions |
| `docs/lab-network-setup.md` | vmnet4 spec (execute when gate closes) |
| `Ref/ref_boundary_what_not_to_do.md` | 8 isolation rules |
| `tools/PRAXIS-DARKAI.md` | Praxis in-tree + install |

---

## 3. Changelog (newest first)

### 2026-06-29 — Local git init (parent + nested tools)

- **CADRE-DarkAI:** `git init` → `1a292b7` on `master` (scaffold; `tools/praxis/` excluded by `.gitignore`).
- **Red-Strike:** `CADRE/tools/red-strike/.git` → `2a07754` on `master`; parent CADRE `.gitignore` updated.
- **Praxis:** already had nested git → `c173899` on `master` at `tools/praxis/`.

### 2026-06-29 — Praxis moved in-tree (nested git)

- **Moved:** `C:\STUDY\Github\praxis` → `CADRE-DarkAI/tools/praxis/` (git history preserved).
- **Old path:** redirect `README.md` only.
- **Pattern:** Same as `CADRE/tools/dfir-nexus/` — nested git; parent `.gitignore` excludes `tools/praxis/`.
- **Scripts:** `link-praxis.*` now point at in-tree path.

### 2026-06-29 — Pre-build scaffold + Praxis integration (no VMs)

- **Writer:** CADRE-DarkAI.
- **Praxis:** Locked **D0-02** — in-tree `tools/praxis/` with nested git.
- **Created:** README, SESSION, boundary doc, N0-decisions-log, lab-network-setup (spec), P0 stub, .gitignore, cursor rule, apps/phases/artifacts placeholders.
- **Gate §9:** Name ✅, courses ✅, Praxis path ✅; vmnet4 / private git / LLM / GPU / “go P0” still ⏳.
- **Next:** User closes remaining §9 gates → configure vmnet4 → **then** create ops01 + llm01 (first VMs).
