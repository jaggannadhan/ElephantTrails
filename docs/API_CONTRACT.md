# API Contract

Canonical endpoint list lives in spec §11. As routes are implemented in Phase 1 and Phase 2 this file will be filled in with request/response schemas, auth requirements, and error codes for each endpoint.

## Phase 0 endpoints

| Method | Path      | Auth | Description                |
| ------ | --------- | ---- | -------------------------- |
| GET    | `/health` | none | Liveness probe. `{"status":"ok"}` |

## Conventions (planned)

- All responses are JSON, UTF-8.
- Authenticated endpoints expect `Authorization: Bearer <jwt>`.
- Error responses follow FastAPI's default `{"detail": "..."}` shape unless documented otherwise.
- Timestamps are ISO-8601 UTC (`...Z`).
- IDs are UUID v4 strings.
- Pagination (when added): `?page=&page_size=`, response wraps items in `{ items, total, page, page_size }`.
