"""Four-cabin seat-area allocation (the v6 methodology change).

Each cabin gets fuel proportional to its share of the aircraft's
*weighted seat area*, where weights reflect the average floor area
occupied by a seat in that cabin. The v6 weights default to:

    Y (Economy)         1.0
    W (Premium Economy) 1.5
    C (Business)        4.0
    F (First)           5.0

These mirror the figures published in the ICAO Carbon Emissions
Calculator methodology (v6) introduction; CALIBRATION REQUIRED if the
licensed distribution updates them.
"""
from __future__ import annotations

from .errors import CabinUnavailableError
from .types import Aircraft, CabinAllocation, CabinClass


CABIN_WEIGHTS: dict[CabinClass, float] = {"Y": 1.0, "W": 1.5, "C": 4.0, "F": 5.0}


def cabin_share(aircraft: Aircraft) -> CabinAllocation:
    """Return the fraction of trip fuel attributed to each cabin.

    The four shares sum to 1.0 (within float epsilon). If a cabin has
    no seats configured on this aircraft, its share is 0.0.
    """
    seat_area = {
        "Y": aircraft.seats_y * CABIN_WEIGHTS["Y"],
        "W": aircraft.seats_w * CABIN_WEIGHTS["W"],
        "C": aircraft.seats_c * CABIN_WEIGHTS["C"],
        "F": aircraft.seats_f * CABIN_WEIGHTS["F"],
    }
    total = sum(seat_area.values())
    if total <= 0:
        raise CabinUnavailableError(f"Aircraft {aircraft.iata} has no seats configured.")
    return CabinAllocation(
        Y=seat_area["Y"] / total,
        W=seat_area["W"] / total,
        C=seat_area["C"] / total,
        F=seat_area["F"] / total,
    )


def fuel_per_pax_in_cabin(
    aircraft: Aircraft, total_trip_fuel_kg: float, cabin: CabinClass, load_factor: float
) -> float:
    """Per-passenger fuel for a passenger seated in `cabin`.

    Returns the cabin's allocated fuel divided by the *occupied* seats
    in that cabin (seats * load_factor, floored at 1).
    """
    if not 0.0 < load_factor <= 1.0:
        raise ValueError("load_factor must be in (0, 1]")
    seats_in_cabin = {"Y": aircraft.seats_y, "W": aircraft.seats_w, "C": aircraft.seats_c, "F": aircraft.seats_f}[cabin]
    if seats_in_cabin <= 0:
        raise CabinUnavailableError(
            f"Cabin {cabin} is not configured on aircraft {aircraft.iata}."
        )
    share = getattr(cabin_share(aircraft), cabin)
    occupied = max(1.0, seats_in_cabin * load_factor)
    return (total_trip_fuel_kg * share) / occupied
