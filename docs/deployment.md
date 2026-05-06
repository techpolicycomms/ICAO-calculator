# Deployment

icec-web ships with three supported deployment shapes. Pick whichever matches your operations team.

## Option A — Self-hosted (Docker Compose)

Best for UN agencies that already run Postgres on-prem and want everything inside their data perimeter.

```bash
cp .env.example .env                           # fill in secrets
docker compose -f docker-compose.yml -f docker-compose.prod.yml build
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
docker compose exec backend alembic current   # verify migrations
```

The optional `caddy` service in `docker-compose.prod.yml` terminates TLS via Let's Encrypt; edit `deploy/Caddyfile` with your hostname before launch. If you front the stack with another reverse proxy, comment the `caddy` service out.

## Option B — Backend on Fly.io, frontend on Vercel

This is the recommended cloud shape: edge frontend, isolated backend, managed Postgres.

```bash
# --- backend ---
cd backend
flyctl launch --copy-config --name icec-backend --dockerfile Dockerfile.prod
flyctl postgres create --name icec-postgres
flyctl postgres attach icec-postgres -a icec-backend
flyctl secrets set \
  ICEC_SECRET_KEY=$(openssl rand -base64 48) \
  ICEC_ENV=production \
  -a icec-backend
flyctl deploy -c ../deploy/fly.toml

# --- frontend ---
cd ../frontend
vercel deploy --prod --build-env NEXT_PUBLIC_API_BASE_URL=https://icec-backend.fly.dev
```

`vercel.json` adds the security headers; it picks up `pnpm` automatically.

## Option C — Supabase + Vercel

If your agency uses Supabase Auth (SAML/OIDC), point the backend at Supabase Postgres and let Supabase handle SSO. The backend's JWT verification works against Supabase tokens with no code changes — just set `ICEC_SECRET_KEY` to the Supabase JWT secret.

## Post-deploy checklist

- [ ] First admin login creates the agency. Set `ICEC_BOOTSTRAP_DEMO_AGENCY=0` in production so no demo account ships.
- [ ] Run `alembic upgrade head` (the prod entrypoint does this automatically).
- [ ] Verify `GET /health` returns 200.
- [ ] Issue a real API key under Admin → API keys.
- [ ] Configure agency-level cabin-mapping overrides under Admin → Cabin mappings.
- [ ] Drop the licensed ICAO ICEC v6 CSVs into `backend/icec_engine/data/v6.0/` and rebuild the image.
- [ ] Drop the benchmark CSV into `backend/icec_engine/tests/benchmark.csv` and run `pytest -k benchmark` until parity is ≤ 1 %.
- [ ] Set `SENTRY_DSN` and `OTEL_EXPORTER_OTLP_ENDPOINT` to plug observability into your stack.

## Rollback

Every release is image-tagged. To roll back a Fly deploy:

```bash
flyctl releases --app icec-backend
flyctl releases rollback <version> --app icec-backend
```

Vercel rollback is one click on the dashboard.
