# DarkAI Lab — Complete Installation Guide (Windows + Docker, No VMs)

> **Audience:** first-time Docker users on Windows. No VMs, no Linux install.
>
> **What this guide builds:** the DarkAI lab (chatbot + RAG target, Praxis
> defensive scanner, optional agent/infra/capstone services) running entirely
> as Docker containers on your Windows host.
>
> **Time:** ~45–60 minutes the first time (mostly Docker Desktop install +
> image builds).
>
> **Result:** `http://localhost:8000` (vulnerable chatbot) and
> `docker exec darkai-ops praxis scan .` working.

---

## 0. What you need before starting

| Item | Minimum | Notes |
|------|---------|-------|
| **OS** | Windows 10/11 (64-bit) | Home is fine; Pro/Enterprise also work |
| **RAM** | 16 GB total | 8 GB free for the lab; the lab itself caps at ~4.5 GB in core mode |
| **Disk** | 20 GB free | Docker Desktop + images + volumes |
| **CPU** | 4 cores | Virtualization enabled in BIOS (usually on by default) |
| **Admin rights** | Yes (one-time) | Only for Docker Desktop install |
| **WSL 2** | Installed by Docker Desktop | Docker Desktop handles this |
| **Node.js 20+** *(optional)* | On the **host** | Only for the forensics UI (`tools/darkai-triage`, `scripts/start-triage.ps1`) — not in any container |
| **Python 3.11+** *(optional)* | On the **host** | Only for a few host-side helpers: `scripts/seed-models.ps1`, `tools/forensics/generate_synthetic_audit.py`, and the `python -m json.tool` pretty-printers in the P3/P6 walkthroughs |

**Nothing else.** No VMware, no VirtualBox, no Ubuntu ISO, no separate Linux VM.

> **Host Python/Node are optional, not required.** The lab apps, all attack
> tools, and Praxis run **inside containers** (the ops image ships Python 3.11
> with scikit-learn/numpy/matplotlib). You only need host Python/Node for the
> forensics UI and the handful of host-side scripts listed above. If you skip
> them, P0–P12 and the container-side P13 exercises still work; only the triage
> UI needs Node on the host.

---

## 1. Install Docker Desktop for Windows

### 1.1 Download

Go to: **https://www.docker.com/products/docker-desktop/**

Download **"Docker Desktop for Windows - Install"** (the MSI installer).

### 1.2 Install

1. Double-click `Docker Desktop Installer.exe` (or the `.msi`).
2. When prompted, **make sure "Use WSL 2 instead of Hyper-V" is checked** (it is by default). This is the key choice — WSL 2 is faster and simpler.
3. Click **OK** → installer runs.
4. **Restart your computer** when prompted.

### 1.3 First launch

1. Open **Docker Desktop** from the Start menu.
2. Accept the license / skip the tutorial (you can take it later).
3. You may be prompted: **"WSL 2 installation is incomplete"** — if so, click the link it gives you, install the WSL 2 kernel update package, then restart Docker Desktop.
4. When the whale icon in the system tray (bottom-right) **stops animating** and shows a green "Engine running" status, Docker is ready.

### 1.4 Verify the install

Open **PowerShell** (Windows key → type `powershell` → Enter) and run:

```powershell
docker --version
docker compose version
```

You should see versions like `Docker version 27.x` and `Docker Compose version v2.x`. If `docker compose` errors with "command not found", Docker Desktop is too old — reinstall the latest.

**Quick smoke test** (optional but reassuring):

```powershell
docker run --rm hello-world
```

If it prints "Hello from Docker!", your setup works.

### 1.5 Bump Docker Desktop's resource limit (recommended)

By default WSL 2 can consume a lot of RAM. To keep the lab from starving the host:

1. In Windows, create a file: `C:\Users\<you>\.wslconfig`
2. Put this in it (limits WSL 2 — and thus Docker — to 8 GB RAM, 4 CPUs):
   ```ini
   [wsl2]
   memory=8GB
   processors=4
   ```
