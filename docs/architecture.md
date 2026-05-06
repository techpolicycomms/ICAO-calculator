# Architecture

## High-level

```
┌──────────────────────────────────────────────────────────────────┐
│                    Browser (Next.js 15 + React 19)                │
│     Tailwind 4 · shadcn/ui · TanStack Table · Recharts            │
└──────────────────────────────────────────────────────────────────┘
                              │ HTTPS / fetch
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│                  FastAPI (Python 3.12) · /v1/*                    │
│  Auth (JWT + API key) · Rate limiter (slowapi) · RFC 7807 errors  │
│  Routers ─┬─ calc       (engine wrapper)                          │
│           ├─ inventories (DB + CSV intake)                        │
│           ├─ exports     (XLSX, PDF, JSON-LD)                     │
│           ├─ transition  (engine wrapper)                         │
│           ├─ admin       (users, keys, webhooks, audit)           │
│           └─ reference   (engine read-through)                    │
└──────────────────────────────────────────────────────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
┌──────────────┐   ┌──────────────────┐   ┌────────────────────┐
│  icec_engine │   │  PostgreSQL 16   │   │      Redis 7       │
│   (pure Py)  │   │  RLS per agency  │   │  rate-limit cache  │
└──────────────┘   └──────────────────┘   └────────────────────┘
```

## Module layering

- `backend/icec_engine/` — pure functions, only depends on `csv`/`math`. No DB, no FastAPI. Runs from a notebook or CLI.
- `backend/api/` — FastAPI app: routers → services → SQLAlchemy models → Postgres.
- `frontend/` — Next.js App Router with a single `lib/api.ts` client. No business logic in components.

## Determinism

- The engine sorts aircraft by IATA before computing weighted averages so floating-point ordering is stable.
- Reference data is loaded with `lru_cache(maxsize=8)` keyed by ICEC version.
- Each inventory immutably records the ICEC version it used.

## Multi-tenancy

Postgres row-level security gates every agency-scoped table. The principal-resolution dependency issues `SET LOCAL app.current_agency = <uuid>` on each request, and the `agency_isolation` policy filters rows. Tables that hang off `inventories` (flights, charter_flights, cosia_offsets, inventory_versions) join through the parent.

## Reproducibility / audit

`audit_log` captures `before` / `after` JSONB on every mutating admin action. `inventory_versions` snapshots the full JSON of an inventory (header + flights) so legacy years can always be reconstructed.

## Async work (Phase 9 placeholder)

Batches > 10 000 rows return 413 today. Celery + Redis are wired into `docker-compose.yml`; the Celery worker module lives in `backend/api/workers/` and will accept `/v1/calc/batch` jobs in a follow-up.
