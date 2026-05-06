"""Idempotent demo bootstrap: create a 'Demo Agency' + admin user if absent.

Used in development so `docker compose up` lands on a usable system.
Production deployments leave ICEC_BOOTSTRAP_DEMO_AGENCY=0.
"""
from __future__ import annotations

import os

from sqlalchemy import select

from api.db import SessionLocal
from api.models import Agency, User
from api.security import hash_password


DEMO_EMAIL = os.getenv("ICEC_DEMO_EMAIL", "admin@demo.example")
DEMO_PASSWORD = os.getenv("ICEC_DEMO_PASSWORD", "demo-password-change-me")
DEMO_AGENCY = os.getenv("ICEC_DEMO_AGENCY", "Demo Agency")


def main() -> None:
    db = SessionLocal()
    try:
        agency = db.execute(select(Agency).where(Agency.name == DEMO_AGENCY)).scalar_one_or_none()
        if not agency:
            agency = Agency(name=DEMO_AGENCY, baseline_year=2019)
            db.add(agency)
            db.flush()
            print(f"[bootstrap] created agency {agency.name}")
        user = db.execute(select(User).where(User.email == DEMO_EMAIL)).scalar_one_or_none()
        if not user:
            user = User(
                agency_id=agency.id, email=DEMO_EMAIL, role="admin",
                password_hash=hash_password(DEMO_PASSWORD), is_active=True,
            )
            db.add(user)
            print(f"[bootstrap] created user {DEMO_EMAIL}")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
