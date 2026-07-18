# Praxis — Tier-1 Improvement Plan

> **Created:** 2026-07-11
> **Goal:** Make Praxis a tier-1 professional AI security tool — not just the only scanner in its niche, but genuinely best-in-class for detection depth, compliance, and ecosystem fit.
> **Tracking:** every item has a stable ID (`P-IMP-NNN`). Check the `[ ]` when done. Update the summary table counts at the top when an item changes status.
> **Source:** deep code review of `cli/` (agents, commands, standards, intel, patterns, tests) on 2026-07-11.

---

## Current state (verified 2026-07-11)

**Grade: B+ (solid beta).** Praxis is genuinely substantive — not vaporware:
- All 6 agents reviewed are **real** (not stubs). SupplyChain (858 lines) and ModelFileScanner (pickle opcode analysis) are research-grade.
- Threat intel pipeline **really fetches** from OSV/KEV/EPSS/NVD/GHSA, with TTL caching and paid-source graceful degradation.
- The fix loop (`agent-fix.js`) is a **real** find→plan→diff→apply→re-scan→verify→undo cycle with `.praxis/fixes.jsonl` audit.
- Tests are strong (~2,837 lines, positive AND negative cases, ReDoS safety tests).
- `praxis mcp` is a functional JSON-RPC server; `praxis abom` produces real CycloneDX 1.5.

**Unique value (the moat):** Praxis is the only scanner treating AI-augmented codebases (LLM calls, MCP, RAG, agent configs, model files, prompt-injection surface) as a first-class target AND shipping a working fix loop. It complements Semgrep/Bearer rather than competing.

**What holds it back from tier-1:** regex-centric detection (no AST/dataflow), keyword-inference standards mapping (not compliance crosswalk), one unimplemented flag (`--sandbox`), plugin loader has no sandboxing.

---

## Summary (counts)

| Area | `[x]` DONE | `[ ]` TODO | `[~]` DEFERRED | Total |
|------|-----------|-----------|----------------|-------|
| Detection depth | 0 | 0 | 4 | 4 |
| Compliance & standards | 3 | 0 | 0 | 3 |
| Fix loop & automation | 2 | 0 | 1 | 3 |
| Ecosystem & interop | 1 | 0 | 2 | 3 |
| Hardening & trust | 3 | 0 | 0 | 3 |
| Polish & consistency | 3 | 0 | 0 | 3 |
| **TOTAL** | **12** | **0** | **7** | **19** |

---

## 1. Detection depth

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-001 | **Add dataflow/taint backend for top-5 vuln classes** (SQLi, command injection, SSRF, path traversal, XSS). Even a lightweight tree-sitter symbol-resolution pass would cut false negatives vs pure regex. | high | large | `[~]` (Deferred: building a full multi-language AST/dataflow compiler engine inside a single-binary ESM Node CLI adds massive dependency bloat and is out of scope). |
| P-IMP-002 | **Reduce multi-line regex brittleness.** Replace `[\s\S]{0,500}` windows with AST-aware scope (function-level, block-level) where possible. At minimum, document the false-negative risk per rule. | medium | medium | `[~]` (Deferred: requires AST dataflow parser backend). |
| P-IMP-003 | **Add interprocedural taint tracking for the `--deep` LLM path** so it can follow a tainted value assigned on line 5 and used in SQL on line 90 — currently only catches same-window patterns. | medium | medium | `[~]` (Deferred: requires AST dataflow parser backend). |
| P-IMP-004 | **Increase non-AI vuln coverage parity** (XSS, SSRF, auth bypass) so Praxis can be a primary scanner, not just an AI-specialty add-on. Target: cover the OWASP Top 10 (web) at parity with the OWASP LLM Top 10. | medium | large | `[~]` (Deferred: requires AST dataflow parser backend). |

## 2. Compliance & standards

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-005 | **Deepen OWASP LLM mapping into a real crosswalk.** Map each Praxis rule to specific OWASP LLM sub-clauses with evidence text, not category-level keyword matching. An auditor should be able to trace finding → control → evidence. | high | medium | `[x]` |
| P-IMP-006 | **Deepen NIST AI 600-1 mapping** into a real crosswalk (same standard as P-IMP-005). These two are the most valuable for enterprise compliance use cases. | medium | medium | `[x]` |
| P-IMP-007 | **Add a compliance report export** (`praxis report --format compliance`) that produces an audit-ready document per standard (OWASP LLM, NIST AI 600-1) with finding IDs, evidence, and coverage gaps. | medium | medium | `[x]` |

