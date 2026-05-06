from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from icec_engine import load_reference_data
from icec_engine.errors import IcecError

from ..deps import Principal, get_current_principal, get_db
from ..models import Flight, Inventory, InventoryVersion
from ..schemas import (
    InventoryComputeResponse,
    InventoryCreate,
    InventoryDetail,
    InventorySummary,
    InventoryUploadPreview,
    InventoryVersionCreate,
    MappingDiffItem,
)
from ..schemas.calc import BatchCalcItem
from ..services.calc import compute_batch
from ..services.csv_intake import build_mapping_diff, parse_csv_bytes


router = APIRouter(prefix="/v1/inventories", tags=["inventories"])


@router.get("", response_model=list[InventorySummary])
def list_inventories(
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[InventorySummary]:
    rows = db.execute(
        select(Inventory).where(Inventory.agency_id == p.agency_id).order_by(Inventory.created_at.desc())
    ).scalars().all()
    summaries: list[InventorySummary] = []
    for inv in rows:
        total = db.execute(
            select(func.coalesce(func.sum(Flight.co2_kg), 0.0), func.count(Flight.id)).where(
                Flight.inventory_id == inv.id
            )
        ).one()
        summaries.append(
            InventorySummary(
                id=inv.id,
                agency_id=inv.agency_id,
                reporting_period=inv.reporting_period,
                status=inv.status,  # type: ignore[arg-type]
                icec_version=inv.icec_version,
                created_at=inv.created_at,
                updated_at=inv.updated_at,
                total_co2_kg=float(total[0]),
                flights_count=int(total[1]),
            )
        )
    return summaries


@router.post("", response_model=InventoryDetail, status_code=201)
def create_inventory(
    body: InventoryCreate,
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> InventoryDetail:
    inv = Inventory(
        agency_id=p.agency_id,
        reporting_period=body.reporting_period,
        icec_version=body.icec_version,
        status="draft",
        created_by=p.user_id,
        note=body.note,
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return _to_detail(inv, db)


@router.get("/{inventory_id}", response_model=InventoryDetail)
def get_inventory(
    inventory_id: uuid.UUID,
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> InventoryDetail:
    inv = _load(inventory_id, p, db)
    return _to_detail(inv, db)


@router.post("/{inventory_id}/upload", response_model=InventoryUploadPreview)
async def upload_csv(
    inventory_id: uuid.UUID,
    file: UploadFile = File(...),
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> InventoryUploadPreview:
    _load(inventory_id, p, db)
    raw = await file.read()
    parsed = parse_csv_bytes(raw)
    diff = build_mapping_diff(parsed.rows)
    return InventoryUploadPreview(
        total_rows=len(parsed.rows),
        sample_rows=parsed.rows[:50],
        mapping_diff=[MappingDiffItem(**d) for d in diff],
        unresolved_count=sum(1 for d in diff if d["mapped"] is None),
        detected_delimiter=parsed.delimiter,
        detected_encoding=parsed.encoding,
    )


@router.post("/{inventory_id}/compute", response_model=InventoryComputeResponse)
async def compute_inventory(
    inventory_id: uuid.UUID,
    file: UploadFile = File(...),
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> InventoryComputeResponse:
    inv = _load(inventory_id, p, db)
    raw = await file.read()
    parsed = parse_csv_bytes(raw)
    items: list[BatchCalcItem] = []
    for i, row in enumerate(parsed.rows, start=2):
        try:
            items.append(
                BatchCalcItem(
                    row_id=i,
                    origin=(row.get("origin") or "").upper(),
                    destination=(row.get("destination") or "").upper(),
                    cabin=(row.get("cabin_class") or row.get("cabin") or "Y").upper()[:1],  # type: ignore[arg-type]
                    passengers=int(row.get("passengers") or 1),
                )
            )
        except Exception:
            continue
    rows, total_co2, total_dist, errs = compute_batch(items, version=inv.icec_version)
    # Persist results.
    db.query(Flight).filter(Flight.inventory_id == inv.id).delete()
    for it, r in zip(items, rows):
        f = Flight(
            inventory_id=inv.id,
            row_number=it.row_id if isinstance(it.row_id, int) else 0,
            origin=it.origin,
            destination=it.destination,
            raw_cabin=it.cabin,
            mapped_cabin=r.get("cabin"),
            passengers=it.passengers,
            distance_km=r.get("distance_km"),
            co2_kg=r.get("co2_kg"),
            warnings=r.get("warnings"),
            errors=[r["error_code"]] if r.get("error_code") else None,
            icec_version=inv.icec_version,
        )
        db.add(f)
    inv.status = "computed"
    inv.updated_at = datetime.now(timezone.utc)
    db.commit()
    return InventoryComputeResponse(
        inventory_id=inv.id,
        flights_computed=len(rows) - errs,
        flights_with_errors=errs,
        total_co2_kg=total_co2,
        total_distance_km=total_dist,
        methodology="v6.0",
        icec_version=inv.icec_version,
    )


@router.post("/{inventory_id}/version", response_model=InventoryDetail)
def snapshot_version(
    inventory_id: uuid.UUID,
    body: InventoryVersionCreate,
    p: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> InventoryDetail:
    inv = _load(inventory_id, p, db)
    flights = db.execute(select(Flight).where(Flight.inventory_id == inv.id)).scalars().all()
    snapshot = {
        "inventory": {
            "id": str(inv.id),
            "reporting_period": inv.reporting_period,
            "icec_version": inv.icec_version,
            "status": inv.status,
        },
        "flights": [
            {
                "row": f.row_number, "origin": f.origin, "dest": f.destination,
                "cabin": f.mapped_cabin, "pax": f.passengers, "co2": f.co2_kg,
            }
            for f in flights
        ],
    }
    n = (
        db.execute(
            select(func.coalesce(func.max(InventoryVersion.version_number), 0)).where(
                InventoryVersion.inventory_id == inv.id
            )
        ).scalar_one()
        + 1
    )
    db.add(
        InventoryVersion(
            inventory_id=inv.id, version_number=n, snapshot=snapshot,
            created_by=p.user_id, note=body.note,
        )
    )
    db.commit()
    return _to_detail(inv, db)


def _load(inventory_id: uuid.UUID, p: Principal, db: Session) -> Inventory:
    inv = db.execute(
        select(Inventory).where(Inventory.id == inventory_id, Inventory.agency_id == p.agency_id)
    ).scalar_one_or_none()
    if not inv:
        raise HTTPException(404, "Inventory not found")
    return inv


def _to_detail(inv: Inventory, db: Session) -> InventoryDetail:
    total = db.execute(
        select(func.coalesce(func.sum(Flight.co2_kg), 0.0), func.count(Flight.id)).where(
            Flight.inventory_id == inv.id
        )
    ).one()
    return InventoryDetail(
        id=inv.id,
        agency_id=inv.agency_id,
        reporting_period=inv.reporting_period,
        status=inv.status,  # type: ignore[arg-type]
        icec_version=inv.icec_version,
        created_at=inv.created_at,
        updated_at=inv.updated_at,
        note=inv.note,
        total_co2_kg=float(total[0]),
        flights_count=int(total[1]),
    )


# Pre-load engine reference data so first calc doesn't pay the I/O cost.
_ = load_reference_data
