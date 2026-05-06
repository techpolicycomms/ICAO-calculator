# icec-web

> Open-source, browser-based, API-first replacement for the ICAO Carbon Emissions Calculator (ICEC) v6.0, designed for UN agencies and other organisations that need to calculate, track, and report air-travel CO₂ emissions under the new 4-cabin methodology.

**Unofficial implementation of the ICAO ICEC v6 methodology.** For official UN reporting, consult the ICAO carbon emissions calculator at icao.int. Users remain responsible for the accuracy of their own reporting.

## Status

This repository is under active development. Build phases (per the project plan):

- [x] **Phase 0** Bootstrap monorepo, Docker Compose, CI skeleton, AGPL-3.0.
- [x] **Phase 1** Pure calculation engine (`backend/icec_engine/`) with property-based tests, 95 % coverage.
- [x] **Phase 2** REST API (calc, charter, inventories, transition, reference, auth).
- [x] **Phase 3** Frontend skeleton — every §9 page renders, EN+FR i18n, dark mode.
- [x] **Phase 4** CSV upload + cabin-letter mapping diff + commit + compute (MVP).
- [x] **Phase 5** Quick-calc + charter UI flows + reference search.
- [x] **Phase 6** Baseline transition bridge with side-by-side chart.
- [x] **Phase 7** Exports (XLSX mirroring ICEC tabs / PDF / JSON-LD).
- [x] **Phase 8** Admin (cabin overrides, users, API keys, webhooks, audit log).
- [x] **Phase 9** Hardening — RLS migration, observability hooks, Playwright + k6.
- [x] **Phase 10** Docs (`docs/methodology.md`, `docs/api.md`, `docs/architecture.md`, `docs/deployment.md`).
- [x] **Production** prod Dockerfiles, `docker-compose.prod.yml`, `deploy/fly.toml`, `frontend/vercel.json`, `.env.example`.

## Quickstart

Requires Docker and Docker Compose v2.

```bash
docker compose up --build
```

When all four services report healthy:

| Service  | URL                          |
| -------- | ---------------------------- |
| Frontend | http://localhost:3000        |
| Backend  | http://localhost:8000        |
| API docs | http://localhost:8000/docs   |
| Health   | http://localhost:8000/health |
| Postgres | localhost:5432 (icec/icec)   |
| Redis    | localhost:6379               |

To stop and clean up:

```bash
docker compose down              # stop containers
docker compose down -v           # also remove volumes (Postgres data, node_modules cache)
```

## Repository layout

```
icec-web/
├── backend/                # FastAPI + pure Python calculation engine
│   ├── api/                # FastAPI app (routers, schemas, services)
│   └── icec_engine/        # Pure, framework-agnostic calc module
├── frontend/               # Next.js 15 + React 19 + Tailwind 4
├── docs/                   # Methodology, API, deployment, architecture
└── docker-compose.yml
```

## Tech stack

- **Frontend:** Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS 4, shadcn/ui, TanStack Table, Recharts.
- **Backend:** FastAPI (Python 3.12), Pydantic v2, SQLAlchemy 2, Alembic.
- **Database:** PostgreSQL 16 with Row-Level Security per agency.
- **Auth:** Supabase Auth (email + magic link + SSO via SAML/OIDC); JWT for the API.
- **Background jobs:** Celery + Redis.
- **Tooling:** uv, pnpm, ruff, black, ESLint, Prettier, pre-commit.

## Production deployment

See [docs/deployment.md](./docs/deployment.md) for three supported shapes: self-hosted Docker Compose, Fly.io + Vercel, and Supabase + Vercel. `.env.example` lists every secret you must rotate before going live.

## Licence

AGPL-3.0-or-later. See [LICENSE](./LICENSE).
