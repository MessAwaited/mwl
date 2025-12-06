#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
COMPOSE_FILE="$REPO_ROOT/infra/docker/docker-compose.yml"

if ! command -v docker >/dev/null; then
  echo "[ERROR] Docker не установлен или не в PATH" >&2
  exit 1
fi

echo "[INFO] Старт docker-compose из $COMPOSE_FILE"
cd "$REPO_ROOT"
docker compose -f "$COMPOSE_FILE" up --build
