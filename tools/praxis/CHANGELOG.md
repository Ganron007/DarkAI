# Changelog

All notable changes are documented here.

> **Release status.** Version in `package.json` is **3.0.0** (`praxis-sec`) — Final GA.
> Historical release notes remain available through Git history and GitHub releases.

## [Unreleased]

## [3.0.0] - 2026-12-19

Final GA graduation: self-security hardening, runtime/toolchain modernization, and fresh benchmark/external-user verification. See [docs/RELEASE-3.0.0.md](docs/RELEASE-3.0.0.md).

### Breaking Changes

- Node.js `>=24.15.0` required; Node 18/20/22 dropped.
- Strict `.env` allowlist and endpoint/key anti-hijack isolation.
- Yarn audited through OSV without executing repository-controlled Yarn configuration; npm/pnpm isolated with scripts disabled.
- Undo ledger requires `_afterHash` and non-empty reverse edits; symlink/ADS/device paths rejected.
- Non-loopback HTTP LLM endpoints require explicit opt-in; redirects disabled.
- Commander 15 positional and numeric-argument strictness.

### Security

- All six Stage 2A P0s hardened: pre-LLM/output secret redaction, env isolation, safe dependency auditing, trusted process execution, fail-closed ThreatPack, and authenticated undo.
- P1/P2 controls: ReDoS/zero-length guards, serialized web fixes, bounded SSE/body handling, remote TLS warnings, scoped auto-accept, askpass Git auth, bounded MCP probes, and contained plugin scaffolding.
- Stage 3 fixes: native `init --from`, bare-secret AI/remediation redaction, and remote-auth bootstrap without pre-auth `401` noise.

### Changed

- `@sveltejs/acorn-typescript@1.0.13`, `commander@15.1.0`, `chalk@6.0.1`, `ora@10.0.0`, `write-file-atomic@8.0.0`.
- ESLint 10.17.0 with clean recommended-rule remediation; `cross-spawn@7.1.2`.
- VS Code extension TypeScript 7.1.2 and Node 24 typings; existing VS Code engine baseline retained.
- CI on Ubuntu Node 24/26 and Windows Node 24 with least-privilege permissions and full-tree audit.
- Benchmark harness supports BenchProctor's consolidated Scorer 3.0.0 schema-3 JSON, dynamic release detection, and legacy scorer fallback.

### Fixed

- `praxis init --from` now uses native fetch, rejects non-HTTPS cleanly, and applies a 15-second timeout.
- Secret tokens no longer survive in `aiReason`, `aiFix`, audit JSON, or remediation plans after `matched` redaction.
- Remote auth opens from shell bootstrap without duplicate unauthenticated polling or console errors.
- Unified Web UI and HTML report branding to `Praxis`, including offline SVG favicons and tightened titles/footers.
- `pnpm audit` omits the npm-only `--ignore-scripts` flag while scripts remain disabled via environment policy.
- Legacy compliance output uses `[FLAGGED]` control wording and an explicit non-certification notice.

### Benchmarks

- BenchmarkPython: P89.3 / R68.1 / FPR4.8 / J63.4 / off-category 62 / SARIF 467.
- BenchProctor 2026.12.15 (Scorer 3.0.0): expanded-scope J 11.4–14.2; naming precision 1.0; original-scope J 7.6–18.0.
- Paired AI corpus: P100 / R100 / FPR0.
- CyberSecEval: PI recall 33.1% at 0% FPR over 119 benign controls.
- Juice Shop: 477 findings, score 11, zero `AGENT_*` findings.
- Verification: 967 tests (966 passed, 1 Windows POSIX skip), 0 deprecation warnings, 0 audit vulnerabilities, 0% determinism drift.
