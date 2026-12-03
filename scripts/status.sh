#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== Container status ==="
docker compose ps
echo
echo "=== API health ==="
curl -i --max-time 5 http://localhost:8000/health || true
echo
echo "=== Resource usage ==="
docker stats --no-stream || true
echo
echo "=== Recent application logs ==="
docker compose logs --tail=30 app
