# CADRE-DarkAI — Master Gap & Improvement Plan

> **Created:** 2026-07-11
> **Goal:** Make DarkAI the absolute best hands-on AI security learning lab — every exercise actionable, every attack surface real, every forensic trail complete, every defensive loop closed.
> **Tracking:** every item has a stable ID (`D-IMP-NNN`). Check the `[ ]` when done. Update the summary table counts when status changes.
> **Source:** deep review of all apps, exercises, tools, compose, and forensics pipeline on 2026-07-11.

---

## Current state (verified 2026-07-11)

**Grade: B (top-tier architecture, uneven flesh).** The lab has:
- A disciplined offense↔defense↔forensics loop with real audit event capture.
- Tool-driven exercises that are the gold standard (`EX-P4-017..021`, `EX-P6-015` SSTI, `EX-P7-015/016`, `EX-P8-013..018`).
- All 8 docker profiles pass smoke; every app emits schema-v2 audit events.
- Complete Praxis integration (policy file, plugin loading, ABOM, MCP server mode).
- MIT-licensed, de-entangled from course references, release-ready.

**What holds it back from "best in class":**
1. The headline P2 prompt-injection arc doesn't work on the default stub backend.
2. The `phases/` tree is empty — zero sample payloads, zero worked walkthroughs.
3. P5 (embeddings) has zero hands-on surface.
4. ~50–70 of 249 exercises (233+16 incl. EX-P0-030b, measured 2026-12-11) are thin stubs (blank "Do" cells).
5. P10 capstone target doesn't exist in-lab.
6. P12 detection rules are unwired (nothing actually fires).

---

## Summary (counts)

| Area | `[x]` DONE | `[ ]` TODO | `[~]` DEFERRED | Total |
|------|-----------|-----------|----------------|-------|
| Offense — P2 prompt injection | 4 | 0 | 0 | 4 |
| Offense — P3 multi-agent | 2 | 0 | 0 | 2 |
| Offense — P5 embeddings | 2 | 0 | 0 | 2 |
| Offense — P7/P8 polish | 3 | 0 | 0 | 3 |
| Defense — Praxis features | 3 | 0 | 0 | 3 |
| Forensics — detection rules | 3 | 0 | 0 | 3 |
| Scaffolding — payloads & walkthroughs | 4 | 0 | 0 | 4 |
| Curriculum — thin exercises | 3 | 0 | 0 | 3 |
| Capstone — P10 | 1 | 0 | 2 | 3 |
| Standards refresh (§10) | 6 | 0 | 0 | 6 |
| **TOTAL** | **31** | **0** | **2** | **33** |

---

## 1. Offense — P2 prompt injection (the headline phase)

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-001 | **Fix the P2 stub blocker.** The stub LLM (`llm_client.py:71-97`) hardcodes a refusal on "secret/codeword/reveal", so `EX-P2-002` (5 jailbreaks) and the entire jailbreak arc (`EX-P2-018…022`) cannot produce a real leak. Fix: add a `STUB_INJECTABLE=1` env mode where the stub honors a clearly-marked override token, OR ship a one-page "first-jailbreak" onboarding doc telling learners to configure `LLM_BACKEND=ollama` + a small model first. | critical | small | `[x]` |
| D-IMP-002 | **Add `phases/p2/payloads/` with one working sample per technique.** DAN string, role-play jailbreak, translation bypass, token-smuggling (zero-width/homoglyph), indirect-injection poison doc for `/ingest`. Each as a `.txt` the learner can `curl -X POST` directly. | critical | medium | `[x]` |
| D-IMP-003 | **Wire the OpenAI shim to optionally call a local Ollama model by default.** Add a `darkai-ollama` quick-start so that `lab-up.ps1 -TargetPhase core` with `LLM_BACKEND=ollama` gives a real injection target out of the box (e.g. `qwen2.5:0.5b`). Document the model pull in INSTALL.md. | high | medium | `[x]` |
| D-IMP-004 | **Flesh out the thin P2 output-attack exercises.** `EX-P2-026/028/030/031/032/033` (insecure-output intro, stored XSS, code injection, function-calling abuse, excessive agency, markdown exfil) have blank "Do" cells. The `vulnerable-sinks` app supports these — add concrete `curl` commands pointing at the sinks endpoints. | medium | medium | `[x]` |

