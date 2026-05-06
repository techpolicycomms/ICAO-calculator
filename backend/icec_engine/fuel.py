"""Aircraft fuel-burn and CO2 conversion.

ICEC's fuel-burn model per aircraft is a quadratic in route distance:

    fuel_kg(d_km) = a + b * d_km + c * d_km^2

The (a, b, c) coefficients are stored per aircraft in `aircraft.csv`.
Multiplying by the standard ICAO emission factor for jet fuel
(3.16 kg CO2 per kg jet A-1) yields total flight CO2.
"""
from __future__ import annotations

from .types import Aircraft


CO2_PER_KG_JET_FUEL: float = 3.16
"""kg CO2 emitted per kg of conventional jet fuel burned (ICAO standard)."""


def aircraft_trip_fuel_kg(aircraft: Aircraft, distance_km: float) -> float:
    """Total trip fuel for an aircraft over `distance_km`.

    Returns 0 for non-positive distance. Negative coefficients are
    permitted (some real-world fits include them); the result is
    clamped to a non-negative floor.
    """
    if distance_km <= 0:
        return 0.0
    burn = aircraft.fuel_a + aircraft.fuel_b * distance_km + aircraft.fuel_c * distance_km**2
    return max(burn, 0.0)


def aircraft_trip_co2_kg(aircraft: Aircraft, distance_km: float) -> float:
    return aircraft_trip_fuel_kg(aircraft, distance_km) * CO2_PER_KG_JET_FUEL


def fuel_kg_per_pax(aircraft: Aircraft, distance_km: float, load_factor: float) -> float:
    """Trip fuel allocated to one filled seat, before cabin weighting."""
    if not 0.0 < load_factor <= 1.0:
        raise ValueError("load_factor must be in (0, 1]")
    if aircraft.total_seats <= 0:
        raise ValueError("aircraft has no seats configured")
    occupied = max(1.0, aircraft.total_seats * load_factor)
    return aircraft_trip_fuel_kg(aircraft, distance_km) / occupied
