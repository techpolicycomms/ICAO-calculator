"""Single airport-pair calculation orchestration.

Implements the v6 pipeline:

  1. Resolve airport pair -> distance + correction.
  2. Look up scheduled aircraft on that route (direct + one-stop fallback).
  3. For each aircraft type:
        - fuel_kg via fuel-burn formula
        - allocate to cabin via 4-cabin seat-area weighting
        - per-pax fuel -> per-pax CO2
  4. Compute weighted average across aircraft, weighted by frequency.
  5. Return scenario range (low/high), NOT a statistical interval.

Determinism: aircraft are sorted by IATA code before averaging so the
output is byte-identical for identical inputs.
"""
from __future__ import annotations

from dataclasses import dataclass

from .allocation import cabin_share
from .data_loader import ReferenceData, load_reference_data
from .distance import route_distance_km
from .errors import CabinUnavailableError, NoScheduleError
from .fuel import CO2_PER_KG_JET_FUEL, aircraft_trip_fuel_kg
from .types import Aircraft, CabinClass, Methodology, RouteResult


@dataclass(frozen=True, slots=True)
class _PerAircraft:
    aircraft: Aircraft
    weekly_freq: int
    fuel_per_pax_kg: float
    co2_per_pax_kg: float


def _per_pax_for_cabin(
    aircraft: Aircraft,
    distance_km: float,
    cabin: CabinClass,
    load_factor: float,
) -> float:
    seats_in_cabin = {"Y": aircraft.seats_y, "W": aircraft.seats_w, "C": aircraft.seats_c, "F": aircraft.seats_f}[cabin]
    if seats_in_cabin <= 0:
        return float("nan")
    share = getattr(cabin_share(aircraft), cabin)
    trip_fuel = aircraft_trip_fuel_kg(aircraft, distance_km)
    occupied = max(1.0, seats_in_cabin * load_factor)
    return (trip_fuel * share) / occupied


def compute_route_co2_v6(
    origin: str,
    destination: str,
    cabin: CabinClass,
    *,
    passengers: int = 1,
    load_factor: float | None = None,
    data: ReferenceData | None = None,
) -> RouteResult:
    """Per-passenger CO2 for `cabin`, multiplied by `passengers`.

    Result is deterministic given identical inputs and reference data.
    """
    data = data or load_reference_data()
    o = data.airport(origin)
    d = data.airport(destination)
    distance_km = route_distance_km(o.lat, o.lon, d.lat, d.lon)
    lf = load_factor if load_factor is not None else data.load_factors["GLOBAL"].factor

    schedules = data.schedules_for(o.iata, d.iata)
    warnings: list[str] = []
    if not schedules:
        # one-stop fallback: any pair of legs through a common hub
        hubs = _find_one_stop_hubs(data, o.iata, d.iata)
        if not hubs:
            raise NoScheduleError(
                "Unable to find direct flight or one-stop connection. Suggest a stopover."
            )
        warnings.append(f"No direct schedule; using one-stop estimate via {hubs[0]}.")
        # Approximate: emissions = leg1 + leg2 (deterministic, sorted)
        leg1 = compute_route_co2_v6(o.iata, hubs[0], cabin, passengers=1, load_factor=lf, data=data)
        leg2 = compute_route_co2_v6(hubs[0], d.iata, cabin, passengers=1, load_factor=lf, data=data)
        per_pax = leg1.co2_kg + leg2.co2_kg
        per_pax_low = leg1.co2_low_kg + leg2.co2_low_kg
        per_pax_high = leg1.co2_high_kg + leg2.co2_high_kg
        per_pax_fuel = leg1.fuel_kg_per_pax + leg2.fuel_kg_per_pax
        return RouteResult(
            origin=o.iata,
            destination=d.iata,
            distance_km=leg1.distance_km + leg2.distance_km,
            cabin=cabin,
            co2_kg=per_pax * passengers,
            co2_low_kg=per_pax_low * passengers,
            co2_high_kg=per_pax_high * passengers,
            fuel_kg_per_pax=per_pax_fuel,
            aircraft_breakdown=leg1.aircraft_breakdown + leg2.aircraft_breakdown,
            warnings=warnings + leg1.warnings + leg2.warnings,
        )

    per_aircraft: list[_PerAircraft] = []
    for s in sorted(schedules, key=lambda x: x.aircraft_iata):
        try:
            ac = data.aircraft_by_code(s.aircraft_iata)
        except Exception:
            warnings.append(f"Aircraft {s.aircraft_iata} not found in catalogue; skipped.")
            continue
        per_pax = _per_pax_for_cabin(ac, distance_km, cabin, lf)
        if per_pax != per_pax:  # NaN -> cabin unavailable
            warnings.append(
                f"Aircraft {ac.iata} has no {cabin}-class seats; falling back to economy for this aircraft."
            )
            per_pax = _per_pax_for_cabin(ac, distance_km, "Y", lf)
        per_aircraft.append(
            _PerAircraft(
                aircraft=ac,
                weekly_freq=s.weekly_frequency,
                fuel_per_pax_kg=per_pax,
                co2_per_pax_kg=per_pax * CO2_PER_KG_JET_FUEL,
            )
        )

    if not per_aircraft:
        raise CabinUnavailableError(
            f"No aircraft on this route can be evaluated for cabin {cabin}."
        )

    total_freq = sum(p.weekly_freq for p in per_aircraft)
    weighted_co2 = sum(p.co2_per_pax_kg * p.weekly_freq for p in per_aircraft) / total_freq
    weighted_fuel = sum(p.fuel_per_pax_kg * p.weekly_freq for p in per_aircraft) / total_freq
    co2s = [p.co2_per_pax_kg for p in per_aircraft]

    return RouteResult(
        origin=o.iata,
        destination=d.iata,
        distance_km=distance_km,
        cabin=cabin,
        co2_kg=weighted_co2 * passengers,
        co2_low_kg=min(co2s) * passengers,
        co2_high_kg=max(co2s) * passengers,
        fuel_kg_per_pax=weighted_fuel,
        aircraft_breakdown=[
            {
                "aircraft": p.aircraft.iata,
                "name": p.aircraft.name,
                "weekly_frequency": float(p.weekly_freq),
                "co2_per_pax_kg": p.co2_per_pax_kg,
            }
            for p in per_aircraft
        ],
        warnings=warnings,
        methodology=Methodology.V6_FOUR_CABIN,
        icec_version=data.version,
    )


