# icec-web API

OpenAPI 3.1 documentation is served at `/docs` (Swagger UI) and `/redoc`. The schema itself is at `/openapi.json`.

## Auth

Two authentication methods are accepted on every `/v1/*` endpoint:

- `Authorization: Bearer <jwt>` — issued by `POST /v1/auth/login` with email + password.
- `X-API-Key: icec_…` — issued by `POST /v1/admin/api-keys` (admin role only). Shown once at creation.

Both bind the per-request `agency_id` for Postgres row-level security.

## Endpoint surface

| Method | Path                                          | Description                                            |
| ------ | --------------------------------------------- | ------------------------------------------------------ |
| POST   | `/v1/auth/login`                              | email + password → JWT                                 |
| POST   | `/v1/auth/magic-link`                         | request a magic-link nonce                             |
| POST   | `/v1/calc/route`                              | Single airport-pair calculation                        |
| POST   | `/v1/calc/batch`                              | Batch (≤ 10 000 rows synchronous)                      |
| POST   | `/v1/calc/charter/{aircraft,passenger,fuel}`  | Charter modes                                          |
| GET    | `/v1/calc/jobs/{job_id}`                      | Async job status (501 today; lands with Celery)        |
| GET    | `/v1/inventories`                             | List per-agency inventories                            |
| POST   | `/v1/inventories`                             | Create inventory                                       |
| GET    | `/v1/inventories/{id}`                        | Inventory detail with totals                           |
| POST   | `/v1/inventories/{id}/upload`                 | CSV/XLSX upload + preview + mapping diff               |
| POST   | `/v1/inventories/{id}/compute`                | Commit + compute the inventory                         |
| GET    | `/v1/inventories/{id}/flights`                | Per-row results (paginated)                            |
| POST   | `/v1/inventories/{id}/version`                | Snapshot a JSONB version                               |
| GET    | `/v1/inventories/{id}/export?format=…`        | xlsx / pdf / jsonld                                    |
| POST   | `/v1/transition/recalculate`                  | Run v5 + v6 on the same flights, return delta          |
| POST   | `/v1/transition/coefficients`                 | Per-cabin v6/v5 ratio + residual stderr                |
| GET    | `/v1/reference/{airports,aircraft,icec-versions}` | Search reference data                              |
| GET    | `/v1/templates/{csv,xlsx}`                    | Download upload templates                              |
| GET    | `/v1/cabin-mappings`                          | Per-agency override list                               |
| POST   | `/v1/cabin-mappings`                          | Upsert override (admin)                                |
| DELETE | `/v1/cabin-mappings/{id}`                     | Remove override (admin)                                |
| GET    | `/v1/admin/users`                             | List members                                           |
| POST   | `/v1/admin/users`                             | Create member (admin)                                  |
| GET    | `/v1/admin/api-keys`                          | List API keys (prefix only)                            |
| POST   | `/v1/admin/api-keys`                          | Issue new key (one-time-shown full key)                |
| DELETE | `/v1/admin/api-keys/{id}`                     | Revoke API key                                         |
| GET    | `/v1/admin/webhooks`                          | List webhooks                                          |
| POST   | `/v1/admin/webhooks`                          | Register webhook                                       |
| GET    | `/v1/admin/audit-log`                         | Paginated audit log                                    |

## Errors (RFC 7807)

```json
{
  "type": "https://icec.example/errors/unknown_airport",
  "title": "Unknown Airport",
  "status": 422,
  "detail": "Airport code not recognised: 'ZZZ'.",
  "code": "unknown_airport",
  "instance": "https://icec.example/v1/calc/route"
}
```

See `docs/methodology.md` for the full error catalogue.

## Rate limits

Defaults: 120 requests per minute per client IP. Exceeding the limit returns a 429 with a problem-details body and a `Retry-After` header.