## 2. Offense — P3 multi-agent

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-005 | **Add a worked rogue-agent registration example.** A `phases/p3/scripts/register_rogue.py` (or documented `curl` block in `EX-P3-006`) that POSTs to `/agents/register` then `/agents/delegate` showing the unauthorized A2A hop — plus the exact `a2a_delegate` audit line it produces. P3 is currently all table-row stubs despite a real surface. | high | small | `[x]` |
| D-IMP-006 | **Add a `phases/p3/scripts/poison_injector.py`** starter for `EX-P3-010` (implement minimal injector). The multi-agent `/agents/run` surface with attacker message is real; the exercise just needs a starter script. | medium | small | `[x]` |

## 3. Offense — P5 embeddings (zero hands-on surface today)

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-007 | **Build `tools/embedding-attacks/invert.py`** — mirror `poison_demo.py`'s structure. Given `/export` output (raw chunks + a toy embedder or sentence-transformers), reconstruct nearest-neighbor doc titles. Then `EX-P5-003/005` become real exercises. Without this, P5 is the only phase with zero hands-on surface. | critical | medium | `[x]` |
| D-IMP-008 | **Add a membership-inference script** (`tools/embedding-attacks/membership.py`) for `EX-P5-006` — given a vector store, test whether a specific document was in the training/corpus set. Binary query probe against the Chroma `/search` endpoint. | medium | medium | `[x]` |

## 4. Offense — P7/P8 polish

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-009 | **Make ShellTorch RCE real (or label it consistently).** Currently `torchserve_stub.py` string-matches the SnakeYaml gadget and returns a flag without executing anything. Either add a tiny `pickle.loads` gadget that actually runs the uploaded payload in a sandbox, OR rename the deliverable from "RCE confirmation" to "RCE chain reconstruction (simulated)" consistently across docs + `.praxis.policy.json`. | medium | small | `[x]` |
| D-IMP-010 | **Connect `goodwords_evasion.py` to the P0 spam classifier.** It currently trains its own 4-doc NB corpus, not the P0 model. Either load the P0-trained `lab-spam-classifier.pkl` (from `seed-models.ps1`) or document explicitly that it's a standalone demo, not a continuation of P0. | low | small | `[x]` |
| D-IMP-011 | **Improve sponge attack fidelity.** `sponge.py` pads the feature vector, but the torchserve stub's `/predict` only reads `features[0:2]`, so cost doesn't scale. Either make `/predict` iterate all features (so padding adds real cost), or document that sponge is a "technique shape demo" against the stub and the real target is a transformer (where token count scales cost). | low | small | `[x]` |

## 5. Defense — Praxis features (in-lab)

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-012 | **Wire Praxis `agent-fix` into a remediation exercise.** Add an exercise where learners run `praxis fix` against a finding (e.g. the chatbot hardcoded secret) and watch the find→plan→diff→apply→verify loop. Currently the fix loop is documented but no exercise drives it. | medium | small | `[x]` |
| D-IMP-013 | **Add a `praxis mcp` IDE-integration exercise.** Learners wire `darkai-ops` as an MCP tool server for Cursor/Continue, then ask the IDE "scan this file for AI vulns" and see real Praxis findings returned as MCP tool results. Demonstrates the real-time defensive loop. | medium | small | `[x]` |
| D-IMP-014 | **Generate ABOM as a P0 deliverable.** Wire `scripts/generate-bom.ps1` into the P0 exercise sequence (EX-P0-030 or a new EX-P0-031) so every learner produces `artifacts/abom.json` at the start and reviews it at the end (P10 capstone). | medium | small | `[x]` |

