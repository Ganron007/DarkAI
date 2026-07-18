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
  if [[ ! -e "$AGENTS_LINK" ]]; then
    ln -s "$PLUGINS_DIR" "$AGENTS_LINK"
    echo "Linked .praxis/agents → tools/praxis-plugins"
  fi
else
  echo "No tools/praxis-plugins/ found — skipping agent symlink"
fi

echo "Done. Verify: praxis --help"
