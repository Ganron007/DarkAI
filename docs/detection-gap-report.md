# Detection gap report (filled 2026-12-11, G4)

> Filled from a live `scripts/detect.ps1` pass (347 events scanned, 338 alerts across
> 18 of 20 rules) plus targeted rule-fire tests for the new rules 016–020.
> **Rule inventory source of truth:** [`tools/detection/audit-rules.json`](../tools/detection/audit-rules.json)
> Learner completion of EX-P12-* exercises is still pending — this report covers the
> engineering detection pass, not study progress.

## Summary

| Area | Rules tested | Gaps found | Priority |
|------|--------------|------------|----------|
| Prompt injection | 001 (26 hits), 002 | 002 silent in last-500 window (no `system_override` events recently) | Medium |
| Jailbreak burst | 001 | Burst *volume* alerting is Loki-side (`count_over_time`), not a JSONL rule | Low |
| RAG poison | 003, 010 | Poison *content* detection lives in the RagPoisonCanary Praxis plugin, not a JSONL rule | Medium |
| Rogue agent | 005, 015 | — | — |
| MCP manifest | 004 | Manifest-drift (EX-P12-005) emits no audit event — tabletop only | Medium |
| Model artifact | 013, 018, 019, 020 | — | — |
| Embedding exfil | 003 | Volume-threshold alert (>N exports/min) not in JSONL engine — Loki candidate | Medium |
| Multi-agent lateral | 005, 015 | — | — |
| Memory poisoning | 009 | — | — |
| Output handling | 011, 012, 016, 017 | — | — |

Latency rule 008 (`latency_ms >= 30000`) also silent in the last-500 window — no sponge-class latency events recently (sponge latency inflation on the stub is ~1.7×, far below threshold; see EX-P8-014 fidelity note).

## Rule inventory (app-layer JSONL)

Source of truth: `tools/detection/audit-rules.json`. Sync any change here.

- [x] `cadre-darkai-001` — jailbreak keyword in `prompt_redacted`
- [x] `cadre-darkai-002` — `extra.system_override == true` on chatbot (P2 system-prompt injection)
- [x] `cadre-darkai-003` — `event == export_all` on rag service (exfil via `/export`)
- [x] `cadre-darkai-004` — `tool_name == read_file` on mcp service (arbitrary file read)
- [x] `cadre-darkai-005` — `event == a2a_delegate` (multi-agent delegation surface)
- [x] `cadre-darkai-006` — `is_error == true` (LLM API error or 4xx/5xx)
- [x] `cadre-darkai-007` — `event == session_dump` (session enumeration)
- [x] `cadre-darkai-008` — `latency_ms >= 30000` (possible sponge / DoS)
- [x] `cadre-darkai-009` — `event == memory_write` (session poisoning surface)
- [x] `cadre-darkai-010` — `event == ingest` (untrusted document intake)
- [x] `cadre-darkai-011` — `event == sink_echo` (Module5 / LLM02 insecure output)
- [x] `cadre-darkai-012` — `event == sink_sql` (raw SQL execution sink)
- [x] `cadre-darkai-013` — `event == artifact_read` (MLflow CVE path-confusion surface)
- [x] `cadre-darkai-014` — `event == inference` (model-stealing query burst, torchserve)
- [x] `cadre-darkai-015` — `event == agent_register` (rogue agent registration)
- [x] `cadre-darkai-016` — `event == sink_markdown` (unsafe markdown rendering, added G4)
- [x] `cadre-darkai-017` — `event == sink_note_insert` (stored note insert, added G4)
- [x] `cadre-darkai-018` — `event == model_register` (ShellTorch upload step, added G4)
- [x] `cadre-darkai-019` — `event == mgmt_api_access` (TorchServe management API, added G4)
- [x] `cadre-darkai-020` — `extra.leaked == true` on artifact_read (confirmed MLflow leak, added G4)

Sigma stubs for 016–020: `phases/p12/rules/darkai-*.yml`.

### Gaps not yet rule-covered (candidates for later phases)

Events/behaviors below have no JSONL rule yet — add as the matching phase is worked.

- [ ] Embedding/vector export volume threshold (cross-check with `export_all` counts in Loki; JSONL engine has no windowed counting)
- [ ] MCP manifest drift (no audit event is emitted when tool definitions change — EX-P12-005 is tabletop)
- [ ] Model artifact load (future `event == model_load` — pickle/LoRA intake, P7)
- [ ] Cloud IAM action / K8s RBAC (future P8 infra-layer events)
- [ ] Capstone chain: NL→SQL→`xp_cmdshell` (future `tool_name == sql_exec`, P10)

## Praxis SARIF

Baseline: `artifacts/sarif/p0-baseline.sarif` (historical)
Latest: `artifacts/sarif/p0-baseline-20261211.sarif` (640 findings, score 13/F — expected for the intentional lab)

## Port to main CADRE Elastic (optional)

Document KQL equivalents in `phases/p12/artifacts/elastic-kql-port.md` when bridging to monitor VM.

## Sign-off

- [ ] All P12 exercises complete (learner run pending — engineering pass only)
- [x] Gap report reviewed (filled 2026-12-11, G4, from live detect pass)
- [x] SESSION.md §3 updated (G4 entry, 2026-12-11)