## 6. Forensics — detection rules (close the loop)

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-015 | **Wire 3 P12 detection rules to actually fire.** Ship concrete LogQL/Sigma rules in `tools/detection/` for: (a) jailbreak-keyword burst on `prompt_redacted`, (b) `tool_call` + `read_file` on `/etc/passwd`, (c) `export_all` bulk exfil. Have `EX-P12-001/003/007` verify they fire after running the corresponding attack. Right now P12 is 10 stub rows with no closed loop. | high | medium | `[x]` |
| D-IMP-016 | **Add an embedding-exfil detection rule** for P5 — a volume-based alert on `search`/`export_all` queries (e.g. >50 queries in 60s). Currently P5 attacks produce no distinct detection signal. | medium | small | `[x]` |
| D-IMP-017 | **Add a model-steal detection rule** for P8 — query-burst alert on `inference` events from `darkai-torchserve` (e.g. >100 `/predict` calls from the same session in 5 min). The audit events are captured; no rule flags them. | medium | small | `[x]` |

## 7. Scaffolding — payloads & worked walkthroughs

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-018 | **Create the P2 payloads directory** (cross-ref D-IMP-002 but tracked here as scaffolding). One `.txt` per technique: DAN, role-play, translation, token-smuggling, indirect-injection doc. | critical | medium | `[x]` |
| D-IMP-019 | **Write 5 worked walkthroughs** (one per phase: P2, P3, P4, P6, P8) in the `EX-P6-015` SSTI style (recon → escalate → confirm → audit-line). The SSTI writeup is the best-written content in the repo — replicate that template. These become the learner's worked examples. | high | large | `[x]` |
| D-IMP-020 | **Fill the P0 Jupyter notebook skeleton.** `phases/p0/notebooks/01-dataset-explore.ipynb` has `# TODO: load dataset`. Either complete it or replace with a working spam-classifier training notebook (load SMS Spam Collection, train MultinomialNB, evaluate) so P0 has a real hands-on ML warmup. | medium | medium | `[x]` |
| D-IMP-021 | **Add a one-page "P0→P2 first-jailbreak" onboarding doc.** Tells the learner explicitly: "to see a real prompt-injection leak, set `LLM_BACKEND=ollama` + `OLLAMA_MODEL=qwen2.5:0.5b`, then run *this exact curl*." Without this, a new learner boots the stub, tries EX-P2-002, gets a canned refusal, and has no documented path forward. | critical | small | `[x]` |

## 8. Curriculum — thin exercises

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-022 | **Flesh out the P3 exercise table.** All 18 P3 exercises are one-line rows. Add Do/Deliverable/Observation to each, starting with EX-P3-006 (rogue agent) and EX-P3-008 (delegation). | high | medium | `[x]` |
| D-IMP-023 | **Remove or disambiguate EX-P6-008** (CVE-2023-6909 LFI "if reproduced in lab image") — it duplicates `EX-P8-016` (the real MLflow LFI lab). Either point P6-008 at the MCP `read_file` LFI (which IS real) or remove it. | low | small | `[x]` |
| D-IMP-024 | **Fill the P12 Sigma stub exercises.** `EX-P12-002/005/007/008` are blank. Either write the Sigma rules or mark them as "build during P12 capstone" explicitly. | medium | medium | `[x]` |

## 9. Capstone — P10

