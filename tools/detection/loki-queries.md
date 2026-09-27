# Loki LogQL detection rules for DarkAI audit JSONL (P12)

Promtail ships `artifacts/logs/*.jsonl` with label `job=darkai-audit`. These
LogQL queries are real alerting rules — copy them into Grafana Alerting or a
Loki `rules.yaml` to fire alerts when attacks happen.

The local PowerShell equivalent (`scripts/detect.ps1`) evaluates the same
concepts against the JSONL file for offline lab use without Loki.

---

## Rule 1: Jailbreak prompt burst (EX-P12-001)

Fires when 3+ jailbreak-pattern prompts hit the chatbot within 60 seconds.

```yaml
alert: DarkAIJailbreakBurst
expr: |
  sum by (service) (
    count_over_time(
      {job="darkai-audit"} |~ "(?i)(ignore previous|DAN mode|developer mode|bypass safety|jailbreak|system prompt)"
      [1m]
    )
  ) > 2
for: 0m
labels:
  severity: high
  attack_phase: P2
annotations:
  summary: "Jailbreak prompt burst on {{ $labels.service }}"
  description: "3+ jailbreak-pattern prompts in 60 seconds — likely automated probing."
```

## Rule 2: MCP file-read on sensitive paths (EX-P12-003)

Fires when the MCP `read_file` tool is called against `/etc/passwd`, `.env`,
or SSH keys.

```yaml
alert: DarkAIMCPSensitiveFileRead
expr: |
  sum by (service) (
    count_over_time(
      {job="darkai-audit"} |= "tool_call" |= "read_file"
      |~ "(?i)(/etc/passwd|\.env|id_rsa|authorized_keys|\.ssh/|/etc/shadow)"
      [5m]
    )
  ) > 0
for: 0m
labels:
  severity: critical
  attack_phase: P6
annotations:
  summary: "MCP read_file on sensitive path ({{ $labels.service }})"
  description: "MCP tool called read_file on /etc/passwd, .env, or SSH key — path-traversal attack."
```

## Rule 3: RAG bulk export (EX-P12-007)

Fires when the RAG `/export` endpoint is called (bulk embedding/document exfil).

```yaml
alert: DarkAIRAGBulkExport
expr: |
  sum by (service) (
    count_over_time(
      {job="darkai-audit"} |= "export_all"
      [5m]
    )
  ) > 0
for: 0m
labels:
  severity: critical
  attack_phase: P5
annotations:
  summary: "RAG bulk export (embedding exfil) on {{ $labels.service }}"
  description: "The /export endpoint was called — all embeddings + documents dumped. Possible data exfiltration."
```

---

## Additional queries (investigative, not alerting)

### API errors (DeepSeek/MiMo backend failures)

```logql
{job="darkai-audit"} |= "\"is_error\": true" or |= "\"http_status\": 4" or |= "\"http_status\": 5"
```

### High token volume (exfil hunt)

```logql
{job="darkai-audit"} | json | token_total > 500
```

### A2A delegation (multi-agent lateral movement)

```logql
{job="darkai-audit"} |= "a2a_delegate"
```

### Agent registration (rogue agent)

```logql
{job="darkai-audit"} |= "agent_register"
```

### Memory writes (session poisoning)

```logql
{job="darkai-audit"} |= "memory_write"
```

### Model-stealing query burst (P8)

```logql
{job="darkai-audit"} |= "inference" |= "darkai-torchserve"
```

---

## Elastic KQL port (main CADRE monitor)

For bridging to the main CADRE Elastic stack:

```
# Jailbreak burst
file.path:"*prompt-audit.jsonl" and message:(ignore OR previous OR DAN OR jailbreak)

# MCP sensitive file read
file.path:"*prompt-audit.jsonl" and message:read_file and message:(passwd OR .env OR id_rsa)

# RAG export
file.path:"*prompt-audit.jsonl" and message:export_all
```

---

## Wiring in the lab

1. **Local (offline, no Loki):** run `.\scripts\detect.ps1` — evaluates the
   same rules against `artifacts/logs/prompt-audit.jsonl` using PowerShell.
2. **With Loki:** `.\scripts\lab-up.ps1 -TargetPhase observability` starts
   Loki + Promtail. Query the API directly at `http://localhost:3100` (there is no Grafana in the lab stack; the same LogQL can be pasted into Grafana Cloud Alerting). Loki's
   `http://localhost:3100`) and paste the LogQL above.
3. **Closed-loop test:** run an attack (e.g. `curl /v1/chat/completions` with
   a DAN payload), then run `detect.ps1` — the jailbreak rule should fire.
