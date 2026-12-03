#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# -ne 1 ]]; then
  echo "Usage: ./scripts/restore.sh backups/backup_file.sql.gz"
  exit 1
fi

backup_file="$1"
if [[ ! -f "$backup_file" ]]; then
  echo "ERROR: Backup file not found: $backup_file"
  exit 1
fi

set -a
source .env
set +a

echo "WARNING: This will replace current database contents."
read -r -p "Continue? (yes/no): " answer
[[ "$answer" == "yes" ]] || exit 0

gunzip -c "$backup_file" | docker compose exec -T db psql \
  -U "$POSTGRES_USER" -d "$POSTGRES_DB"
echo "Database restore completed."
