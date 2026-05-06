from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from icec_engine.fuel import (
    CO2_PER_KG_JET_FUEL,
    aircraft_trip_co2_kg,
    aircraft_trip_fuel_kg,
    fuel_kg_per_pax,
)
from icec_engine.types import Aircraft


def _ac(**overrides: object) -> Aircraft:
    base = dict(
        iata="320",
        name="A320",
        seats_y=150,
        seats_w=0,
        seats_c=12,
        seats_f=0,
        fuel_a=850.0,
        fuel_b=2.5,
        fuel_c=5e-5,
        max_range_km=6100.0,
    )
    base.update(overrides)
    return Aircraft(**base)  # type: ignore[arg-type]


def test_zero_distance_yields_zero_fuel() -> None:
    assert aircraft_trip_fuel_kg(_ac(), 0) == 0.0
    assert aircraft_trip_fuel_kg(_ac(), -10) == 0.0


def test_co2_factor_applied() -> None:
    fuel = aircraft_trip_fuel_kg(_ac(), 1000)
    assert aircraft_trip_co2_kg(_ac(), 1000) == pytest.approx(fuel * CO2_PER_KG_JET_FUEL)


@given(st.floats(min_value=1, max_value=15000, allow_nan=False))
@settings(max_examples=100, deadline=None)
def test_fuel_is_strictly_increasing_in_distance(d: float) -> None:
    assert aircraft_trip_fuel_kg(_ac(), d + 1) > aircraft_trip_fuel_kg(_ac(), d)


def test_fuel_kg_per_pax_validates_load_factor() -> None:
    with pytest.raises(ValueError):
        fuel_kg_per_pax(_ac(), 1000, 0.0)
    with pytest.raises(ValueError):
        fuel_kg_per_pax(_ac(), 1000, 1.5)


def test_fuel_kg_per_pax_reasonable() -> None:
    # An A320 burning ~3.7 t fuel for a 1000 km trip with 162 seats
    # at 0.8 LF gives ~30 kg per pax. Sanity range only.
    per = fuel_kg_per_pax(_ac(), 1000, 0.8)
    assert 10 < per < 100
