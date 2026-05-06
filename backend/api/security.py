"""JWT issuance + verification + password and API-key hashing."""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import get_settings


_settings = get_settings()
_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return _pwd.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd.verify(plain, hashed)


def create_access_token(*, subject: str, agency_id: str, role: str) -> tuple[str, int]:
    """Returns (token, expires_in_seconds)."""
    expires_delta = timedelta(minutes=_settings.jwt_expiry_minutes)
    exp = datetime.now(timezone.utc) + expires_delta
    payload: dict[str, Any] = {
        "sub": subject,
        "agency_id": agency_id,
        "role": role,
        "exp": exp,
        "iss": "icec-web",
    }
    token = jwt.encode(payload, _settings.secret_key, algorithm=_settings.jwt_algorithm)
    return token, int(expires_delta.total_seconds())


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, _settings.secret_key, algorithms=[_settings.jwt_algorithm])
    except JWTError as exc:
        raise ValueError("invalid_token") from exc


def generate_api_key() -> tuple[str, str, str]:
    """Returns (full_key, prefix, hashed_key).

    `full_key` is shown to the user once; we store only `hashed_key`.
    """
    raw = secrets.token_urlsafe(32)
    full = f"icec_{raw}"
    prefix = full[:12]
    hashed = hashlib.sha256(full.encode()).hexdigest()
    return full, prefix, hashed


def hash_api_key(full_key: str) -> str:
    return hashlib.sha256(full_key.encode()).hexdigest()