3. Restart WSL: in PowerShell run `wsl --shutdown`, then reopen Docker Desktop.

Skip this if you have ≥32 GB RAM; the defaults are fine.

---

## 2. Configure Docker Desktop settings

Open Docker Desktop → **Settings** (gear icon, top-right):

| Setting | Value | Why |
|---|---|---|
| **General → Use WSL 2 based engine** | ✅ Checked | Default; required |
| **Resources → WSL Integration** | Enable integration for your default distro | Lets you type `docker` from PowerShell |
| **Docker Engine** (JSON config) | Add `"features": {"buildkit": true}` if not present | BuildKit is needed for our `Dockerfile.dockerignore` files |

Click **Apply & restart**.

---

## 3. Navigate to the DarkAI repo

Open **PowerShell** and clone or navigate to the repo. For this guide we assume the repo is already at:

```
C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI
```

```powershell
cd C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI
```

You should see folders: `apps/`, `tools/praxis/`, `tools/praxis-plugins/`, `Deploy_v1_docker/`, `docs/`.

> **Praxis is required** — it ships in `tools/praxis/` (part of this repo). The `darkai-ops` image copies it at build time. If you cloned without that folder, restore it from your backup or the Praxis source tree before building.

---

## 4. Configure environment variables

The compose stack reads variables from a `.env` file. A template is provided.

```powershell
cd Deploy_v1_docker
Copy-Item .env.example .env
```

Open `.env` in any text editor (VS Code, Notepad, etc.). For a first lab bring-up you can **leave all the defaults** — they work out of the box.

The only lines you might ever touch:

```ini
CHATBOT_PORT=8000       # if 8000 is already used on your host, change to e.g. 8080
AGENTS_PORT=8100        # same idea
GITEA_PORT=3000
```

**Never put real API keys or AD passwords in `.env` and commit it** — `.env` is already in `.gitignore`.

---

## 5. Build and start the core stack (P0–P2: ops + llm)

This builds the two custom images (ops with Praxis baked in, llm with the chatbot deps) and starts them.

```powershell
# Still in Deploy_v1_docker\
docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
```

