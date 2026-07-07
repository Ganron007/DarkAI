#!/usr/bin/env bash
# Link Praxis from in-tree tools/praxis (parent-tracked).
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
echo "Done. Verify: praxis --help"
