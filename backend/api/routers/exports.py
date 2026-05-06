from __future__ import annotations

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import Principal, get_current_principal, get_db
from ..models import CharterFlight, Flight, Inventory
from ..services.exports import render_jsonld, render_pdf, render_xlsx


router = APIRouter(prefix="/v1/inventories", tags=["exports"])


@router.get("/{inventory_id}/export")
def export_inventory(
    inventory_id: uuid.UUID,
    format: Literal["xlsx", "pdf", "jsonld"] = Query("xlsx"),
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> Response:
    inv = db.execute(
        select(Inventory).where(Inventory.id == inventory_id, Inventory.agency_id == p.agency_id)
    ).scalar_one_or_none()
    if not inv:
        raise HTTPException(404, "Inventory not found")
    flights = db.execute(
        select(Flight).where(Flight.inventory_id == inv.id).order_by(Flight.row_number)
    ).scalars().all()
    charters = db.execute(
        select(CharterFlight).where(CharterFlight.inventory_id == inv.id)
    ).scalars().all()

    if format == "xlsx":
        body = render_xlsx(inv, list(flights), list(charters))
        return Response(
            content=body,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="icec-{inv.reporting_period}.xlsx"'},
        )
    if format == "pdf":
        body = render_pdf(inv, list(flights))
        return Response(
            content=body,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="icec-{inv.reporting_period}.pdf"'},
        )
    body = render_jsonld(inv, list(flights))
    return Response(
        content=body,
        media_type="application/ld+json",
        headers={"Content-Disposition": f'attachment; filename="icec-{inv.reporting_period}.jsonld"'},
    )
