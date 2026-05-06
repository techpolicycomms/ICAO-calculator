"""Admin endpoints: users, API keys, webhooks, audit log."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import Principal, get_current_principal, get_db, require_role
from ..models import ApiKey, AuditLog, User, Webhook
from ..security import generate_api_key, hash_password


router = APIRouter(prefix="/v1/admin", tags=["admin"])


# --- users -------------------------------------------------------------


class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    email: EmailStr
    role: str = "focal_point"
    password: str = Field(min_length=8)


@router.get("/users", response_model=list[UserOut])
def list_users(
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[UserOut]:
    rows = db.execute(select(User).where(User.agency_id == p.agency_id)).scalars().all()
    return [UserOut.model_validate(u) for u in rows]


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(
    body: UserCreate,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
) -> UserOut:
    if db.execute(select(User).where(User.email == body.email)).scalar_one_or_none():
        raise HTTPException(409, "Email already in use")
    user = User(
        agency_id=p.agency_id, email=body.email, role=body.role,
        password_hash=hash_password(body.password), is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    _audit(db, p, "user.create", "user", str(user.id), after={"email": body.email, "role": body.role})
    return UserOut.model_validate(user)


# --- api keys ----------------------------------------------------------


class ApiKeyOut(BaseModel):
    id: uuid.UUID
    name: str
    prefix: str
    scope: str

    model_config = {"from_attributes": True}


class ApiKeyCreate(BaseModel):
    name: str
    scope: str = "read"


@router.get("/api-keys", response_model=list[ApiKeyOut])
def list_api_keys(
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[ApiKeyOut]:
    rows = db.execute(select(ApiKey).where(ApiKey.agency_id == p.agency_id)).scalars().all()
    return [ApiKeyOut.model_validate(k) for k in rows]


@router.post("/api-keys", status_code=201)
def create_api_key(
    body: ApiKeyCreate,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
) -> dict:
    full, prefix, hashed = generate_api_key()
    key = ApiKey(
        agency_id=p.agency_id, name=body.name, scope=body.scope,
        prefix=prefix, hashed_key=hashed,
    )
    db.add(key)
    db.commit()
    db.refresh(key)
    _audit(db, p, "api_key.create", "api_key", str(key.id), after={"name": body.name, "scope": body.scope})
    return {"id": str(key.id), "api_key": full, "prefix": prefix}


@router.delete("/api-keys/{key_id}", status_code=204)
def revoke_api_key(
    key_id: uuid.UUID,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    obj = db.execute(
        select(ApiKey).where(ApiKey.id == key_id, ApiKey.agency_id == p.agency_id)
    ).scalar_one_or_none()
    if not obj:
        raise HTTPException(404, "Key not found")
    db.delete(obj)
    db.commit()
    _audit(db, p, "api_key.revoke", "api_key", str(key_id))


# --- webhooks ----------------------------------------------------------


class WebhookOut(BaseModel):
    id: uuid.UUID
    url: str
    events: list[str]
    active: bool

    model_config = {"from_attributes": True}


class WebhookCreate(BaseModel):
    url: str
    events: list[str] = Field(default_factory=lambda: ["inventory.computed"])


@router.get("/webhooks", response_model=list[WebhookOut])
def list_webhooks(
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[WebhookOut]:
    rows = db.execute(select(Webhook).where(Webhook.agency_id == p.agency_id)).scalars().all()
    return [WebhookOut.model_validate(h) for h in rows]


@router.post("/webhooks", response_model=WebhookOut, status_code=201)
def create_webhook(
    body: WebhookCreate,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
) -> WebhookOut:
    import secrets

    h = Webhook(
        agency_id=p.agency_id, url=body.url, events=body.events,
        secret=secrets.token_hex(32), active=True,
    )
    db.add(h)
    db.commit()
    db.refresh(h)
    _audit(db, p, "webhook.create", "webhook", str(h.id), after={"url": body.url, "events": body.events})
    return WebhookOut.model_validate(h)


# --- audit log ---------------------------------------------------------


@router.get("/audit-log")
def list_audit(
    limit: int = 200, offset: int = 0,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
) -> dict:
    rows = db.execute(
        select(AuditLog).where(AuditLog.agency_id == p.agency_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit).offset(offset)
    ).scalars().all()
    return {
        "items": [
            {
                "id": str(r.id),
                "action": r.action,
                "entity_type": r.entity_type,
                "entity_id": r.entity_id,
                "user_id": str(r.user_id) if r.user_id else None,
                "created_at": r.created_at.isoformat(),
                "before": r.before,
                "after": r.after,
            }
            for r in rows
        ],
        "limit": limit,
        "offset": offset,
    }


# --- helpers -----------------------------------------------------------


def _audit(
    db: Session, p: Principal, action: str, entity_type: str,
    entity_id: str | None = None,
    before: dict | None = None, after: dict | None = None,
) -> None:
    db.add(
        AuditLog(
            agency_id=p.agency_id, user_id=p.user_id, action=action,
            entity_type=entity_type, entity_id=entity_id, before=before, after=after,
        )
    )
    db.commit()
