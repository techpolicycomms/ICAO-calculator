"""Email + password and magic-link auth.

SAML/OIDC SSO is delegated to Supabase in production deployment.
For local-stack and CI use, this minimal endpoint covers focal-point
sign-in and admin issuance of accounts.
"""
from __future__ import annotations

import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import User
from ..schemas import LoginRequest, MagicLinkRequest, TokenResponse
from ..security import create_access_token, verify_password


router = APIRouter(prefix="/v1/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.execute(select(User).where(User.email == body.email)).scalar_one_or_none()
    if not user or not user.password_hash or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    if not user.is_active:
        raise HTTPException(403, "Account disabled")
    token, expires_in = create_access_token(
        subject=str(user.id), agency_id=str(user.agency_id), role=user.role
    )
    return TokenResponse(
        access_token=token, expires_in=expires_in, role=user.role,
        agency_id=str(user.agency_id),
    )


@router.post("/magic-link", status_code=202)
def magic_link(body: MagicLinkRequest, db: Session = Depends(get_db)) -> dict:
    # In production this fans out to Supabase; in local-stack we emit
    # a structured-log entry only (so dev can copy-paste the token).
    user = db.execute(select(User).where(User.email == body.email)).scalar_one_or_none()
    if not user:
        return {"status": "ok"}  # avoid email-enumeration
    nonce = secrets.token_urlsafe(16)
    return {"status": "ok", "dev_token": nonce}
