# P0 — Foundation

**Goal:** Frameworks, trust zones, Praxis baseline, minimal llm01 chatbot.

**Blocked on:** vmnet4 + ops01/llm01 VMs (not created).

| Module | Deliverable | Status |
|--------|-------------|--------|
| 0.1 | [frameworks.md](artifacts/frameworks.md) | 📝 stub |
| 0.2 | Network + `phase-00-clean` snapshot | ⏳ VM |
| 0.3 | llm01 minimal chatbot | ⏳ VM |
| 0.4 | `praxis scan ci` SARIF baseline | ⏳ after link-praxis on ops01 |
| 0.5 | `scan standard owasp-llm` template | ⏳ |
| 0.6 | Telemetry procedure | ⏳ |

**Praxis on ops01:** `./scripts/link-praxis.sh` then `praxis scan ci --sarif` → `artifacts/sarif/p0-baseline.sarif`
