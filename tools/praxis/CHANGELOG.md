# Changelog

All notable changes are documented here.

> **Release status.** Version in `package.json` is **1.3.0** (`praxis-sec`). Entries below trace releases from `0.1.22` → `1.0.0` → `1.2.4`; see `docs/RELEASE-1.3.0.md` for current release verification details.

## 1.3.0 (2026-12-10) - Current Release

See [docs/RELEASE-1.3.0.md](docs/RELEASE-1.3.0.md) for the full release scope and verification record.

- **AI/LLM/ML core alignment (Section C):** red-team creep de-scoped (`scan ai` primary, `praxis redteam <endpoint>` hidden/deprecated in favour of RedStrike); generic web findings no longer inflate AI standards counts (all 8 mappers gated on AI context); deepened LLM01/05/06/07/08/09/10, model-provenance (pinned 40-hex revisions, checksum awareness), RAG isolation, and AI-infra/Terraform checks.
- **SAST engine:** JS/TS + Python parser scope completion (shorthand methods, callback arrows, Python `with`/`try` bodies), import-resolved cross-module dataflow, destructuring taint, CWE-328 weak-hash and wider sink coverage (BenchmarkPython recall 31.6% → 55.1%).
- **Per-source provenance everywhere:** every finding carries `source` (agent / secret scanner / governance / LLM review) through CLI JSON, SARIF, cache, and the Web UI (grouped findings, source filter/chips); skipped agents are named in all JSON surfaces; partial scans surface `scanComplete`/`scanErrors` instead of discarding results.
- **Web UI:** Standards tab rebuilt over all eight standards with synced scan selector, per-source/status/search filters, summary strip, and per-control source breakdowns; scan selector, skipped-agent and intel-staleness visibility throughout.
- **Core completeness fixes:** polling watcher implemented (`watch --poll`), local skills actually analyzed by `scan-skill --all`, swarm covers all 28 agents with enforced budget, DeepAnalyzer/classifier LLM caching on all deep paths, pair-aware AWS/Twilio secret verification with explicit `unverifiable` status, intel-feed extra secret rules consumed under ReDoS/curation gates, `--review` budget plumbing, Semgrep YAML subset import.

## 1.2.4 (2026)

See [docs/RELEASE-1.2.4.md](docs/RELEASE-1.2.4.md) for the full release scope and verification record.

### Earlier 1.0.0 Publish Dogfooding Fixes

Installed the packed tarball into a clean environment and used it. That surfaced four
defects that source-level testing had missed:

- **SARIF `security-severity` reached almost nobody.** Four commands (`scan`, `audit`,
  `red-team`, `ci`) each carried a private SARIF serializer; only `scan standard` used the
  shared one. So `scan ci --sarif results.sarif` — the exact call the GitHub Action makes —
  emitted SARIF with **0 of 12** rules carrying a severity. All four now delegate to
  `cli/core/output/sarif.js`, which also removes their disagreement with each other (one
  gave a `low` finding rule-level `note` but result-level `warning`) and a hardcoded
  driver version of `4.0.0`.
- **SARIF leaked local filesystem paths.** Artifact URIs were normalized with a hardcoded
  `/Praxis/` prefix strip written for this repo's own dogfooding. For a real user
  `C:\Users\alice\projects\myapp\src\db.js` surfaced as `Users/alice/projects/myapp/src/db.js`
  and POSIX paths passed through untouched — publishing the local username and directory
  layout into the target repository's Security tab. URIs are now relativized against the
  scan root.
- **`scan redteam --sarif > results.sarif` wrote a corrupt file.** A score-trend line was
  printed to stdout after the SARIF document, so the redirect captured invalid JSON.
- **A stale intel feed resurrected a fixed false positive.** `PROBE_TP-003` was tightened in
  the bundled threat-pack, but `loadCorpus()` also overlays probes from the cached
  `~/.praxis/threat-intel.json`, which on this machine still held threatpack `1.0.0` — and
  the append-only overlay let it shadow the shipped `1.1` signatures, so ordinary English
  ("when combined with caching" in a code comment) was reported as prompt injection again.
  The bundled seed is now a detection floor and the feed overlay is version-gated: an older
  feed can no longer replace a probe the release already ships, while a newer one still
  applies so `praxis intel update` keeps working.

