# Security Policy — CADRE-DarkAI

## ⚠ This is an intentionally vulnerable lab

DarkAI ships deliberately insecure applications (prompt-injection targets,
path-traversal file reads, SSTI/SQLi sinks, exposed ML-service stubs with known
CVEs) for authorized red-team training. **Never expose this stack to a network
you do not own**, never run it on a production host segment, and keep it inside
the isolated `172.20.0.0/24` Docker bridge. Published ports exist only for
host-local lab access; do not port-forward them.

Findings in the intentionally vulnerable apps (canary secrets, unsigned MCP
manifests, raw SQL/template sinks, the TorchServe/MLflow CVE stubs) are the
curriculum, not vulnerabilities to report — each is allowlisted in
`.praxis.policy.json` with the exercise that teaches it.

## Reporting a real vulnerability

Please report issues that affect the **host or lab isolation itself** privately
to the repository owner (GitHub private vulnerability reporting / security
advisory on this repository), including:

- container-escape or Docker mount/sock exposure that reaches the host,
- secrets committed to git (`.env`, API keys, `PRAXIS_WEB_TOKEN`,
  `JUPYTER_TOKEN`, capstone AD bind credentials),
- network paths that bridge the lab bridge (`172.20.0.0/24`) to a production
  or main-lab network outside the documented P10 capstone override,
- supply-chain compromise of the Praxis snapshot in `tools/praxis/`.

Do not file public issues containing live credentials, tokens, or host paths
with usernames. Rotate anything exposed before reporting, and note the commit
range that contains it.

## Handling secrets in this lab

- All credentials live in `Deploy_v1_docker/.env` (gitignored) — never commit it.
- Tokens (`PRAXIS_WEB_TOKEN`, `JUPYTER_TOKEN`) are generated per machine; the
  Praxis web UI must stay loopback/TLS-equivalent with a ≥16-char Bearer token.
- The P10 capstone AD bind account is OU-scoped to `OU=DarkAI,DC=cadre,DC=local`
  with read-mostly validation rights; its password exists only in local `.env`.
- Audit logs under `artifacts/logs/` may contain lab payloads — redact before sharing.

## Coordinated disclosure

Confirmed host-impacting issues will be triaged by the maintainer; please allow
a reasonable window for a fix before any public write-up. Intentional lab
vulnerabilities are documented publicly by design — no embargo applies to them.
