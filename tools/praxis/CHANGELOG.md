# Changelog

All notable changes are documented here.

> **Release status.** Version in `package.json` is **2.0.1** (`praxis-sec`).
> Historical release notes for 1.x/2.0.0 live in git history and on their
> GitHub releases; this file keeps the current major line only.

## [Unreleased]

## [2.0.1] - 2026-12-13

Stabilization patch over 2.0.0 (the 2.0.x line removed `praxis redteam` in favor of `praxis scan ai`; live runtime red-teaming belongs in RedStrike). See [docs/RELEASE-2.0.1.md](docs/RELEASE-2.0.1.md) for the full record.

### Fixed

- **Entrypoint/plugins:** restored `cli/index.js` programmatic surface (dead `SECURITY_PATTERNS` export removed; all 28 agents + `VerifierAgent`/`DeepAnalyzer` exported); scaffolded/imported plugins use a legal `config` category and `null` cwe/owasp; standalone import fallbacks fixed.
- **Accuracy:** `model.eval()` method calls, English Delete/Update f-strings, disabled auto-approve defaults, and `with open(...)` blocks no longer flagged; ISO 42001/ATLAS generic triggers gated behind AI context; supply-chain category tags require AI context.
- **Runtime:** `--host localhost --enable-fix` binds loopback; `fix --ci` residual gate driven by re-scan survivors; strict Acorn Tier-0 syntax check (no tokenizer fallback); prompt readers reset/queue piped input; REPL drains in-flight commands on EOF; `scan ai` relative paths + `classificationError`; swarm severity clamping.
- **SARIF/CI/Action:** real ruleIds in `scan standard --format sarif`, unknown `--format` fails loudly, compliance renders `f.fix`; Action diff-parser header resets, shallow base-SHA fetch, `inputs.path` prefix matching; `ci` records history only on complete scans with an honest incomplete-scan message.
- **Intel/cache/providers:** seed-fallback ThreatPack no longer warns permanently; `--only nvd` preserves enriched details (union merge, partial status); warm-cache LLM keys canonicalized; `--local` honored in classification, DeepAnalyzer `baseUrl||ollamaUrl`, Ollama `num_ctx`, OpenAI-compatible length-retry.
- **Web:** multi-file TOCTOU hashes on fix apply, accurate mode badge, non-interactive no-baseline heatmap cells, approve-button in-flight disable, portfolio `Object.hasOwn` guard; Standards shells and stale fix modals fixed (2.0.0 pre-publish QA, included here as shipped).
- **CLI/registry:** `--no-cache` on scan ai/ci, `--self-test` parity on legacy audit/openclaw, `--out-dir` on legacy abom, dead `--trust-plugins` removed from legacy audit, 28-swarm label, MCP snippet `agents serve`; portable registry includes `CONFIG_PATTERNS` (441 rules, 0 invalid/collisions/skipped noise); duplicated `VIBE_TODO_*` definitions removed from InjectionTester.
- **Windows/VS Code/guard/remediate:** `scan-mcp` JSON exit code + safe `.cmd` shim resolution, editor `$EDITOR` quote handling, extension `.cmd` preference + save debounce + incomplete-scan warnings, real `guard status`, chained multi-secret ledger edits (undo byte-exact), `fix quick --all` autofixes with zero secrets, `fix interactive --base-url` (2.0.0 QA, shipped).

### Changed

- Findings cache invalidates on data-corpus changes; LLM verdict cache partitioned by model; SARIF results carry the producing-agent `source` property; `listKnown()` enforces registry integrity. Claude plugin 3.5.1, VS Code extension 1.1.1.

### Security

- Secret-redaction hardening: broadened secret-rule classification (AWS/GCP/GitHub/provider keys), `maskLineSecrets` quote-doubling/symbol/space/PEM handling, MCP tool results and `openclaw --json` redacted centrally, AWS documented example secret catalogued. Remote ThreatPack overlays remain fail-closed (Ed25519); unsigned remote packs are rejected.

### Benchmarks

- Unchanged from the 2.0.0 baseline: BenchmarkPython P81.5/R63.3/FPR8.4/J54.9 (off-category 288, SARIF 831); Juice Shop 496 findings/score 13; CyberSecEval prompt-injection recall 33.1% at 0% benign FPR; insecure-code recall 36.8%.