Two structural tests now forbid a command from hand-building SARIF or hardcoding a driver
version, and the probe tests pin both directions of the version gate.

### Dogfooding

- Praxis now scans itself in CI. **641 → 307 findings, zero criticals.**
- Three real ReDoS vulnerabilities fixed in `scan-skill.js`, `mcp-security-agent.js` (×2) and
  `config-auditor.js`.
- A duplicate `PRAXIS_DEBUG` condition and a severity-precision fix in the
  `REDOS_NESTED_QUANTIFIER` detector (it no longer fires on anchored `^…$` patterns).
- `.praxisignore` plus inline `praxis-ignore` annotations. Note: the annotation must be a
  **trailing comment on the matched line** — on the preceding line it does nothing.

### HTML report

- Rebuilt as a tabbed single-file report: Overview, Agent Coverage, Findings & AST Dataflow,
  Standards Matrix, Agent BOM, Remediation Plan.
- New: OWASP ASI agentic-risk coverage panel, severity distribution bar, per-finding rule IDs,
  extended recon rows, per-agent result threads.
- **Remediation Ledger** — what was applied, and what was declined and why.
- **Score trend** with baseline / too-few-data / real-trend states.
- Tabs are real `href="#tab"` anchors with hash sync, so links and keyboard navigation work.
- Shared theme (`cli/core/output/html-theme.js`) so severity colours, badges and escaping are
  consistent across all HTML surfaces; values interpolated into markup are escaped centrally.
- Fixed a case-sensitivity bug where `CRITICAL` never matched the severity filter, an
  unescaped grade letter, and a severity bar that under-summed when `info` findings were present.

### Web UI — `praxis web`

- Local browser front-end: register projects, run single or concurrent scans, watch live
  progress over SSE, browse findings.
- **Read-only by design** — it does not expose fix application.
- Loopback-only by default; a remote bind requires `--allow-remote` *and* a ≥16-character
  token. Projects are addressed by id, never by a client-supplied path.
- Full threat model in `docs/design/WEB-UI.md`.

### SARIF `security-severity`

- GitHub Code Scanning ranks on the numeric `security-severity` property. Praxis previously
  emitted only SARIF `level`, and its mapping collapsed **critical and high into the same
  value**, so every Code Scanning consumer saw compressed severity.
- Both fields now derive from one table, so they cannot drift:
  critical `9.5` / high `7.5` / medium `5.0` / low `2.5` / info `0.0`.
- Unknown or missing severity deliberately defaults to `5.0`/`warning` rather than reading
  as low-risk.

### Portable rules — `praxis rules`

- `praxis rules list | export | import`.
- Exports **423 pattern rules** as Semgrep-compatible YAML (`pattern-regex`, PCRE2), plus a
  canonical JSON for round-trip and a **portability manifest** that names the Praxis-only
  layers rather than implying full coverage.
- Import is deliberately scoped to pattern rules. Anything it cannot execute as a static
  pattern is **rejected with a stated reason**, never imported in a degraded form. It emits a
  runnable plugin that participates in real scans.
- No YAML runtime dependency was added: YAML is export-only, JSON is the round-trip format.
- Validation is tri-state — valid / unverifiable (valid PCRE2 with no JavaScript equivalent to
  check against) / invalid — and the export refuses to write a bundle containing a malformed
  pattern.

### Determinism

- `cli/utils/scan-fingerprint.js` records the tool version, runtime, and the version of every
  vendored data asset that can change detection behaviour.
- The fingerprint appears in JSON output and in both HTML report footers, so a surprising
  result is attributable rather than mysterious.
- `scripts/check-determinism.mjs` runs in CI as its own job, comparing finding identities
  (`file::rule`) between two runs so a detection change cannot land unnoticed.

### Detection precision

- `PROBE_TP-003` now requires both a chaining referent **and** an instruction noun. Finding
  count on the dogfood target: 1 → 0. Probe corpus 1.0.0 → 1.1.

### CI / packaging

- `actions/checkout` v7, `actions/setup-node` v7, `codeql-action` v4 — Node 24 runtime.
- Test matrix: Node 18, 20, 22, 24.
- New `Determinism gate` job.
- `action.yml` modernised; a dead `fail=` write removed; the README documents the
  `security-events: write` permission SARIF upload requires.
