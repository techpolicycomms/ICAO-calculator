"""Service layer that wraps icec_engine for the API and CSV pipeline."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Literal

from icec_engine import (
    charter_by_aircraft,
    charter_by_fuel,
    charter_by_passenger,
    compute_route_co2_v6,
    load_reference_data,
)
from icec_engine.errors import IcecError

from ..schemas.calc import BatchCalcItem


CharterMode = Literal["aircraft", "passenger", "fuel"]


def compute_batch(
    items: Sequence[BatchCalcItem],
    *,
    version: str = "6.0",
    load_factor: float | None = None,
) -> tuple[list[dict[str, Any]], float, float, int]:
    data = load_reference_data(version)
    rows: list[dict[str, Any]] = []
    total_co2 = total_dist = 0.0
    errs = 0
    for item in items:
        try:
            r = compute_route_co2_v6(
                item.origin, item.destination, item.cabin,
                passengers=item.passengers, load_factor=load_factor, data=data,
            )
            rows.append(
                {
                    "row_id": item.row_id,
                    "co2_kg": r.co2_kg,
                    "distance_km": r.distance_km,
                    "cabin": r.cabin,
                    "warnings": r.warnings,
                }
            )
            total_co2 += r.co2_kg
            total_dist += r.distance_km
        except IcecError as e:
            errs += 1
            rows.append(
                {
                    "row_id": item.row_id,
                    "error_code": e.code,
                    "error_message": e.message,
                }
            )
    return rows, total_co2, total_dist, errs


def compute_charter(mode: CharterMode, payload: dict[str, Any]) -> dict[str, Any]:
    if mode == "aircraft":
        r = charter_by_aircraft(payload["aircraft_iata"], payload["origin"], payload["destination"])
    elif mode == "passenger":
        r = charter_by_passenger(
            payload["aircraft_iata"], payload["origin"], payload["destination"],
            load_factor=payload.get("load_factor", 0.70),
        )
    else:
        r = charter_by_fuel(
            payload["quantity"], payload["unit"], payload["fuel_type"],
            density_kg_per_l=payload.get("density_kg_per_l"),
            co2_factor_override=payload.get("co2_factor_override"),
        )
    return {
        "mode": r.mode,
        "total_co2_kg": r.total_co2_kg,
        "total_fuel_kg": r.total_fuel_kg,
        "distance_km": r.distance_km,
        "per_pax_co2_kg": r.per_pax_co2_kg,
        "notes": r.notes,
    }
