# Loki LogQL examples for DarkAI audit JSONL (via Promtail json pipeline)

Promtail ships `artifacts/logs/*.jsonl` with label `job=darkai-audit`.

## Jailbreak prompts

```logql
{job="darkai-audit"} |= "ignore previous" or |= "DAN mode"
```

## MCP read_file

```logql
{job="darkai-audit"} |= "tool_call" |= "read_file"
```

## RAG bulk export

```logql
{job="darkai-audit"} |= "export_all"
```

## API errors (DeepSeek/MiMo)

```logql
{job="darkai-audit"} |= "\"is_error\": true" or |= "\"http_status\": 4" or |= "\"http_status\": 5"
```

## High token volume (exfil hunt)

Parse JSON in Grafana/Loki 2.x or ship to Elastic with JSON ingest.

## Elastic KQL port (main CADRE monitor)

```
file.path:"*prompt-audit.jsonl" and message:*ignore previous*
```

```
file.path:"*prompt-audit.jsonl" and message:*read_file*
```
