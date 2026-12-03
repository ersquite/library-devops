# Library Management System — DevOps project (Variant 1)

Кітаптарды, оқырмандарды және кітап беру/қайтаруды есепке алудың оқу прототипі.

## 1. Architecture

```text
User / Browser
      |
      v
FastAPI application :8000
      |
      v
PostgreSQL database :5432 (internal Docker network)
      |
      v
Named volume: postgres_data

GitHub Actions -> compile -> pytest -> Docker build
Bash scripts -> deploy / status / backup / restore
```

## 2. Features

- Add and search books by title or author.
- Register readers.
- Borrow and return books.
- List books, readers and loans.
- Health endpoint: `/health`.
- Interactive API documentation: `/docs`.

## 3. Run locally with Docker

```bash
cp .env.example .env
# Change POSTGRES_PASSWORD in .env before use.
chmod +x scripts/*.sh
./scripts/deploy.sh
```

Open http://localhost:8000/docs.

## 4. API examples

Add a book:

```bash
curl -X POST http://localhost:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Abai Zholy","author":"Mukhtar Auezov","year":1942,"copies":2}'
```

Search books:

```bash
curl "http://localhost:8000/books?search=Abai"
```

Register a reader:

```bash
curl -X POST http://localhost:8000/readers \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Reader","email":"reader@example.com"}'
```

Borrow a book (replace IDs with actual IDs):

```bash
curl -X POST http://localhost:8000/loans \
  -H "Content-Type: application/json" \
  -d '{"book_id":1,"reader_id":1}'
```

## 5. Tests and CI

Run tests locally:

```bash
pip install -r requirements.txt
pytest -v
```

GitHub Actions runs compile checks, tests and Docker image build on push and pull request.

## 6. Operations and monitoring

```bash
./scripts/status.sh
docker compose logs -f app
docker stats
```

## 7. Backup and restore

Create a backup:

```bash
./scripts/backup.sh
```

Restore a backup (this replaces current database contents):

```bash
./scripts/restore.sh backups/library_YYYYMMDD_HHMMSS.sql.gz
```

## 8. Security

- Database password is read from `.env`; `.env` is excluded from Git.
- `.env.example` contains only a placeholder password.
- Application container runs as non-root `appuser`.
- Database is not published to the host.
- Application container drops Linux capabilities, uses read-only root filesystem, `no-new-privileges`, and resource limits.
- PostgreSQL data is stored in a named volume.

## 9. Git workflow

```bash
git init
git add .
git commit -m "Initial library management system"
git branch -M main
git checkout -b feature/library-api
```
