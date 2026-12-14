# Contributing to CADRE-DarkAI

DarkAI is an isolated Docker AI red-team lab (CADRE Plan 12). Contributions are
welcome within that boundary — please read this first.

## Ground rules

- **Isolation is non-negotiable.** Lab services stay on the `172.20.0.0/24`
  Docker bridge. Do not bridge it to production or to the main CADRE
  `192.168.77.0/24` lab. The only sanctioned exception is the P10 capstone
  override (`OU=DarkAI,DC=cadre,DC=local`, decision D0-14).
- **No secrets in git.** Real keys/tokens only in `Deploy_v1_docker/.env`
  (gitignored). `.env.example` carries placeholders only.
- **Intentionally vulnerable stays intentional.** New vulns in lab apps must be
  (a) scoped to the exercise that teaches them, and (b) allowlisted in
  `.praxis.policy.json` with that exercise ID. Unexpected findings should be fixed.
- **Public references only in release docs.** Cite MITRE ATLAS, OWASP, NIST,
  Google SAIF (see `Ref/ref_course_sources.md`) — no proprietary course material,
  chapter filenames, or trademarks in tracked files.

## Getting set up

See `Deploy_v1_docker/INSTALL.md`, then:

```powershell
.\scripts\lab-up.ps1 -TargetPhase core
docker exec darkai-ops praxis --help
```

## Making changes

1. Keep the project records current when a lab-engineering item changes status
   (maintainer-local checklist and session log — not tracked in this repo).
   Study progress goes in the exercises docs / `phases/pX/artifacts/`.
2. Keep app bind-mounts `:ro` in the base compose file (DES-01); use
   `docker-compose.dev.yml` overlay for live editing.
3. Add new endpoints' audit events using `darkai_common.audit_log` with
   `log_path=settings.audit_log_path` — audit is the forensic ground truth here.
4. Praxis is a synced snapshot: develop in the standalone `Praxis` repo and sync
   per `tools/PRAXIS-DARKAI.md` §"Sync procedure" (incl. the redaction layer and
   the `darkai-ops` rebuild). Do not fork `tools/praxis/` locally.

## Verification before submitting

```powershell
docker compose -f Deploy_v1_docker/docker-compose.darkai-v1.yml config
python -m py_compile apps/chatbot/app.py   # (each edited .py)
.\scripts\detect.ps1                       # detection rules still fire sanely
npm test --prefix tools/darkai-triage      # if triage changed
docker exec darkai-ops praxis scan .       # no NEW non-allowlisted findings
```

Bring up only the compose profile your change touches (`lab-up.ps1 -TargetPhase
p2|p3|p4|p6|p7|p8|ollama|observability|full`) and confirm `/health` endpoints.
Tear down the `p8plus` stubs when idle — they are deliberately exploitable.

## Reporting bugs

Open an issue with: affected phase/profile, exact commands run, expected vs
actual behavior, and the relevant `prompt-audit.jsonl` lines (redacted).
