# CADRE-DarkAI — Public Release Readiness

> **Created:** 2026-07-11 (post-smoke-test review)
> **Updated:** 2026-07-11 (post Step 0/2/3 execution)
> **Status:** NOT READY for public release. Engineering is sound; blockers are IP/legal/provenance.
> **Owner:** User (de-entanglement decisions)
> **Companion:** `SESSION.md` §3 (2026-07-11 entries), `CHECKLIST.md` (all items complete), `artifacts/reports/profile-smoke-20260711-021835.md` (8/8 PASS)

---

## TL;DR

The lab **works** — all 8 docker profiles pass smoke, all apps emit audit events, no real secrets are tracked, Praxis is MIT. De-entanglement work for the defined release-facing doc set is complete, and synthetic-audit redaction is fixed. Current scan on **2026-07-11** shows **35 files** matching course/trademark terms (`offsec|hackthebox|htb academy|AI-300|COAE`), **17 files** with intentional lab-IP references, and **0 direct course-path markers**.

**Estimated de-entanglement effort:** completed for the 8 release-facing docs in scope; remaining cleanup is optional or historical/internal.

---

## 1. What's verified working (engineering)

These were confirmed by the 8-profile docker smoke test (all PASS) and a code-level review of endpoint contracts + audit emission + config consistency.