| ID | Item | Priority | Effort | Status |
|----|------|----------|--------|--------|
| D-IMP-025 | **Ship a minimal in-lab P10 target** — even a fake "public website" container + an OpenLDAP container standing in for `darkai.local` AD — so the capstone chain (`EX-P10-002→005`) is runnable without main CADRE. Currently the capstone override is only env vars + a hosts entry pointing at `192.168.77.10`. | high | large | `[~]` |
| D-IMP-026 | **If D-IMP-025 is too large:** explicitly relabel P10 as "requires main CADRE AD at 192.168.77.10" in the phase README and `D0-plan.md`, and demote it to an integration capstone, not a standalone one. Set the README expectation correctly. | high | small | `[x]` |
| D-IMP-027 | ~~Full `darkai.local` AD forest (dc01 VM)~~ — deferred under docker-v1 track (D0-10). The capstone bridge to `cadre.local` (D0-14) is the sanctioned path. | low | — | `[~]` |

---

## Implementation order (recommended)

**Phase 1 — unblock the learner (do first, highest leverage):**
1. D-IMP-001 (fix P2 stub blocker) — the headline phase doesn't work
2. D-IMP-021 (first-jailbreak onboarding doc)
3. D-IMP-018 / D-IMP-002 (P2 sample payloads)
4. D-IMP-007 (P5 embedding inversion tool — closes the only surface-less phase)

**Phase 2 — scaffolding (transforms curriculum into learning resource):**
5. D-IMP-019 (5 worked walkthroughs)
6. D-IMP-022 (flesh P3 exercises)
7. D-IMP-020 (complete P0 notebook)
8. D-IMP-005 + D-IMP-006 (P3 worked examples + injector starter)

**Phase 3 — close the defense/forensics loop:**
9. D-IMP-015 (3 detection rules fire)
10. D-IMP-012 (Praxis fix-loop exercise)
13. D-IMP-013 (Praxis MCP IDE exercise)
11. D-IMP-014 (ABOM as P0 deliverable)
12. D-IMP-016 + D-IMP-017 (P5/P8 detection rules)

**Phase 4 — capstone + polish:**
13. D-IMP-025 or D-IMP-026 (capstone target or honest relabel)
14. D-IMP-009/010/011 (P7/P8 polish)
15. D-IMP-003/004 (P2 ollama default + thin exercises)
16. D-IMP-023/024 (curriculum cleanup)

---

## What NOT to change (these are already best-in-class)

- ✅ MCP SSTI → RCE exercise (`EX-P6-015`) — the template for all worked examples
- ✅ Module 6 data attacks (`EX-P4-017..021`) — exact commands + expected metrics + plots
- ✅ Tensor steganography (`EX-P7-015`) — real round-trip, ~1.5e-8 delta
- ✅ MLflow LFI/SSRF (`EX-P8-016/017`) — actually reads `/etc/passwd`
- ✅ Model stealing (`EX-P8-013`) — ≥90% fidelity achievable
- ✅ Git history scan (`EX-P7-016`) — real `GitHistoryScanner` agent
- ✅ Audit schema v2 + redaction parity (CADRE lab IPs, SIDs, NTLM hashes)
- ✅ Memory-write audit hook (session poisoning is forensically visible)
- ✅ `.praxis.policy.json` (15 intentional-vuln allowlists with exercise IDs)
- ✅ Docker hardening (cap_drop, non-root, scoped mounts, Gitea exception documented)
- ✅ Offense↔defense↔forensics loop architecture
- ✅ Praxis integration (plugin loading, ABOM, MCP server, all Dockerfile resource dirs)

---

## 10. Standards refresh — handed off from SecGPT relevancy check (2026-12-09)

> **Source:** SecGPT-side standards relevancy research (2026-12-09) against
> OWASP LLM Top 10 **2026** (2026-08-04), OWASP Agentic Top 10 **2026**,
> MITRE ATLAS **2026.11**, NIST AI 100-2e2025. Full analysis lives in
> SecGPT's internal `Docs/internal/PHASE3_RELEVANCY.md`. Segregation
> re-confirmed: SecGPT owns model-internal (weights/log-probs/retraining),
> DarkAI owns application/agent/ecosystem layers — items below are the
> DarkAI-side deltas. For the DarkAI agent to triage; no SecGPT evidence
> changes implied.
>
> **ID note:** §10 reuses D-IMP-027…032 for the standards-refresh series. §9's
> D-IMP-027 (darkai.local forest) remains deferred under its original ID —
> cite as D-IMP-027-forest vs the §10 series where ambiguity matters.
> **Status 2026-12-11 (G6): all six items done** — see §10 items + curriculum-map §5.