def compute_route_co2_v5_two_cabin(
    origin: str,
    destination: str,
    cabin: CabinClass,
    *,
    passengers: int = 1,
    load_factor: float | None = None,
    data: ReferenceData | None = None,
) -> RouteResult:
    """Legacy 2-cabin allocation for the transition bridge.

    Y/W -> economy basket (weight 1.0); C/F -> premium basket (weight 2.0).
    Used only by `transition.py` to compute conversion factors against
    historical baselines.
    """
    data = data or load_reference_data()
    o = data.airport(origin)
    d = data.airport(destination)
    distance_km = route_distance_km(o.lat, o.lon, d.lat, d.lon)
    lf = load_factor if load_factor is not None else data.load_factors["GLOBAL"].factor

    schedules = data.schedules_for(o.iata, d.iata)
    if not schedules:
        raise NoScheduleError(
            "Unable to find direct flight or one-stop connection. Suggest a stopover."
        )

    is_premium = cabin in ("C", "F")
    per: list[tuple[float, int]] = []
    for s in sorted(schedules, key=lambda x: x.aircraft_iata):
        ac = data.aircraft_by_code(s.aircraft_iata)
        eco_seats = ac.seats_y + ac.seats_w
        prem_seats = ac.seats_c + ac.seats_f
        eco_area = eco_seats * 1.0
        prem_area = prem_seats * 2.0
        total_area = eco_area + prem_area
        if total_area <= 0:
            continue
        share = (prem_area / total_area) if is_premium else (eco_area / total_area)
        seats = prem_seats if is_premium else eco_seats
        if seats <= 0:
            continue
        trip_fuel = aircraft_trip_fuel_kg(ac, distance_km)
        per_pax = (trip_fuel * share) / max(1.0, seats * lf)
        per.append((per_pax * CO2_PER_KG_JET_FUEL, s.weekly_frequency))

    if not per:
        raise CabinUnavailableError(f"No aircraft on this route serves cabin {cabin}.")
    total_freq = sum(f for _, f in per)
    weighted = sum(c * f for c, f in per) / total_freq
    return RouteResult(
        origin=o.iata,
        destination=d.iata,
        distance_km=distance_km,
        cabin=cabin,
        co2_kg=weighted * passengers,
        co2_low_kg=min(c for c, _ in per) * passengers,
        co2_high_kg=max(c for c, _ in per) * passengers,
        fuel_kg_per_pax=weighted / CO2_PER_KG_JET_FUEL,
        aircraft_breakdown=[],
        warnings=[],
        methodology=Methodology.V5_TWO_CABIN,
        icec_version=data.version,
    )


def _find_one_stop_hubs(data: ReferenceData, origin: str, destination: str) -> list[str]:
    """Return airports X such that origin->X and X->destination both have schedules."""
    leg1 = {s.destination for s in data.schedules if s.origin == origin}
    leg2 = {s.origin for s in data.schedules if s.destination == destination}
    return sorted(leg1 & leg2)