- ✅ **All 8 profiles healthy**: p2/p3/p4/p6/p7/p8/observability/full — no missing services, clean teardown.
- ✅ **No real secrets tracked.** The only `sk-`/`AKIA`/`glpat-` hits are synthetic test fixtures in `tools/praxis/cli/__tests__/agents.test.js` (e.g. `sk-proj-abc123xyz`, `AKIAIOSFODNN7EXAMPLE` — AWS's well-known docs example). Canary secrets (`DARKAI-SECRET-42`, `DARKAI{...}` flags) are intentional lab targets, clearly marked as canaries.
- ✅ **`.env` is NOT tracked** — verified via `git ls-files --error-unmatch Deploy_v1_docker/.env` (returns "did not match"). Only `.env.example` (placeholders) ships.
- ✅ **Praxis is MIT licensed** (`tools/praxis/LICENSE`, `package.json` `"license": "MIT"`).
- ✅ **All 7 vulnerable apps emit schema-v2 audit events**; memory poisoning is now auditable (`memory_write`); stub backend no longer leaks the canary secret; chatbot OpenAI shim works; rag `/answer` does retrieval-augmented generation.
- ✅ **OLLAMA_PORT host override** (`11434`→`11435`) is properly handled: `.env.example` keeps `11434` as the documented default; `.env` + `INSTALL.md` document the override; no hardcoding.
- ✅ **Compose hardening** documented including the `darkai-infra` `cap_drop: []` exception (Gitea needs caps for SSH/git).

---

## 2. Blockers (MUST fix before public)

### B1 — Residual course/trademark references outside the release-facing set

The scoped de-entanglement pass is complete for the 8 release-facing docs. Remaining hits are mostly in internal/historical docs and some vulnerable-lab content notes. Before broad public release, decide whether to keep those files private/internal or run a repo-wide terminology cleanup.

**Current status:** reduced and controlled, but not globally zero.

### B2 — Direct course-path markers

Resolved. Current scan finds zero direct course-path markers.

### B3 — Synthetic audit redaction mismatch

Resolved. The generator now applies redaction before writing `prompt_redacted` / `response_redacted`, and the sample JSONL reflects redacted lab-IP content.

### B4 — `darkai-triage` has no license declared

`tools/darkai-triage/package.json` has `"name": "darkai-triage"`, `"version": "0.2.0"` but **no `"license"` field**, no author, no repository URL. For a public release, declare a license. Note: triage is a fork of the ASF Triage tool — verify the upstream license (ASF tools are typically Apache 2.0) and either inherit it or declare your own.

### B5 — Root `LICENSE` says "All Rights Reserved"

Fine for a private repo. For a public release, **decide explicitly**: open-source (MIT/Apache 2.0) or proprietary. "All Rights Reserved" on a public repo means nobody can legally use/fork/contribute — which may be what you want, but state it clearly. If you want community contributions, switch to MIT or Apache 2.0.

---

## 3. Polish (SHOULD fix, not blockers)

### P1 — Uncommitted working-tree changes
Current working tree baseline for this release-prep pass is **32 modified files** (`git status --porcelain` capture), including load-bearing changes:
- `scripts/lab-up.ps1` rewrite (`-TargetPhase`/`-Phase`/`-p`/positional + `--self-test`)
- `-Profile` → `-TargetPhase` rename across docs
- `starlette==0.38.6` added to `apps/vulnerable-sinks/requirements.txt`
- Gitea seed mount path fix (`/data/git/models-seed` → `/seed/models`)

**Fix:** Commit before public. These must go together (the `lab-up.ps1` rewrite and the doc renames are coupled).

### P2 — Lab IP references in docs
Current scan finds **17 files** referencing `192.168.77.x` / `192.168.78.x` / `192.168.79.x`. These are intentional (capstone AD bridge `192.168.77.10`, isolation rules, boundary doc). For public release, either:
- Document clearly that these are example IPs for a hypothetical AD lab, OR
- Genericize to `<your-dc-ip>` / `<lab-subnet>` in docs.

Not a blocker — they're clearly lab-context — but a public reader without the CADRE context may be confused.

### P3 — Internal ecosystem references
`CHECKLIST.md`, `SESSION.md`, `N0-decisions-log.md`, and several phase docs reference sister repos that won't exist for a public user:
- `CADRE/tools/dfir-nexus/`
- `CADRE-Eva7ion`
- `CADRE/tools/red-strike/`
- `CADRE/docs/internal/registry.md`, `ecosystem-organization.md`, `roadmapv2.md`
- Plan 11 (Entra), Plan 12 (umbrella track IDs)

**Fix:** Either trim these, or add a one-paragraph "This lab is part of a private CADRE training ecosystem; those references can be ignored for standalone use" note at the top of the affected docs. Low effort.

### P4 — `SESSION.md` / `CHECKLIST.md` are internal working docs
Both are written in a "cold-start for the next operator session" voice with personal-path assumptions. They're useful internally but read oddly as public-facing docs. Options:
- Keep them (they document the engineering history honestly), OR
- Move to a `docs/internal/` folder marked as engineering logs, OR
- Trim to a public-facing "Project history" summary.

Not a blocker — many public repos ship internal-looking docs — but worth a conscious decision.

---

## 4. De-entanglement action plan (execution status)

Execution status for the current pass.

### Step 0 — Freeze a reproducible baseline (5 minutes)
- [x] Saved metrics artifact: `artifacts/reports/release-readiness-baseline-20260711.md`

  Commands used:
	- `git status --porcelain | Measure-Object`
	- `rg -l -i "offsec|hackthebox|htb academy|AI-300|COAE"`
	- `$coursePath = 'CADRE' + '-Courses\\'; rg -l $coursePath`
	- `rg -l "192\.168\.(77|78|79)\."`
- [x] Recorded exact file lists in that artifact.

### Step 1 — License decisions (you decide, I execute)
- [ ] Root `LICENSE`: MIT / Apache 2.0 / keep "All Rights Reserved"?
- [ ] `darkai-triage`: inherit upstream ASF license / MIT / proprietary?
- [ ] Verify Praxis MIT license is compatible with your root choice.

### Step 2 — Remove course references (B1 + B2 together)
This is the load-bearing pass. Replace course-chapter citations with public-framework citations (ATLAS / OWASP LLM / SAIF / NIST AI 600-1) and remove direct course-path strings from release-facing docs first.

- [x] `README.md`
- [x] `docs/D0-plan.md`
- [x] `Ref/ref_course_sources.md`
- [x] `docs/D0-learning-exercises.md`
- [x] `phases/p0/artifacts/frameworks.md`
- [x] `phases/p11/README.md`
- [x] `Ref/ref_boundary_what_not_to_do.md`
- [x] `CHECKLIST.md`
- [x] `docs/RELEASE-READINESS.md` self-reference cleanup completed
- [~] `SESSION.md` kept as historical internal changelog
- [x] Verification sweep (PowerShell):
	- `rg -l -i "offsec|hackthebox|htb academy|AI-300|COAE"`
	- `$coursePath = 'CADRE' + '-Courses\\'; rg -l $coursePath`
	- remaining hits treated as intentional historical/internal or lab-context content.

### Step 3 — Fix the synthetic audit sample (B3)
- [x] `artifacts/forensics-samples/synthetic-attack-audit.jsonl` fixed (`[REDACTED_LAB_IP]`).
- [x] `tools/forensics/generate_synthetic_audit.py` updated to apply redaction before writing.

### Step 4 — Commit the working tree (P1)
- [ ] Stage and commit the current modified files as a coherent release-prep change set.
- [ ] Verify `git status` clean after.

### Step 5 — Polish (optional, your call)
- [ ] Genericize lab IPs in docs (P2) — or document them as examples.
- [ ] Trim/internalize ecosystem references (P3) — or add a standalone-use note.
- [ ] Decide on SESSION/CHECKLIST public-facing voice (P4).

---

## 5. Evidence (how these findings were verified)

| Finding | Verification command |
|---------|---------------------|
| `.env` not tracked | `git ls-files --error-unmatch Deploy_v1_docker/.env` → "did not match" |
| Praxis MIT | `Get-Content tools/praxis/LICENSE -TotalCount 3`; `Select-String -Path tools/praxis/package.json -Pattern '"license"'` |
| Real-secret scan (PowerShell-native) | `Get-ChildItem -Recurse -File | Select-String -Pattern 'sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|glpat-[A-Za-z0-9_-]{20,}'` (review hits for synthetic fixtures) |
| Course/trademark footprint (current 2026-07-11) | `rg -l -i "offsec|hackthebox|htb academy|AI-300|COAE"` → **35 files** |
| Direct course-path marker (current 2026-07-11) | `$coursePath = 'CADRE' + '-Courses\\'; rg -l $coursePath` → **0 files** |
| Lab IP refs (baseline 2026-07-11) | `rg -l "192\.168\.(77|78|79)\."` → **17 files** |
| Working-tree delta (baseline 2026-07-11) | `git status --porcelain | Measure-Object` → **32** |
| Smoke test | `artifacts/reports/profile-smoke-20260711-021835.md` → 8/8 PASS |
| Triage no license | `Select-String -Path tools/darkai-triage/package.json -Pattern '"license"'` → no output |

> Note: Commands above were validated in Windows PowerShell. Prior Unix-only examples (`head`, `grep`, `xargs`) are intentionally replaced here for reproducibility.

---

## 6. What stays (clearly safe for public)

- **All lab apps** (`apps/`) — original code, MIT-able, no course content.
- **All attack tools** (`tools/data-attacks/`, `tools/infra-attacks/`, `tools/evasion/`, `tools/garak/`) — original, map to public ATLAS/OWASP techniques.
- **darkai-triage** — fork of ASF Triage (verify upstream license), original modifications.
- **Praxis** — MIT, already public-licensed.
- **Compose stack + Dockerfiles** — original infrastructure.
- **Exercise content** — the actual lab steps are framework-mapped (ATLAS/OWASP), not course-derived; only the *citations* need to change.
- **Forensic evidence model + exercises** — original CADRE work.

---

*End of RELEASE-READINESS.md. Pick up at §4 (action plan) in the next session.*