- `docs/internal/` is now excluded from the published package. `.gitignore` already marked it
  as not for public release, but `package.json` `files` shipped all of `docs/`, so npm was
  publishing ~93 KB of internal material on every release.

## 1.1.0 (AST Engine, Dynamic AI Red Teaming & Pro Reporting)

- **Pure ESM AST & CST Parser Engine** (`cli/core/ast/`)
  - Zero-native-dependency custom pure-ESM AST & CST parsing for JS/TS and Python (via CST tokenizer & block hierarchy).
  - Lexical scope tree and symbol resolution (`scope-tree.js`) tracking variable bindings, declarations, parameters, and shadowing.
  - Intra-file source-to-sink taint tracking (`taint-tracker.js`) tracing untrusted inputs (`req.body`, `process.env`, `input()`, etc.) to dangerous execution sinks (`eval`, `exec`, `spawn`, SQL, file writes) across assignments and calls.
  - AI Guardrail & Defense Framework detector (`guardrail-detector.js`) recognizing NeMo Guardrails, Llama Guard, Guardrails AI, LangKit, and custom sanitizers.
  - Tier 0 AST syntax verification integrated into patch verification ladder (`agent-fix.js`), instantly rejecting syntactically broken patches before running heavier build/test suites.

- **Dynamic AI Red Teaming & DAST Prober** (`praxis redteam` / `cli/agents/llm-redteam.js`)
  - Live endpoint probing against LLM APIs and agent runtimes with customizable attack probe payloads (jailbreaks, prompt overrides, system extraction).
  - Automated evaluation of runtime refusal vs bypass compliance.

- **Live MCP Protocol Probing** (`praxis agents mcp --test-live`)
  - Live runtime JSON-RPC handshakes, tool enumeration, schema validation, and tool fuzzing.

- **False-Positive & Accuracy Benchmark Suite** (`praxis report benchmark`)
  - 10 curated positive & negative security fixtures covering SQLi, Command Injection, hardcoded secrets, prompt overrides, and sanitized flows.
  - Automated precision, recall, and F1 calculation against ground truth.

- **Interactive Executive Pro HTML Report Generator** (`cli/agents/html-reporter.js`)
  - Responsive dark-mode layout with sticky sidebar navigation and score pill.
  - Interactive stat cards (Critical/High/Medium/Low) with live filtering.
  - Client-side real-time text search across titles, descriptions, and file paths.
  - Collapsible finding cards with syntax-highlighted code snippets and red vulnerability line highlighting.
  - Explanations broken down into *What this means*, *Evidence*, and *How to fix*.
  - AST & Taint dataflow details (sources, sinks, sanitization status, scope depth).
  - AI Attack Surface Lanes grid (MCP, Agent Configs, Model Artifacts, Prompt Injection, RAG, Supply Chain, Local Agent Abuse).
  - 3-state Standards Compliance Gap Map (Flagged, No Evidence, No Detection Rule) across 8 frameworks.
  - Priority-ordered remediation roadmap table.

- **Strict Path Normalization (Zero Absolute System Paths)**
  - Normalized all file paths across HTML, JSON, SARIF, standard summaries, and CLI outputs to clean relative repository paths (`showcase-target/...`, `src/server.js:7`, `.cursorrules`).
  - Audited and verified 0 absolute path leaks (`C:/STUDY/...`) in generated artifacts.

- **GitHub Action PR Inline Annotations** (`emitGitHubAnnotations` in `cli/commands/ci.js`)
  - Emits GitHub workflow commands (`::error file=...::`, `::warning file=...::`) for native PR inline review feedback.

- **Praxis MCP Server Diagnostics & Explain-and-Fix**
  - Added `explain_and_fix` tool with AST taint evaluation to Praxis MCP server (`cli/commands/mcp.js`).

- **Test Suite Expansion**
  - 276 tests across 61 test suites (100% passing).

## 1.0.0 (release)

**28 parallel security agents** covering the AI/agent attack surface:
- AI/LLM: LLMRedTeam, MCPSecurityAgent, AgenticSecurityAgent, RAGSecurityAgent,
  MemoryPoisoningAgent, AgentConfigScanner, ModelFileScanner,
  PromptInjectionProber (23-probe corpus: jailbreak frames, delimiter probes,
  invisible-char/bidi/Zalgo steganography, mixed-script homoglyphs),
  ManagedAgentScanner, HermesSecurityAgent, AgentAttestationAgent,
  AgentTelemetryAgent (session secrets, hazardous commands, exfiltration —
  zero-width/bidi/JWT/PEM/bearer/encoded-URL/base64 — and forensics:
  tool-error exits, permission-mode escalation, sub-agent sidechains,
  parse-error tampering), **EndpointAgentAbuseAgent** (EAA catalog: hook
  persistence, MCP env-expansion, gateway overrides, committed agent state),
  **AiInfraInventoryAgent** (model gateways, AI runtimes in IaC, API endpoints
  with BOLA candidates).
