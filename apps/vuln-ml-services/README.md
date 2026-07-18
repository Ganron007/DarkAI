# Vulnerable ML services (P8 — Module 7)

Two deliberately vulnerable FastAPI stubs that mimic the relevant surface of
real ML-serving tools, so students can drive the Module 7 CVE chains
end-to-end in the lab without standing up Java/TorchServe or a full MLflow
deployment.

## `torchserve_stub.py` — ShellTorch (CVE-2023-43654 + CVE-2022-1471)

| Endpoint | Purpose |
|---|---|
| `/predict` (POST) | 2-feature linear classifier — the **model-stealing** target (EX-P8-013) and **sponge** target (EX-P8-014) |
| `/management` (GET) | Exposed management API — the **CVE-2023-43654** root cause |
| `/models` (GET/POST) | List / register models. POST inspects the body for the SnakeYaml `!!javax.script.ScriptEngineManager` gadget and, on match, logs an RCE event simulating **CVE-2022-1471** firing |

The full ShellTorch chain (mgmt exposed → upload → SnakeYaml → RCE) is
documented in EX-P8-015.

> **Note on RCE fidelity:** the stub RCE is **simulated**
> — it string-matches the `!!javax.script.ScriptEngineManager` signature and
> returns the lab flag. Nothing is actually executed on the container. This
> lets learners drive the full chain (enumerate → upload → confirm) without
> running a real Java/TorchServe stack. The MLflow LFI/SSRF below, by contrast,
> performs **real** file reads.

## `mlflow_stub.py` — MLflow CVEs (CVE-2023-6909 + CVE-2024-1594)

| Endpoint | CVE | Payload pattern |
|---|---|---|
| `/get-artifact?path=...` | CVE-2023-6909 (LFI) | `/?/../../../../etc/passwd` |
| `/get-artifact?path=...` | CVE-2024-1594 (SSRF/path traversal) | `/#../../../../etc/passwd` |

Both confuse MLflow's path normalization; the stub reproduces the
post-normalization read so students see the leaked content.

## Compose

Both run under the `p8plus` profile — see `Deploy_v1_docker/docker-compose.darkai-v1.yml`
(`darkai-torchserve` on 8081, `darkai-mlflow` on 8080). They are deliberately
insecure (only start them when working P8).
