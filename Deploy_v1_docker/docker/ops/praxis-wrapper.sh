#!/usr/bin/env bash
# Praxis wrapper for the darkai-ops container.
#
# Invokes the image-baked Praxis CLI (deps installed at /opt/praxis/node_modules).
# Scan targets resolve against CWD, which compose sets to /workspace (the
# bind-mounted repo root). SARIF / artifacts land under /workspace/artifacts,
# which is bind-mounted writable in docker-compose.darkai-v1.yml.
#
# Usage inside the container (or via `docker exec darkai-ops praxis ...`):
#   praxis --help
#   praxis scan .
#   praxis scan ci --sarif
#   praxis scan standard owasp-llm
#   praxis agents audit
set -euo pipefail

PRAXIS_CLI="/opt/praxis/cli/bin/praxis.js"

if [[ ! -f "$PRAXIS_CLI" ]]; then
  echo "praxis: CLI not found at $PRAXIS_CLI (image build issue)" >&2
  exit 127
fi

exec node "$PRAXIS_CLI" "$@"
