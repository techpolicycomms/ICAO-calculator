from __future__ import annotations

from fastapi import APIRouter, Query

from icec_engine import load_reference_data

from ..schemas import AircraftRef, AirportRef, IcecVersionRef


router = APIRouter(prefix="/v1/reference", tags=["reference"])


@router.get("/airports", response_model=list[AirportRef])
def list_airports(
    q: str = Query("", description="IATA prefix or city substring (case-insensitive)"),
    limit: int = Query(50, ge=1, le=500),
    icec_version: str = "6.0",
) -> list[AirportRef]:
    data = load_reference_data(icec_version)
    needle = q.strip().lower()
    rows: list[AirportRef] = []
    for ap in data.airports.values():
        if not needle or needle in ap.iata.lower() or needle in ap.city.lower() or needle in ap.country.lower() or needle in ap.name.lower():
            rows.append(
                AirportRef(
                    iata=ap.iata, name=ap.name, city=ap.city, country=ap.country,
                    lat=ap.lat, lon=ap.lon,
                )
            )
        if len(rows) >= limit:
            break
    return rows


@router.get("/aircraft", response_model=list[AircraftRef])
def list_aircraft(
    q: str = Query("", description="IATA prefix or name substring"),
    limit: int = Query(50, ge=1, le=500),
    icec_version: str = "6.0",
) -> list[AircraftRef]:
    data = load_reference_data(icec_version)
    needle = q.strip().lower()
    out: list[AircraftRef] = []
    for ac in data.aircraft.values():
        if not needle or needle in ac.iata.lower() or needle in ac.name.lower():
            out.append(
                AircraftRef(
                    iata=ac.iata, name=ac.name,
                    seats_y=ac.seats_y, seats_w=ac.seats_w,
                    seats_c=ac.seats_c, seats_f=ac.seats_f,
                    max_range_km=ac.max_range_km,
                )
            )
        if len(out) >= limit:
            break
    return out


@router.get("/icec-versions", response_model=list[IcecVersionRef])
def list_versions() -> list[IcecVersionRef]:
    return [
        IcecVersionRef(
            version="6.0",
            is_active=True,
            methodology_notes="Four-cabin seat-area allocation (Y=1.0, W=1.5, C=4.0, F=5.0).",
        )
    ]
