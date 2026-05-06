"""Per-inventory flights listing."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import Principal, get_current_principal, get_db
from ..models import Flight, Inventory


router = APIRouter(prefix="/v1/inventories", tags=["flights"])


@router.get("/{inventory_id}/flights")
def list_flights(
    inventory_id: uuid.UUID,
    limit: int = Query(500, ge=1, le=10_000),
    offset: int = Query(0, ge=0),
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> dict:
    inv = db.execute(
        select(Inventory).where(Inventory.id == inventory_id, Inventory.agency_id == p.agency_id)
    ).scalar_one_or_none()
    if not inv:
        raise HTTPException(404, "Inventory not found")
    rows = db.execute(
        select(Flight).where(Flight.inventory_id == inv.id).order_by(Flight.row_number)
        .limit(limit).offset(offset)
    ).scalars().all()
    return {
        "items": [
            {
                "row": f.row_number,
                "origin": f.origin,
                "destination": f.destination,
                "raw_cabin": f.raw_cabin,
                "mapped_cabin": f.mapped_cabin,
                "passengers": f.passengers,
                "distance_km": f.distance_km,
                "co2_kg": f.co2_kg,
                "warnings": f.warnings or [],
                "errors": f.errors or [],
            }
            for f in rows
        ],
        "limit": limit,
        "offset": offset,
    }
