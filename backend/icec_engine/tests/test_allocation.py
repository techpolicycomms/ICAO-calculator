from __future__ import annotations

import pytest

from icec_engine.allocation import CABIN_WEIGHTS, cabin_share, fuel_per_pax_in_cabin
from icec_engine.errors import CabinUnavailableError
from icec_engine.types import Aircraft


def _two_class_a320() -> Aircraft:
    return Aircraft(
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


def _four_class_77w() -> Aircraft:
    return Aircraft(
        iata="77W",
        name="B777-300ER",
        seats_y=340,
        seats_w=28,
        seats_c=52,
        seats_f=8,
        fuel_a=2500.0,
        fuel_b=6.7,
        fuel_c=6.5e-5,
        max_range_km=13649.0,
    )


def test_cabin_shares_sum_to_one() -> None:
    s = cabin_share(_four_class_77w())
    assert s.total() == pytest.approx(1.0, abs=1e-9)


def test_business_share_higher_than_seat_fraction() -> None:
    ac = _four_class_77w()
    s = cabin_share(ac)
    seat_fraction = ac.seats_c / ac.total_seats
    # Business weight is 4x economy -> share must exceed simple seat fraction.
    assert s.C > seat_fraction


def test_economy_only_allocates_full_cabins() -> None:
    s = cabin_share(_two_class_a320())
    assert s.W == 0.0
    assert s.F == 0.0
    assert s.Y > 0 and s.C > 0
    assert s.Y + s.C == pytest.approx(1.0, abs=1e-9)


def test_aircraft_with_no_seats_raises() -> None:
    with pytest.raises(CabinUnavailableError):
        cabin_share(
            Aircraft(
                iata="X",
                name="X",
                seats_y=0,
                seats_w=0,
                seats_c=0,
                seats_f=0,
                fuel_a=0,
                fuel_b=0,
                fuel_c=0,
                max_range_km=0,
            )
        )


def test_fuel_per_pax_in_cabin_premium_costs_more_than_economy() -> None:
    ac = _four_class_77w()
    trip_fuel = 50_000.0  # arbitrary
    y = fuel_per_pax_in_cabin(ac, trip_fuel, "Y", load_factor=0.82)
    c = fuel_per_pax_in_cabin(ac, trip_fuel, "C", load_factor=0.82)
    f = fuel_per_pax_in_cabin(ac, trip_fuel, "F", load_factor=0.82)
    assert c > y
    assert f > c


def test_fuel_per_pax_in_unconfigured_cabin_raises() -> None:
    ac = _two_class_a320()
    with pytest.raises(CabinUnavailableError):
        fuel_per_pax_in_cabin(ac, 10_000.0, "F", load_factor=0.82)


def test_cabin_weights_match_documented_v6_values() -> None:
    assert CABIN_WEIGHTS["Y"] == 1.0
    assert CABIN_WEIGHTS["W"] == 1.5
    assert CABIN_WEIGHTS["C"] == 4.0
    assert CABIN_WEIGHTS["F"] == 5.0
