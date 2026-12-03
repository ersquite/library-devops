#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -f .env ]]; then
  echo "ERROR: .env not found."
  exit 1
fi

set -a
source .env
set +a

mkdir -p backups
timestamp="$(date +%Y%m%d_%H%M%S)"
backup_file="backups/library_${timestamp}.sql"

docker compose exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" > "$backup_file"
gzip "$backup_file"
echo "Backup created: ${backup_file}.gz"
