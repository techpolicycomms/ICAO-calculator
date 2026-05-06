"""Auth dependencies + per-request agency context for RLS."""
from __future__ import annotations

import uuid
from collections.abc import Generator
from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from .db import SessionLocal
from .models import ApiKey, User
from .security import decode_access_token, hash_api_key


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True, slots=True)
class Principal:
    user_id: uuid.UUID | None
    agency_id: uuid.UUID
    role: str
    auth_method: str  # "jwt" | "api_key"


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _principal_from_jwt(token: str, db: Session) -> Principal:
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = db.execute(select(User).where(User.id == uuid.UUID(payload["sub"]))).scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not active")
    return Principal(
        user_id=user.id,
        agency_id=user.agency_id,
        role=user.role,
        auth_method="jwt",
    )


def _principal_from_api_key(header_value: str, db: Session) -> Principal:
    digest = hash_api_key(header_value)
    key = db.execute(select(ApiKey).where(ApiKey.hashed_key == digest)).scalar_one_or_none()
    if not key:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid API key")
    return Principal(
        user_id=None,
        agency_id=key.agency_id,
        role=key.scope,
        auth_method="api_key",
    )


def get_current_principal(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> Principal:
    if creds and creds.scheme.lower() == "bearer":
        principal = _principal_from_jwt(creds.credentials, db)
    elif x_api_key:
        principal = _principal_from_api_key(x_api_key, db)
    else:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing credentials")
    # RLS: bind agency_id to the session for downstream policies.
    db.execute(text("SET LOCAL app.current_agency = :a"), {"a": str(principal.agency_id)})
    return principal


def require_role(*roles: str):
    def checker(p: Principal = Depends(get_current_principal)) -> Principal:
        if p.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient role")
        return p

    return checker
