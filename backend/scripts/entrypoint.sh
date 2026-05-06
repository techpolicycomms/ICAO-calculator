#!/usr/bin/env bash
set -euo pipefail

echo "[entrypoint] running alembic upgrade head"
alembic upgrade head

if [[ "${ICEC_BOOTSTRAP_DEMO_AGENCY:-1}" == "1" ]]; then
  echo "[entrypoint] bootstrapping demo agency + admin if absent"
  python -m api.scripts.bootstrap_demo || true
fi

echo "[entrypoint] launching uvicorn"
exec uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