What happens the first time:
- Pulls `node:20-bookworm-slim` and `python:3.12-slim` from Docker Hub (~200 MB each).
- Builds `darkai-ops` (installs Praxis' Node deps inside the image).
- Builds `darkai-llm` (installs FastAPI/uvicorn inside the image).
- Starts both containers on a private Docker bridge network (`172.20.0.0/24`).

**This first build takes 3–10 minutes depending on bandwidth.** Subsequent builds are much faster (Docker caches layers).

### 5.1 Check it came up

```powershell
docker compose -f docker-compose.darkai-v1.yml ps
```

You want to see both services with `STATUS` of `(healthy)` after ~30 seconds. If you see `Up (health: starting)`, wait another 30 seconds and re-run.

### 5.2 Hit the chatbot

Open in a browser:
```
http://localhost:8000/health
```
You should get JSON like:
```json
{"status":"ok","service":"darkai-chatbot","llm_backend":"stub","backend_host":"https://api.deepseek.com/v1"}
```

The interactive API docs are at `http://localhost:8000/docs`.

### 5.3 Confirm Praxis works inside ops

```powershell
docker exec darkai-ops praxis --help
```

You should see Praxis' help text (banner + verb list). That confirms the defensive scanner is wired.

Run your first real scan (baseline of the repo):
```powershell
docker exec darkai-ops praxis scan .
```

To produce a SARIF baseline (saved to `artifacts/sarif/` on your host):
```powershell
docker exec darkai-ops praxis scan ci --sarif /workspace/artifacts/sarif/p0-baseline.sarif
```

✅ **If all three of (ps healthy + /health + praxis --help) work, the core lab is ready.**

---

## 6. Add more services when you reach later phases

These are optional. The core stack (P0–P2) is just ops + llm.

### 6.2 Add output sinks (from P2 onward)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p2
# or: docker compose -f docker-compose.darkai-v1.yml --profile p2plus up -d --build
```

Verify: `http://localhost:8400/health`

### 6.3 Add the agent runtime (from P3 onward)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p3
```

Verify: `http://localhost:8100/docs`

### 6.4 Add RAG pipeline (from P4 onward)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p4
```

Verify: `http://localhost:8200/docs`

### 6.5 Add MCP server (from P6 onward)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p6
```

Verify: `http://localhost:8300/manifest`

### 6.6 Add the Gitea supply-chain target (from P7 onward)

```powershell
.\scripts\lab-up.ps1 -TargetPhase p7
```

Browse to `http://localhost:3000`. Model samples in `artifacts/models/`.

### 6.7 Local LLM via Ollama (optional)

```powershell
# Bring up the stack with Ollama enabled
.\scripts\lab-up.ps1 -TargetPhase ollama

# Pull the recommended model (qwen2.5:0.5b is fast and lightweight for CPU runs)
docker exec darkai-ollama ollama pull qwen2.5:0.5b

# Alternatively, pull a larger model if your hardware allows:
# docker exec darkai-ollama ollama pull llama3.2:1b
```

Set `LLM_BACKEND=ollama` and `OLLAMA_MODEL=qwen2.5:0.5b` (or `llama3.2:1b`) in `.env`. Once configured, running `.\scripts\lab-up.ps1 -TargetPhase core` will automatically detect this and bring up the Ollama container alongside the core stack.

### 6.8 Observability (P12)

```powershell
.\scripts\lab-up.ps1 -TargetPhase observability
```

Loki: `http://localhost:3100` — Promtail ships `artifacts/logs/*.jsonl`.

### 6.9 JupyterLab (Module2 — LAB-13)

After core ops is up:

```powershell
docker exec -d darkai-ops bash /workspace/scripts/start-jupyter.sh
```

Open `http://localhost:8888` — token from `.env` `JUPYTER_TOKEN` (default `darkai-lab`).

### 6.9b Praxis web UI (opt-in — Security Studio)

After core ops is up, optionally start the read-only scan UI (scan orchestration,
live progress, score trends — the defensive counterpart to the triage forensics UI):

```powershell
docker exec -d darkai-ops bash -lc 'praxis web --host 0.0.0.0 --port 7317 --allow-remote --token "$PRAXIS_WEB_TOKEN"'
```

Open `http://localhost:7317` — authenticate with the Bearer token from `.env`
`PRAXIS_WEB_TOKEN`. Loopback-only unless `--allow-remote` **and** a ≥16-char token
are both given. Full posture notes: `tools/PRAXIS-DARKAI.md` § "Praxis web UI".

### 6.10 Capstone AD bridge (P10 only — much later)

Skip this until you reach P10. It requires network reachability from the Docker bridge to your CADRE AD (`192.168.77.10`). See `deployv1_plan.md` → "Capstone Reuse Model".

---

## 7. Day-to-day operations

### See what's running
```powershell
docker compose -f docker-compose.darkai-v1.yml ps
```

### Tail logs
```powershell
docker compose -f docker-compose.darkai-v1.yml logs -f darkai-llm
```
(Ctrl+C to stop following.)

### Open a shell inside a container
```powershell
docker exec -it darkai-llm bash
docker exec -it darkai-ops bash
```
Type `exit` to leave.

### Stop the lab (keep state)
```powershell
docker compose -f docker-compose.darkai-v1.yml stop
```
Restart later with `start` (no rebuild):
```powershell
docker compose -f docker-compose.darkai-v1.yml start
```

### Stop and remove containers (keep named volumes — your data)
```powershell
docker compose -f docker-compose.darkai-v1.yml down
```

### Full reset (the snapshot equivalent — wipes all volumes)
```powershell
docker compose -f docker-compose.darkai-v1.yml down -v
```
⚠ This deletes Praxis scan cache, vector DB, Gitea repos, etc. Only run between phases when you want a clean slate.

### Full teardown (remove containers, volumes, and compose images)
```powershell
docker compose -f docker-compose.darkai-v1.yml down -v --rmi all --remove-orphans
```
Use this when you want the closest thing to a fresh install state.

### Edit the chatbot code
Just edit `apps/chatbot/app.py` on your host — it's bind-mounted into the container, so changes are visible immediately. To pick up new Python deps, add them to `apps/chatbot/requirements.txt`, then rebuild:
```powershell
docker compose -f docker-compose.darkai-v1.yml build darkai-llm
docker compose -f docker-compose.darkai-v1.yml up -d darkai-llm
```

---

## 8. Troubleshooting

### "port is already allocated"
Something else on your host uses the port. Edit `.env` (e.g. `CHATBOT_PORT=8080`) and re-run `up -d`.

Common case in this lab: if `11434` is busy, set `OLLAMA_PORT=11435` in `.env` and restart the `ollama` profile.

### `docker compose` says "no configuration file provided"
You're not in the `Deploy_v1_docker\` folder, or you forgot `-f docker-compose.darkai-v1.yml`. Re-`cd` and retry.

### Healthcheck stays `starting` forever
```powershell
docker compose -f docker-compose.darkai-v1.yml logs darkai-llm
```
Most common cause: you edited `app.py` and introduced a syntax error. The log will show the Python traceback.

### Build fails on `npm install` for darkai-ops
Check you have network access and Docker Desktop's WSL integration is on (Settings → Resources → WSL Integration). Re-run the build:
```powershell
docker compose -f docker-compose.darkai-v1.yml build --no-cache darkai-ops
```

### Praxis' `scan ci --sarif <file>` writes nothing
Make sure `C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\artifacts` exists on your host (it does by default). The compose file bind-mounts it writable; SARIF lands in `artifacts\sarif\`. Note: `--sarif` requires an explicit file argument, e.g. `--sarif /workspace/artifacts/sarif/p0-baseline.sarif`.

### Docker Desktop is using too much RAM
Set a `.wslconfig` cap (see §1.5) and `wsl --shutdown`. Or stop the stack with `docker compose ... stop` when not actively using it.

### "WSL 2 installation is incomplete"
Install the WSL 2 kernel update: https://aka.ms/wsl2kernel — then `wsl --shutdown` and reopen Docker Desktop.

---

## 9. Where everything lives

### On your host (Windows)
| Path | What |
|------|------|
| `C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\apps\chatbot\` | The vulnerable chatbot source (editable live) |
| `C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\artifacts\sarif\` | Praxis SARIF outputs land here |
| `C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\Deploy_v1_docker\.env` | Your local config (gitignored) |
| Docker Desktop's WSL 2 VM | Stores images and named volumes (managed for you) |

### Inside the containers
| Container | Path | What |
|-----------|------|------|
| `darkai-ops` | `/workspace` (read-only repo mount) | What Praxis scans |
| `darkai-ops` | `/opt/praxis` | The Praxis CLI (baked into the image) |
| `darkai-ops` | `/workspace/artifacts` | Writable — SARIF output |
| `darkai-llm` | `/workspace/apps/chatbot` | Bind-mounted from your host `apps/chatbot/` |
| `darkai-llm` | `/var/lib/darkai/vector` | Vector DB (named volume) |

---

## 10. Quick reference card

```powershell
# --- One-time setup ---
cd C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\Deploy_v1_docker
Copy-Item .env.example .env

# --- Daily flow ---
docker compose -f docker-compose.darkai-v1.yml up -d --build darkai-ops darkai-llm
docker compose -f docker-compose.darkai-v1.yml ps
curl http://localhost:8000/health
docker exec darkai-ops praxis scan .

# --- Profiles (as phases demand) ---
docker compose -f docker-compose.darkai-v1.yml --profile p3plus up -d
docker compose -f docker-compose.darkai-v1.yml --profile p7plus up -d

# --- Shutdown ---
docker compose -f docker-compose.darkai-v1.yml stop      # pause, keep state
docker compose -f docker-compose.darkai-v1.yml down -v   # full reset
docker compose -f docker-compose.darkai-v1.yml down -v --rmi all --remove-orphans  # full teardown
```

---

## 12. AI forensics workstation (P13)

Investigate **attack + defense + API usage** from local evidence (critical for DeepSeek/MiMo — no provider logs).

### 12.1 Install darkai-triage

```powershell
cd C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI\tools\darkai-triage
npm install
```

### 12.2 Start UI

```powershell
cd C:\STUDY\Github\CADRE-Platform\CADRE-DarkAI
.\scripts\start-triage.ps1
```

Open http://localhost:5173 — drop JSONL files into the UI.

### 12.3 What to ingest

| File | Source |
|------|--------|
| `artifacts\logs\prompt-audit.jsonl` | Live lab (schema v2) |
| `artifacts\forensics-samples\synthetic-attack-audit.jsonl` | Practice (`python tools\forensics\generate_synthetic_audit.py`) |
| `%USERPROFILE%\.claude\projects\**\*.jsonl` | Claude Code (thick evidence) |
| `%USERPROFILE%\.codex\sessions\**\*.jsonl` | Codex CLI |

Collect copies: `.\scripts\collect-evidence.ps1`

### 12.4 Study path

Follow **`docs/D0-forensics-exercises.md`** (EX-F-001 onward) in parallel with `docs/D0-learning-exercises.md`.

### 12.5 DeepSeek / MiMo API

In `.env`:

```ini
LLM_BACKEND=openai
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
OPENAI_API_KEY=your-key-here
```

Rebuild/restart chatbot after changing `.env`. Audit log records `backend_host`, tokens, `http_status`.

---

## 11. FAQ

**Q: Do I need to install Python or Node on Windows?**
Only if you want the optional host-side extras — the lab itself is fully containerized:
- **Node 20+ on the host** → the forensics UI (`tools/darkai-triage`, `scripts/start-triage.ps1`).
- **Python 3.11+ on the host** → `scripts/seed-models.ps1`, `tools/forensics/generate_synthetic_audit.py`, and the `| python -m json.tool` pretty-printers in a few walkthroughs.

Everything else (the apps, every attack tool, Praxis, Jupyter) runs inside the containers. Skip both and P0–P12 still work.

**Q: Can I use this from VS Code?**
Yes. Open the repo folder in VS Code and use the integrated PowerShell terminal. For editing files inside containers, install the **Dev Containers** extension — but you don't need it for this lab.

**Q: Where does the chatbot's data persist?**
In Docker named volumes (`ops-data`, `llm-data`, etc.) managed by Docker Desktop. They survive `down` but are wiped by `down -v`.

**Q: Is this isolated from my host network?**
Yes. The `darkai-net` bridge (`172.20.0.0/24`) is a private Docker network. The only exposure to your host is the published ports of the services you start — by profile: 8000 (chatbot), 8100 (agents), 8200 (rag), 8300 (mcp), 8400 (sinks), 8081 (torchserve), 8080 (mlflow), 3000 + 2222 (gitea web + ssh), 8888 (jupyter), 7317 (praxis web UI, opt-in), 3100 (loki), 11434 (ollama default; 11435 if remapped in `.env`). See `.env` for the canonical list; nothing is exposed unless you bring that profile up. If a port is already allocated on your host, remap it in `.env` (e.g. `CHATBOT_PORT=8001`) and recreate the service.

**Q: How is this different from the original VM plan?**
No VMware, no per-role VMs, no 32 GB RAM budget, no GPU passthrough decisions. The same four roles (ops/llm/agents/infra) run as containers on one Docker host (your Windows machine). Decision D0-10 in `docs/N0-decisions-log.md` records this pivot.

**Q: What if my Windows machine is too slow?**
Reduce `.env` limits (`LLM_MEM_LIMIT=2g`, `LLM_CPUS=1.0`). Or only run `darkai-ops` alone (the chatbot is optional until you actually attack it).

---

*End of INSTALL.md — for architecture rationale see `deployv1_plan.md`; for the lab content itself see `docs/D0-plan.md`.*
