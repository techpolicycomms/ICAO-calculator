from __future__ import annotations

import pytest

from icec_engine.charter import charter_by_aircraft, charter_by_fuel, charter_by_passenger
from icec_engine.errors import InvalidFuelInputError


def test_by_aircraft_returns_positive_total_and_distance() -> None:
    r = charter_by_aircraft("333", "JFK", "LHR")
    assert r.total_co2_kg > 0
    assert r.total_fuel_kg > 0
    assert r.distance_km is not None and r.distance_km > 5500


def test_by_passenger_per_pax_less_than_total() -> None:
    r = charter_by_passenger("333", "JFK", "LHR", load_factor=0.7)
    assert r.per_pax_co2_kg is not None
    assert r.per_pax_co2_kg < r.total_co2_kg


def test_by_passenger_load_factor_validation() -> None:
    with pytest.raises(ValueError):
        charter_by_passenger("333", "JFK", "LHR", load_factor=0)
    with pytest.raises(ValueError):
        charter_by_passenger("333", "JFK", "LHR", load_factor=1.1)


def test_by_fuel_kg_direct() -> None:
    r = charter_by_fuel(1000, "kg", "jet_a1")
    assert r.total_fuel_kg == 1000
    assert r.total_co2_kg == pytest.approx(3160.0)


def test_by_fuel_litre_uses_density() -> None:
    kg_only = charter_by_fuel(1000, "kg", "jet_a1").total_co2_kg
    litres = charter_by_fuel(1000, "L", "jet_a1").total_co2_kg
    assert litres < kg_only  # 1000 L weighs less than 1000 kg


def test_by_fuel_gallon_unit() -> None:
    r = charter_by_fuel(1000, "gal", "jet_a1")
    assert r.total_fuel_kg == pytest.approx(1000 * 3.785411784 * 0.804, rel=1e-9)


def test_by_fuel_saf_blend_lower_factor() -> None:
    fossil = charter_by_fuel(1000, "kg", "jet_a1").total_co2_kg
    saf = charter_by_fuel(1000, "kg", "saf_blend").total_co2_kg
    assert saf < fossil


def test_by_fuel_invalid_quantity() -> None:
    with pytest.raises(InvalidFuelInputError):
        charter_by_fuel(0, "kg", "jet_a1")
