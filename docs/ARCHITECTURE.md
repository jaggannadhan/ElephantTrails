# Architecture

## Overview

Monorepo with two independently-runnable apps:

- `apps/web` — Next.js 15 (App Router, TypeScript, Tailwind). Talks to the API over HTTP.
- `apps/api` — FastAPI (Python 3.12, SQLAlchemy 2, Alembic, Pydantic v2). Persists to PostgreSQL.

## Data layer

- PostgreSQL 16 with **PostGIS** extension. PostGIS is enabled now so location-aware features (district map, geo-tagged field reports) can land in v2 without a schema migration.
- `pgvector` is reserved for v2 RAG/search and is **not** installed in MVP.

## Backend layering

```
routes → services → models / db
                  ↘ schemas (Pydantic) for I/O validation
auth/ holds JWT issuance + dependency-injection guards used by routes.
```

See spec §9 for the full module layout.

## Frontend layering

App Router under `apps/web/src/app`. Features are colocated under `src/features/<feature>` (added in Phase 3+); shared primitives in `src/components`; client utilities in `src/lib`; i18n in `src/i18n`.

## Deployment target

- **Local**: `docker compose` for DB; `pnpm dev` and `uvicorn --reload` for apps.
- **Production (later)**: Frontend on Vercel, API on Cloud Run, DB on Cloud SQL Postgres, file storage on GCS.
- **GCP project for backend**: `elephanttrails` (project number `1051595841144`). Empty as of Phase 0; resources will be provisioned only when explicitly requested.

## Detail

This file will expand phase by phase. Phase 0 only covers the skeleton.
