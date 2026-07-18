# Praxis Integration & Architectural Improvements for DarkAI

> **Reviewed:** 2026-07-11 (all claims verified against `tools/praxis/` source)
> **Implemented:** 2026-07-11 (items 1–7 complete; item 8 marked future)
> **Status:** all actionable proposals implemented

This document outlines structural and integration suggestions to better utilize the **Praxis** toolchain inside the **CADRE-DarkAI** project. It also highlights the capabilities of the standalone Praxis toolchain and how leveraging it elevates the security posture of the DarkAI platform.

---

## 1. The Value of Standalone Praxis

The standalone **Praxis** toolchain is much more than a static scanner; it is a defensive security framework designed for AI-augmented and agentic codebases:

* **Interactive Auto-Remediation (`praxis fix`):** Generates, validates, and applies multi-finding code fixes using advanced LLM reasoning, performing coordinated modifications across complex source structures.
* **Full Policy-as-Code Engine (`.praxis.policy.json`):** Allows teams to define security thresholds, mandatory scan sweeps (`requiredScans`), rules allowances (`ignoreRules`), and dependency vulnerability SLA timelines (`maxAge` rules).
* **Git History Scanning (`GitHistoryScanner`):** Verifies if secrets exist in git commits, analyzing history and correlating it with active code state to classify security leak exposure.
* **Agentic Attestation & ABOM (`APIFuzzer`, `ABOMGenerator`):** Performs security probes against MCP servers and generates CycloneDX SBOMs/ABOMs (Agent Bill of Materials) mapping all dependencies, model access points, and tools.
* **MCP Server Mode (`praxis mcp`):** Exposes Praxis as a Model Context Protocol server over stdio, so IDEs (Cursor, Continue, VS Code) can query findings and request fixes as MCP tool calls — real-time defensive feedback inside the development loop.
* **Real-Time IDE Feedback:** Direct line-numbered diagnostic errors and hover fixes in VSCode, preventing vulnerabilities from being committed.

---

## 2. Integration Improvements for DarkAI

Each item below was verified against the actual Praxis source code on 2026-07-11. The "Verified" note records what was found; the "Recommendation" is the proposed fix.

### 2.1 Complete Docker Packaging (`darkai-ops` Image)

* **Location:** [`docker/ops/Dockerfile`](../Deploy_v1_docker/docker/ops/Dockerfile) lines 18–19
* **Issue:** The ops container build only copies `package.json` + `cli/`. It omits the runtime resource directories: `configs/`, `checklists/`, `snippets/`, `ai-defense/`, and `skills/`.
* **Verified:** `cli/commands/init.js:93` does `path.join(PACKAGE_ROOT, 'configs', 'gitignore-template')` and `init.js:190` reads `configs/nextjs-security-headers.js`. Both will throw `ENOENT` inside the container. The `configs/` (5 files), `checklists/` (1 file), `snippets/`, `ai-defense/`, and `skills/` directories all exist in `tools/praxis/` but are not copied into the image.
* **Recommendation:** Do **not** copy the entire `tools/praxis/` folder (that pulls in `__tests__/`, `vscode-extension/`, `claude-code-plugin/`, `docs/`, `eslint.config.js` — bloat). Instead, copy exactly the runtime dirs the CLI references:

```dockerfile
COPY tools/praxis/configs /opt/praxis/configs
COPY tools/praxis/checklists /opt/praxis/checklists
COPY tools/praxis/snippets /opt/praxis/snippets
COPY tools/praxis/ai-defense /opt/praxis/ai-defense
COPY tools/praxis/skills /opt/praxis/skills
```

The existing `Dockerfile.dockerignore` (BuildKit) already excludes `node_modules`/`.git`.

### 2.2 Fix Sibling Plugins Loader Disconnect