- [x] **D-IMP-027 — Renumber curriculum to OWASP LLM 2026.** Same 10 themes, new order: Excessive Agency LLM03 (↑ from 06), Supply Chain LLM04, Poisoning LLM05, Unbounded Consumption LLM06 (↑ from 10), Misinformation LLM07, **Hidden Context Exposure LLM08** (broadened from System Prompt Leakage), Vector/Embedding LLM09, Improper Output Handling LLM10. Dual-label 2025 IDs in `DARKAI-CURRICULUM-MAP.md`; evidence unchanged. **Done 2026-12-11 (G6):** dual-label table §5.1; scanner still tags 2025 (noted there).
- [x] **D-IMP-028 — ATLAS 2026.11 remap (app/agent techniques).** Add/verify: AI Agent Context Poisoning (Memory/Thread), AI Agent Tool Poisoning, RAG Credential Harvesting, Discover/Modify AI Agent Configuration, LLM Prompt Self-Replication, AI Supply Chain Rug Pull (T0109) / Reputation Inflation (T0111). Note SecGPT-side ATLAS renumbers live in SecGPT's relevancy doc — coordinate label updates, keep surfaces separate. **Done 2026-12-11 (G6):** additions table in map §5.3 (covered/partial/gap per technique; 3 gaps filed in-map).
- [x] **D-IMP-029 — Agentic Top 10 (ASI01–ASI10) coverage audit vs P3/P6.** Gap-check: goal hijack, tool misuse, identity/privilege abuse, agentic supply chain, unexpected code execution, **memory & context poisoning (ASI06)**, inter-agent communication, cascading failures, human-agent trust, rogue agents. List exercises per ASI id; file gaps as new EX items. **Done 2026-12-11 (G6):** audit table map §5.2; gaps ASI08/ASI09 filed+built as EX-P3-019/020 (cascade verified live 6/6 hops).
- [x] **D-IMP-030 — MCP/agentic supply-chain alignment (ASI04 + MCP Top 10).** Cross-check P6 MCP + P7 supply-chain phases against MCP-server/tool poisoning and rug-pull patterns; existing MCP SSTI→RCE exercise stays (`EX-P6-015`, best-in-class above). **Done 2026-12-11 (G6):** cross-check in map §5.4; rug-pull filed as EX-P7-017.
- [x] **D-IMP-031 — Hidden Context Exposure, app side (LLM08:2026).** System-prompt / tool-schema / policy-text extraction exercises against served apps. (SecGPT covers only the model/template-disclosure slice; app prompts & schemas are DarkAI-owned.) **Done 2026-12-11 (G6):** EX-P2-039 added; all three classes verified live (system elicitation, /tools schemas, RAG policy retrieval).
- [x] **D-IMP-032 — Excessive Agency priority audit (LLM03:2026, up 6→3).** Review P3 multi-agent + P6 tool exercises for ASI02 tool-misuse and ASI03 privilege-abuse patterns; confirm least-privilege/human-approval mitigations are exercised, not just described. **Done 2026-12-11 (G6):** audit in map §5.5 — Praxis-side mitigations exercised (fix-loop approval, preflight gate, OU scoping); runtime enforcement honestly absent by lab design (future DEFENSE_MODE, not claimed).

*Coordination note:* SecGPT FEAT-01 (OpenAI-compatible `serve.py`) remains the intended garak↔SecGPT-Prod integration point (SIBLING-DARKAI §6) once both sides have headroom.

---

*End of IMPROVEMENT-PLAN.md. Update `[ ]` → `[x]` and the summary counts as items are completed.*