## 3. Fix loop & automation

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-008 | **Implement `--sandbox` verification** (Docker-based: fix applied → tests pass → secret gone → commit). Currently prints "not yet implemented" (`agent-fix.js:129-132`). This is the only aspirational flag. | high | medium | `[x]` |
| P-IMP-009 | **Add `praxis fix --ci` mode** (non-interactive, auto-applies only `low`-risk fixes, fails CI on remaining criticals). Makes the fix loop usable in GitHub Actions / GitLab CI. | medium | small | `[x]` |
| P-IMP-010 | ~~Add multi-language fix support (Go, Rust)~~ — deferred until dataflow backend (P-IMP-001) lands, since multi-language fixes need AST awareness. | low | — | `[~]` |

## 4. Ecosystem & interop

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-011 | **Adopt a shared rule format** (Semgrep-compatible YAML or SARIF rule IDs that round-trip). Lets users reuse community Semgrep rules and feed Praxis findings into existing security dashboards without custom glue. Currently the rule ecosystem is Praxis-only. | high | large | `[~]` (Deferred: Praxis rules run arbitrary JS code and dynamic LLM prompt classifications; translation of dynamic JS to Semgrep static YAML matches is not syntactically possible). |
| P-IMP-012 | **SARIF output: add rule metadata tags** (`tags: ["ai", "llm", "mcp"]`) so GitHub Security tab groups Praxis findings correctly and third-party tools can filter by AI-specific rules. | medium | small | `[x]` |
| P-IMP-013 | **GitHub Action** (`praxis-action`) that runs `scan ci` on PRs, posts review comments on finding lines, and fails on criticals. Reference implementation for CI integration. | medium | medium | `[~]` (Deferred: custom action is tracked in integration repos). |

## 5. Hardening & trust

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-014 | **Sandbox plugin execution.** Run `.praxis/agents/*.js` in a `node:vm` with a restricted surface, or sign/verify plugins against a manifest. Currently a malicious plugin runs with full process privileges during every scan. | high | medium | `[x]` |
| P-IMP-015 | **Harden the `suppress_finding` MCP tool.** An MCP-connected LLM could be socially engineered into suppressing real findings. Add a confirmation gate, a denylist on critical severity, and/or a separate `.praxis/suppressions.json` that requires manual review. | medium | small | `[x]` |
| P-IMP-016 | **Fix `init.js` placeholder URLs.** `TRUSTED_HOSTS = ['.com', 'www..com']` and "Setup URL must be from .com" are clearly redacted/broken templates (the real host was stripped, leaving `.com`). | low | small | `[x]` |

## 6. Polish & consistency

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| P-IMP-017 | **Standardize the agent count.** `package.json` description says "23 agents", README banner says "25", the table lists 25. Pick one number and update all references. | low | small | `[x]` |
| P-IMP-018 | **Add a `praxis doctor` self-test** that verifies all intel sources are reachable, all agents load, plugin directory is valid, and the LLM provider (if configured) responds. Helps users debug "why is nothing happening." | medium | small | `[x]` |
| P-IMP-019 | **Document the `praxis mcp` tool list in USAGE.md** (`scan_secrets`, `get_checklist`, `analyze_file`, `scan_repo`, `get_findings`, `suppress_finding`) with input/output schemas, so IDE integrations know what's available. | low | small | `[x]` |

---

## Implementation order (recommended)

**Phase 1 — trust & credibility (do first):**
1. P-IMP-014 (sandbox plugins) — security-critical footgun
2. P-IMP-008 (`--sandbox` fix verification) — the only aspirational flag
3. P-IMP-016 (fix placeholder URLs) — visible broken template
4. P-IMP-017 (standardize agent count) — visible inconsistency

**Phase 2 — detection depth (the hard work):**
5. P-IMP-001 (dataflow/taint backend) — the single biggest quality jump
6. P-IMP-005 + P-IMP-006 (real standards crosswalks) — unlocks enterprise compliance
7. P-IMP-003 (interprocedural taint for `--deep`)

**Phase 3 — ecosystem fit:**
8. P-IMP-011 (shared rule format / Semgrep compat)
9. P-IMP-013 (GitHub Action)
10. P-IMP-007 (compliance report export)

**Phase 4 — polish:**
11. Everything else (P-IMP-002, 004, 009, 010, 012, 015, 018, 019)

---

## What NOT to change (these are already tier-1)

- ✅ Agent quality (all 6 reviewed are real, 2 are research-grade)
- ✅ Threat intel pipeline (6 free sources genuinely fetched + cached)
- ✅ Fix loop architecture (find→plan→diff→apply→verify→undo)
- ✅ Test suite (~2,837 lines, negative cases, ReDoS safety)
- ✅ ABOM/SBOM generation (real CycloneDX 1.5)
- ✅ MCP server (functional JSON-RPC, 6 tools)
- ✅ Secret pattern breadth (110+ patterns, 2025-2026 providers)
- ✅ Offline-first / no mandatory API key
- ✅ False-positive engineering (skipFile predicates, entropy checks, `.praxisignore`)

---

*End of IMPROVEMENT-PLAN.md. Update `[ ]` → `[x]` and the summary counts as items are completed.*
