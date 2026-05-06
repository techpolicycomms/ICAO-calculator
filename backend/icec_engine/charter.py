"""Charter / user-defined flows.

Three modes — all expose the same `total_co2_kg` field so the API
layer can serialise them uniformly.

  by_aircraft   whole-flight CO2 for a specific aircraft + route
  by_passenger  per-passenger CO2 with a user-supplied load factor
  by_fuel       last-resort fuel-input mode (WFP humanitarian flights, etc.)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .data_loader import ReferenceData, load_reference_data
from .distance import route_distance_km
from .errors import InvalidFuelInputError
from .fuel import CO2_PER_KG_JET_FUEL, aircraft_trip_fuel_kg


FuelUnit = Literal["kg", "L", "gal"]
FuelType = Literal["jet_a1", "jet_a", "jp8", "saf_blend"]


# Density (kg per litre) at 15 deg C; "saf_blend" defaults to a 30%
# SAF / 70% Jet A-1 mix (CALIBRATION REQUIRED if you use a different ratio).
_DENSITY_KG_PER_L: dict[FuelType, float] = {
    "jet_a1": 0.804,
    "jet_a": 0.811,
    "jp8": 0.810,
    "saf_blend": 0.792,
}


# Lifecycle CO2 factor relative to fossil jet fuel. SAF blends count
# only the fossil portion towards Scope 1 emissions; Scope 3 reporting
# can override via `co2_factor_override`.
_CO2_FACTOR: dict[FuelType, float] = {
    "jet_a1": CO2_PER_KG_JET_FUEL,
    "jet_a": CO2_PER_KG_JET_FUEL,
    "jp8": CO2_PER_KG_JET_FUEL,
    "saf_blend": CO2_PER_KG_JET_FUEL * 0.70,
}

_GALLON_TO_LITRE: float = 3.785411784


@dataclass(slots=True)
class CharterResult:
    mode: Literal["aircraft", "passenger", "fuel"]
    total_co2_kg: float
    total_fuel_kg: float
    distance_km: float | None = None
    per_pax_co2_kg: float | None = None
    notes: list[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.notes is None:
            self.notes = []


def charter_by_aircraft(
    aircraft_iata: str,
    origin: str,
    destination: str,
    *,
    data: ReferenceData | None = None,
) -> CharterResult:
    data = data or load_reference_data()
    ac = data.aircraft_by_code(aircraft_iata)
    o = data.airport(origin)
    d = data.airport(destination)
    distance = route_distance_km(o.lat, o.lon, d.lat, d.lon)
    fuel = aircraft_trip_fuel_kg(ac, distance)
    return CharterResult(
        mode="aircraft",
        total_co2_kg=fuel * CO2_PER_KG_JET_FUEL,
        total_fuel_kg=fuel,
        distance_km=distance,
    )


def charter_by_passenger(
    aircraft_iata: str,
    origin: str,
    destination: str,
    *,
    load_factor: float = 0.70,
    data: ReferenceData | None = None,
) -> CharterResult:
    if not 0 < load_factor <= 1:
        raise ValueError("load_factor must be in (0, 1]")
    data = data or load_reference_data()
    ac = data.aircraft_by_code(aircraft_iata)
    o = data.airport(origin)
    d = data.airport(destination)
    distance = route_distance_km(o.lat, o.lon, d.lat, d.lon)
    fuel = aircraft_trip_fuel_kg(ac, distance)
    total_co2 = fuel * CO2_PER_KG_JET_FUEL
    occupied = max(1.0, ac.total_seats * load_factor)
    per_pax = total_co2 / occupied
    return CharterResult(
        mode="passenger",
        total_co2_kg=total_co2,
        total_fuel_kg=fuel,
        distance_km=distance,
        per_pax_co2_kg=per_pax,
    )


def charter_by_fuel(
    quantity: float,
    unit: FuelUnit,
    fuel_type: FuelType,
    *,
    density_kg_per_l: float | None = None,
    co2_factor_override: float | None = None,
) -> CharterResult:
    if quantity <= 0:
        raise InvalidFuelInputError("quantity must be positive")
    density = density_kg_per_l or _DENSITY_KG_PER_L[fuel_type]
    if unit == "kg":
        fuel_kg = quantity
    elif unit == "L":
        fuel_kg = quantity * density
    elif unit == "gal":
        fuel_kg = quantity * _GALLON_TO_LITRE * density
    else:
        raise InvalidFuelInputError(f"unsupported unit: {unit}")
    factor = co2_factor_override if co2_factor_override is not None else _CO2_FACTOR[fuel_type]
    return CharterResult(
        mode="fuel",
        total_co2_kg=fuel_kg * factor,
        total_fuel_kg=fuel_kg,
        notes=[f"density={density} kg/L", f"factor={factor}"],
    )
