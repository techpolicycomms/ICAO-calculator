from __future__ import annotations

from fastapi import APIRouter, Depends

from icec_engine import compute_route_co2_v6, load_reference_data
from icec_engine.errors import IcecError

from ..deps import Principal, get_current_principal
from ..schemas import (
    BatchCalcRequest,
    BatchCalcResponse,
    CharterAircraftRequest,
    CharterFuelRequest,
    CharterPassengerRequest,
    CharterResponse,
    RouteCalcRequest,
    RouteCalcResponse,
)
from ..schemas.calc import AircraftBreakdown, BatchCalcResultRow
from ..services.calc import compute_batch, compute_charter

router = APIRouter(prefix="/v1/calc", tags=["calc"])


@router.post("/route", response_model=RouteCalcResponse)
def calc_route(
    body: RouteCalcRequest,
    _: Principal = Depends(get_current_principal),
) -> RouteCalcResponse:
    data = load_reference_data(body.icec_version)
    r = compute_route_co2_v6(
        body.origin,
        body.destination,
        body.cabin,
        passengers=body.passengers,
        load_factor=body.load_factor,
        data=data,
    )
    return RouteCalcResponse(
        origin=r.origin,
        destination=r.destination,
        distance_km=r.distance_km,
        cabin=r.cabin,
        passengers=body.passengers,
        co2_kg=r.co2_kg,
        co2_low_kg=r.co2_low_kg,
        co2_high_kg=r.co2_high_kg,
        fuel_kg_per_pax=r.fuel_kg_per_pax,
        methodology=r.methodology.value,
        icec_version=r.icec_version,
        aircraft_breakdown=[AircraftBreakdown(**b) for b in r.aircraft_breakdown],
        warnings=r.warnings,
    )


@router.post("/batch", response_model=BatchCalcResponse)
def calc_batch(
    body: BatchCalcRequest,
    _: Principal = Depends(get_current_principal),
) -> BatchCalcResponse:
    if len(body.items) > 10_000:
        # Larger batches must use /v1/calc/jobs (async); see Phase 9.
        from fastapi import HTTPException

        raise HTTPException(413, "Batch too large; use the async jobs endpoint.")
    rows, total_co2, total_dist, errs = compute_batch(
        body.items, version=body.icec_version, load_factor=body.load_factor
    )
    return BatchCalcResponse(
        rows=[BatchCalcResultRow(**r) for r in rows],
        total_co2_kg=total_co2,
        total_distance_km=total_dist,
        flights_with_errors=errs,
    )


@router.post("/charter/aircraft", response_model=CharterResponse)
def charter_aircraft(
    body: CharterAircraftRequest,
    _: Principal = Depends(get_current_principal),
) -> CharterResponse:
    return CharterResponse(**compute_charter("aircraft", body.model_dump()))


@router.post("/charter/passenger", response_model=CharterResponse)
def charter_passenger(
    body: CharterPassengerRequest,
    _: Principal = Depends(get_current_principal),
) -> CharterResponse:
    return CharterResponse(**compute_charter("passenger", body.model_dump()))


@router.post("/charter/fuel", response_model=CharterResponse)
def charter_fuel(
    body: CharterFuelRequest,
    _: Principal = Depends(get_current_principal),
) -> CharterResponse:
    try:
        return CharterResponse(**compute_charter("fuel", body.model_dump()))
    except IcecError:
        raise


@router.get("/jobs/{job_id}")
def calc_job_status(job_id: str, _: Principal = Depends(get_current_principal)) -> dict:
    # Async job machinery (Celery) lands in Phase 9 hardening.
    from fastapi import HTTPException

    raise HTTPException(501, f"Async jobs are not yet implemented (job_id={job_id}).")