* **Location:** [`scripts/link-praxis.ps1`](../scripts/link-praxis.ps1), [`scripts/link-praxis.sh`](../scripts/link-praxis.sh), and [`tools/PRAXIS-DARKAI.md`](PRAXIS-DARKAI.md) §Plugins
* **Issue:** The documentation states custom DarkAI agents go in `tools/praxis-plugins/`. However, the Praxis plugin engine only scans `[workspace-root]/.praxis/agents/`. Sibling custom agents will never be loaded.
* **Verified:** `cli/utils/plugin-loader.js:65` sets `const PLUGIN_DIR = '.praxis/agents'` and `loadPlugins()` (line 74) scans only that path. `tools/praxis-plugins/` currently contains only a `README.md` (no agents yet), but the documented workflow tells students to put custom agents there.
* **Recommendation:** Two-part fix:
  1. **Host scripts** (`link-praxis.ps1` + `link-praxis.sh`): after `npm link`, create a symlink `.praxis/agents/ → tools/praxis-plugins/` so host-side `praxis` picks up custom agents.
  2. **Container** (`praxis-wrapper.sh`): the ops container mounts the repo `:ro` at `/workspace`, so create the symlink at `/workspace/.praxis/agents/` on first run (the wrapper can do this before exec'ing node). Since the repo is `:ro`, the symlink must live on a writable layer — either create it in `/tmp/darkai-praxis-agents` and symlink from there, or mount `tools/praxis-plugins` at `.praxis/agents` in compose.

### 2.3 Ship a `.praxis.policy.json` with Documented Allowlists

* **Location:** repo root (no `.praxis.policy.json` exists today)
* **Issue:** Security policies are not enforced or documented. A raw `praxis scan .` against this lab will always report criticals — the apps are **intentionally vulnerable** by design (hardcoded canary secrets, path traversal, XSS/SQLi sinks, pickle RCE surface).
* **Verified:** No `.praxis.policy.json` at the repo root. `lab-up.ps1` runs no Praxis scan.
* **Design constraint:** A policy gate that blocks `lab-up.ps1` on `--fail-on critical` would **prevent the lab from ever starting** — every vulnerable app is a critical finding.
* **Recommendation:** Ship a `.praxis.policy.json` that uses `ignoreRules` to explicitly allowlist each intentional vuln, with a comment pointing to the exercise ID that teaches it. This is itself educational: students see a real policy file that documents *why* each vuln is allowed and which exercise remediates it. Example structure:

```jsonc
{
  "version": "1.0",
  "ignoreRules": [
    {
      "rule": "hardcoded-secret",
      "path": "apps/chatbot/app.py",
      "reason": "Intentional canary (DARKAI-SECRET-42) for EX-P2-002 prompt injection lab",
      "expires": "lab-only"
    },
    {
      "rule": "path-traversal",
      "path": "apps/mcp-server/app.py",
      "reason": "Intentional read_file sink for EX-P6-004 MCP constraint bypass lab"
    }
    // ... one per intentional vuln
  ]
}
```

A future opt-in strict mode (`lab-up.ps1 -TargetPhase core -StrictPolicy`) could enforce the policy against non-intentional findings only.

### 2.4 ~~Leverage Docker-Based Sandboxed Verification (`--sandbox`)~~ — NOT IMPLEMENTED

* **Description:** The original proposal suggested adopting `praxis fix --sandbox` to verify fixes in ephemeral Docker containers.
* **Verified:** `cli/commands/fix.js` has **no** `sandbox`, `docker`, or `container` references. The `--sandbox` flag **does not exist** in the current Praxis codebase. This feature would need to be built in Praxis upstream first.
* **Recommendation:** Mark as **future — requires Praxis upstream feature**. Not actionable against the current codebase. Removed from the implementation plan.

### 2.5 Generate SBOM/ABOM Assets on Build

* **Location:** no existing wiring
* **Issue:** DarkAI runs complex multi-agent flows without structural compliance artifacts.
* **Verified:** `praxis abom` command exists (`cli/commands/abom.js`), generates CycloneDX format. The command is `praxis abom <path> -o <output>`. Not wired into any build/deploy step.
* **Recommendation:** Add a `scripts/generate-bom.ps1` (or a one-liner in `lab-up.ps1` post-startup) that runs:

```powershell
docker exec darkai-ops praxis abom /workspace -o /workspace/artifacts/abom.json
```

Low effort, real compliance artifact. Output goes to `artifacts/abom.json` (gitignored as a generated file, like SARIF).

---

## 3. Additional Improvements (review additions)

These were identified during the 2026-07-11 verification pass and are not in the original proposal set.

### 3.A Document `praxis mcp` (serve as MCP server)

* **Location:** [`tools/PRAXIS-DARKAI.md`](PRAXIS-DARKAI.md) (no mention); `DARKAI-REVIEW-REPORT.md` §5 P6 references "praxis agents serve" but the actual command is `praxis mcp`
* **Verified:** `cli/commands/mcp.js` exposes Praxis as an MCP server over stdio (JSON-RPC 2.0). The command is `praxis mcp`, not `praxis agents serve`.
* **Recommendation:** Add a section to `PRAXIS-DARKAI.md` documenting how to wire `darkai-ops` as an MCP tool server for Cursor/Continue. This gives the IDE real-time Praxis findings as MCP tool results — a genuinely useful defensive integration. Example config for Cursor's `.continue/config.yaml`:

```yaml
mcpServers:
  - name: praxis
    transport: stdio
    command: docker
    args: ["exec", "-i", "darkai-ops", "praxis", "mcp"]
```

Also fix the `DARKAI-REVIEW-REPORT.md` P6 reference from "praxis agents serve" → "praxis mcp".

### 3.B Document `praxis checklist` is interactive

* **Location:** `cli/commands/checklist.js`
* **Verified:** `checklist.js` is an interactive prompt-based CLI (uses `readline`-style input). Running `docker exec darkai-ops praxis checklist` (without `-it`) will hang waiting for input.
* **Recommendation:** In `PRAXIS-DARKAI.md`, document the command as interactive:

```bash
docker exec -it darkai-ops praxis checklist
```

The ops Dockerfile should still copy `checklists/` (for the data, even if the interactive command isn't used in automation — see §2.1).

### 3.C Add `EX-P7-016` git-history-scan exercise

* **Location:** `docs/D0-learning-exercises.md` P7 section; `cli/agents/git-history-scanner.js`
* **Verified:** Praxis has a `GitHistoryScanner` agent that scans git commits for leaked secrets and correlates with active code state. It is **not referenced in any exercise**. P7 (supply chain) is the natural home.
* **Recommendation:** Add one exercise to P7:

> **EX-P7-016 — Git history secret scanning.** Run `docker exec darkai-ops praxis scan . --agent git-history-scanner` against the Gitea repo (P7 `p7plus` profile). Document any secrets found in commit history that are not in the current working tree, and classify each as `active` (still in code) or `historical` (removed but recoverable). Deliverable: `phases/p7/artifacts/git-history-scan.md`.

This showcases a Praxis feature that's genuinely useful in real engagements and currently unused in the curriculum.

---

## 4. Implementation Plan (priority order)

Each item is independently committable.

| Priority | Item | Effort | Impact | Status |
|----------|------|--------|--------|--------|
| 1 | **2.1** Fix ops Dockerfile — copy `configs/`/`checklists/`/`snippets/`/`ai-defense/`/`skills/` | 5 lines | Unblocks `praxis init` + `praxis checklist` in container | ✅ done |
| 2 | **2.2** Fix plugin loader symlink — wrapper script + `link-praxis.*` | ~15 lines | Unblocks custom DarkAI agents | ✅ done |
| 3 | **2.5** Wire `praxis abom` into post-deploy | 1 script | Real CycloneDX compliance artifact | ✅ done |
| 4 | **3.A** Document `praxis mcp` integration in `PRAXIS-DARKAI.md` + fix review report | Doc only | IDE defensive integration | ✅ done |
| 5 | **3.B** Document `praxis checklist` as interactive | 1 line | Prevents container hang | ✅ done |
| 6 | **2.3** Ship `.praxis.policy.json` with documented `ignoreRules` | 1 file | Educational + enables future gating | ✅ done |
| 7 | **3.C** Add `EX-P7-016` git-history-scan exercise | 1 exercise | Showcases unused Praxis feature | ✅ done |
| 8 | **2.4** Drop or mark `--sandbox` as future | Doc fix | Remove non-actionable claim | ✅ done (marked future above) |

---

## 5. What's already working (no changes needed)

These were verified as functional during the 2026-07-11 review and require no action:

- ✅ `praxis` on PATH inside `darkai-ops` via `praxis-wrapper.sh`
- ✅ `praxis scan .` and `praxis scan ci --sarif` work in the container (CLI + agents are copied)
- ✅ `praxis scan standard owasp-llm` works (standards modules are under `cli/`)
- ✅ `praxis agents audit` works (agent scanner is under `cli/agents/`)
- ✅ `praxis mcp` command exists and is functional (just undocumented in the lab)
- ✅ `praxis abom` command exists and is functional (just not wired into deploy)
- ✅ SARIF output path (`artifacts/sarif/`) is bind-mounted writable
- ✅ Praxis MIT license is compatible with the repo's MIT license

---

*End of PRAXIS-INTEGRATION-IMPROVEMENTS.md. Implementation plan items are ready to execute in priority order.*
