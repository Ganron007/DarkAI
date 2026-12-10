#!/usr/bin/env bash
# Link Praxis from in-tree tools/praxis (parent-tracked).
# Also symlinks tools/praxis-plugins/ → .praxis/agents/ so the Praxis
# plugin-loader (which scans [cwd]/.praxis/agents/) discovers custom DarkAI agents.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PRAXIS_DIR="$REPO_ROOT/tools/praxis"
if [[ ! -f "$PRAXIS_DIR/package.json" ]]; then
  echo "Praxis not found at: $PRAXIS_DIR" >&2
  exit 1
fi
echo "Linking Praxis from: $PRAXIS_DIR"
cd "$PRAXIS_DIR"
npm install
npm link

# Plugin symlink: .praxis/agents → tools/praxis-plugins
PLUGINS_DIR="$REPO_ROOT/tools/praxis-plugins"
AGENTS_LINK="$REPO_ROOT/.praxis/agents"
if [[ -d "$PLUGINS_DIR" ]]; then
  mkdir -p "$REPO_ROOT/.praxis"
  # BUG-01: .praxis/agents/.gitkeep is committed (compose mountpoint), so the
  # directory always "exists" and the symlink was never created. Treat a
  # directory containing ONLY .gitkeep (or nothing) as absent — but never
  # delete a directory holding real plugins or an existing symlink.
  if [[ -d "$AGENTS_LINK" && ! -L "$AGENTS_LINK" ]]; then
    non_gitkeep="$(find "$AGENTS_LINK" -mindepth 1 -maxdepth 1 ! -name '.gitkeep' -print -quit)"
    if [[ -z "$non_gitkeep" ]]; then
      rm -rf "$AGENTS_LINK"
      echo "Removed .gitkeep-only .praxis/agents so the symlink can be created (git will show .gitkeep as deleted until you restore/commit it)."
    else
      echo ".praxis/agents already exists with content — skipping symlink creation."
    fi
  fi
  if [[ ! -e "$AGENTS_LINK" ]]; then
    ln -s "$PLUGINS_DIR" "$AGENTS_LINK"
    echo "Linked .praxis/agents → tools/praxis-plugins"
  fi
else
  echo "No tools/praxis-plugins/ found — skipping agent symlink"
fi

echo "Done. Verify: praxis --help"
