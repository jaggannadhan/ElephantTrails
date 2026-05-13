# Elephant Trails / வேழத் தாரை

Tamil Nadu-first verified agronomy knowledge network. See the project brief in conversation context for the full vision.

## Project structure

```
apps/
  web/   Next.js 15 frontend (TypeScript, Tailwind, App Router)
  api/   FastAPI backend (Python 3.12, SQLAlchemy, PostgreSQL + PostGIS)
docs/    Architecture and product docs
```

## Prerequisites

- Node 20 LTS
- pnpm 9+
- Python 3.12
- Docker + Docker Compose

## Local development

### 1. Configure environment

```bash
cp .env.example .env
```

### 2. Start the database

```bash
docker compose up -d
```

PostgreSQL 16 + PostGIS on `localhost:5432`.

### 3. Start the backend

```bash
cd apps/api
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8001
```

Health check: <http://localhost:8001/health>

> Port 8001 (not the FastAPI default 8000) is used because port 8000 is reserved for another local project. See `.env.example` (`API_PORT`).

### 4. Start the frontend

```bash
cd apps/web
pnpm install
pnpm dev
```

Web app: <http://localhost:3002>

> Port 3002 (not the Next.js default 3000) is used because 3000 and 3001 are taken locally. The `pnpm dev` script binds to 3002. See `.env.example` (`WEB_PORT`).

### 5. Run migrations (Phase 1+)

```bash
cd apps/api
alembic upgrade head
```

### 6. Seed database (Phase 1+)

```bash
cd apps/api
python -m app.seed.seed_data
```

## Implementation phases

The build proceeds in numbered phases (0 through 6). See [Implementation.txt](Implementation.txt) for the per-phase log and current status.