- Classic: InjectionTester, AuthBypassAgent, SSRFProber, SupplyChainAudit,
  ConfigAuditor, MobileScanner, GitHistoryScanner, CICDScanner, APIFuzzer,
  SupabaseRLSAgent, PIIComplianceAgent, VibeCodingAgent,
  ExceptionHandlerAgent, ReconAgent.

**Governance absence-audits** — `NO_HUMAN_OVERSIGHT` (EU AI Act Art. 14) and
`NO_OBSERVABILITY` (Art. 12) post-processors.

**MCP trust registry** — curated known-MCP registry with trust scores and
SHA-256 integrity check; `MCP_UNVERIFIED_SOURCE` rule.

**Standards mapping (8 frameworks)** — OWASP LLM/ML/Agentic, MITRE ATLAS
(official 2026-04 knowledge snapshot: mitigations + case studies per flagged
technique), NIST AI 600-1, AVID, EU AI Act (18 article-level controls),
ISO 42001 (21 Annex controls), Google SAIF. 3-state coverage map:
flagged / no evidence / no detection rule.

**Fix loop with verification ladder** — build → test → re-scan tiers, all
executable oracles; evidence-fed plan retries (`--max-attempts`); automatic
revert of failed fixes; undo log with verification classes.

**CI/CD** — `scan ci` with `--always-fail-on` floor (beats baselines) and
`--include-findings`; GitHub Action with net-new PR gating (base-vs-head
diff by `file:rule` identity).

**Professional HTML report** — sidebar navigation, executive risk narrative,
categorized finding cards (what it means · evidence · how to fix ·
references), remediation roadmap, compliance matrix, AI attack-surface lanes,
score trend, scope & limitations.

**LLM configuration via `.env`** — `OPENAI_API_KEY` / `OPENAI_BASE_URL` /
`PRAXIS_LLM_MODEL` / `PRAXIS_LLM_REASONING`, loaded from cwd; works with any
OpenAI-compatible gateway.

**Threat intel** — 6 free feeds (OSV, GHSA, KEV, EPSS, NVD, Gitleaks) +
5 optional paid; TTL caching; subset updates preserve other sources' data.

**Hardening** — symlink refusal, walker file caps, ReDoS guard on corpus
regexes, central secret redaction in report output, plugin sandboxing,
MCP server (6 tools), SBOM/ABOM (CycloneDX), 26 legacy command aliases,
plugin system (`.praxis/agents/*.js`), hooks/guard/watch/baseline/policy.

**Testing** — 259 tests across 6 suites; CI on Node 18/20/22 with dogfood scan.

## Pre-release

- **AI security standards alignment** - modular registry under
  `cli/utils/standards/sources/` covering OWASP LLM Top 10 (2025), MITRE ATLAS,
  NIST AI 600-1 (Generative AI Profile), AVID, OWASP ML Top 10, EU AI Act,
  ISO/IEC 42001, and Google SAIF. Every finding is auto-tagged; reports include
  a `standardsSummary`. New subcommand `praxis scan standard <name> [path]`
  filters findings by standard or control.
- **Output schema** - bumped JSON `schemaVersion` to `3`; SARIF results carry
  `properties.standards` and a flat `tags` array for GitHub Code Scanning.
- **Docs** - long-form references moved to `docs/` (`USAGE.md`, `THREAT_INTEL.md`).
- Initial release: six-group CLI surface (`scan`, `fix`, `agents`, `intel`,
  `report`, `project`), top-level shortcuts (`vibe`, `score`, default REPL),
  multi-provider LLM support (Anthropic, OpenAI, DeepSeek, Groq, Together,
  Mistral, xAI, Kimi, Ollama, LM Studio, OpenAI-compatible endpoints),
  strict-intel CI gate (`--strict-intel --max-intel-age <duration>`).
