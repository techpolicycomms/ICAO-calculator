"""Per-agency cabin-mapping overrides."""
from __future__ import annotations

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import Principal, get_current_principal, get_db, require_role
from ..models import CabinMappingOverride


router = APIRouter(prefix="/v1/cabin-mappings", tags=["cabin-mappings"])


class OverrideOut(BaseModel):
    id: uuid.UUID
    raw_letter: str
    mapped_class: str
    note: str | None = None

    model_config = {"from_attributes": True}


class OverrideCreate(BaseModel):
    raw_letter: str = Field(min_length=1, max_length=2)
    mapped_class: Literal["Y", "W", "C", "F"]
    note: str | None = None


@router.get("", response_model=list[OverrideOut])
def list_overrides(
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[OverrideOut]:
    rows = db.execute(
        select(CabinMappingOverride).where(CabinMappingOverride.agency_id == p.agency_id)
    ).scalars().all()
    return [OverrideOut.model_validate(o) for o in rows]


@router.post("", response_model=OverrideOut, status_code=201)
def create_override(
    body: OverrideCreate,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
) -> OverrideOut:
    raw = body.raw_letter.strip().upper()
    existing = db.execute(
        select(CabinMappingOverride).where(
            CabinMappingOverride.agency_id == p.agency_id,
            CabinMappingOverride.raw_letter == raw,
        )
    ).scalar_one_or_none()
    if existing:
        existing.mapped_class = body.mapped_class
        existing.note = body.note
        db.commit()
        db.refresh(existing)
        return OverrideOut.model_validate(existing)
    obj = CabinMappingOverride(
        agency_id=p.agency_id, raw_letter=raw,
        mapped_class=body.mapped_class, note=body.note,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return OverrideOut.model_validate(obj)


@router.delete("/{override_id}", status_code=204)
def delete_override(
    override_id: uuid.UUID,
    p: Principal = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    obj = db.execute(
        select(CabinMappingOverride).where(
            CabinMappingOverride.id == override_id,
            CabinMappingOverride.agency_id == p.agency_id,
        )
    ).scalar_one_or_none()
    if not obj:
        raise HTTPException(404, "Override not found")
    db.delete(obj)
    db.commit()


def overrides_for_agency(db: Session, agency_id: uuid.UUID) -> dict[str, str]:
    rows = db.execute(
        select(CabinMappingOverride).where(CabinMappingOverride.agency_id == agency_id)
    ).scalars().all()
    return {o.raw_letter: o.mapped_class for o in rows}
