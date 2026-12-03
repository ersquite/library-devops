#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -f .env ]]; then
  echo "ERROR: .env not found. Copy .env.example to .env and configure it."
  exit 1
fi

echo "Building and starting Library Management System..."
docker compose up -d --build
echo "Waiting for API health endpoint..."
for attempt in {1..30}; do
  if curl -fsS http://localhost:8001/health; then
    echo
    echo "Deployment successful."
    exit 0
  fi
  sleep 2
done

echo "ERROR: API did not become healthy."
docker compose logs --tail=80
exit 1
