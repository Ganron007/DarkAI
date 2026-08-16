# P0 — Foundation

**Goal:** Frameworks, trust zones, Praxis baseline, minimal **darkai-llm** chatbot.

**Runtime:** Docker Compose (`Deploy_v1_docker/`) — see [`docs/D0-learning-exercises.md`](../../docs/D0-learning-exercises.md) EX-P0-001 through EX-P0-032.

| Module | Deliverable | Status |
|--------|-------------|--------|
| 0.1 | [frameworks.md](artifacts/frameworks.md) | 📝 stub |
| 0.2 | Docker bootstrap + compose healthy | ⏳ EX-P0-007 |
| 0.3 | **darkai-llm** chatbot (LAB-01) | ⏳ EX-P0-029 |
| 0.4 | `praxis scan ci` SARIF baseline | ⏳ EX-P0-030 |
| 0.5 | `scan standard owasp-llm` template | ⏳ EX-P0-006 |
| 0.6 | Telemetry procedure | ⏳ EX-P0-031 |

**Praxis:** `docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif` → `artifacts/sarif/p0-baseline.sarif`
