#!/usr/bin/env bash
# Start JupyterLab inside darkai-ops (LAB-13 / COAE Mod2)
set -euo pipefail
TOKEN="${JUPYTER_TOKEN:-darkai-lab}"
exec jupyter lab \
  --ip=0.0.0.0 \
  --port=8888 \
  --no-browser \
  --NotebookApp.token="${TOKEN}" \
  --notebook-dir=/workspace/phases/p0/notebooks
