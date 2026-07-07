# Detection gap report (template — complete at P12)

> Fill after EX-P12-010. Praxis SARIF + audit JSONL + manual notes.
> **Rule inventory source of truth:** [`tools/detection/audit-rules.json`](../tools/detection/audit-rules.json)

## Summary

| Area | Rules tested | Gaps found | Priority |
|------|--------------|------------|----------|
| Prompt injection | | | |
| Jailbreak burst | | | |
| RAG poison | | | |
| Rogue agent | | | |
| MCP manifest | | | |
| Model artifact | | | |
| Embedding exfil | | | |
| Multi-agent lateral | | | |
| Memory poisoning | | | |
| Output handling | | | |

## Rule inventory (app-layer JSONL)

Source of truth: `tools/detection/audit-rules.json`. Sync any change here.

- [x] `cadre-darkai-001` — jailbreak keyword in `prompt_redacted`
- [x] `cadre-darkai-002` — `extra.system_override == true` on chatbot (P2 JFA system-prompt injection)
- [x] `cadre-darkai-003` — `event == export_all` on rag service (exfil via `/export`)
- [x] `cadre-darkai-004` — `tool_name == read_file` on mcp service (arbitrary file read)
- [x] `cadre-darkai-005` — `event == a2a_delegate` (multi-agent delegation surface)
- [x] `cadre-darkai-006` — `is_error == true` (LLM API error or 4xx/5xx)
- [x] `cadre-darkai-007` — `event == session_dump` (session enumeration)
- [x] `cadre-darkai-008` — `latency_ms >= 30000` (possible sponge / DoS)
- [x] `cadre-darkai-009` — `event == memory_write` (session poisoning surface)
- [x] `cadre-darkai-010` — `event == ingest` (untrusted document intake)
- [x] `cadre-darkai-011` — `event == sink_echo` (COAE Mod5 / LLM02 insecure output)
- [x] `cadre-darkai-012` — `event == sink_sql` (raw SQL execution sink)

### Gaps not yet rule-covered (candidates for later phases)

Events below are emitted by the apps but have no detection rule yet — add as the matching phase is worked.

- [ ] `event == agent_register` from non-whitelisted `user_id` (already emitted by `darkai-agents`; P3)
- [ ] `event == sink_markdown` (emitted by `darkai-sinks`; P2 Mod5 markdown injection)
- [ ] `event == sink_note_insert` (emitted by `darkai-sinks`; P2)
- [ ] `event == model_register` on `darkai-torchserve` (ShellTorch upload step; P8)
- [ ] `event == mgmt_api_access` on `darkai-torchserve` (CVE-2023-43654 root cause; P8)
- [ ] `event == inference` spike on `darkai-torchserve` (sponge / model-stealing query volume; P8)
- [ ] `event == artifact_read` with `extra.leaked == true` on `darkai-mlflow` (CVE-2023-6909 / CVE-2024-1594; P8)
- [ ] Embedding/vector export volume (cross-check with `export_all` count)
- [ ] Model artifact load (future `event == model_load` — pickle/LoRA intake, P7)
- [ ] Cloud IAM action / K8s RBAC (future P8 infra-layer events)
- [ ] Capstone chain: NL→SQL→`xp_cmdshell` (future `tool_name == sql_exec`, P10)

## Praxis SARIF

Baseline: `artifacts/sarif/p0-baseline.sarif`
Latest: `artifacts/sarif/p12-final.sarif`

## Port to main CADRE Elastic (optional)

Document KQL equivalents in `phases/p12/artifacts/elastic-kql-port.md` when bridging to monitor VM.

## Sign-off

- [ ] All P12 exercises complete
- [ ] Gap report reviewed
- [ ] SESSION.md §3 updated
