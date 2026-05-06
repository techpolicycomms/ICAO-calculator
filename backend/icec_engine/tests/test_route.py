from __future__ import annotations

import pytest

from icec_engine.errors import (
    NoScheduleError,
    RailStationNotSupportedError,
    UnknownAirportError,
)
from icec_engine.route import compute_route_co2_v6


def test_jfk_lhr_economy_returns_positive() -> None:
    r = compute_route_co2_v6("JFK", "LHR", "Y")
    assert r.co2_kg > 0
    assert r.co2_low_kg <= r.co2_kg <= r.co2_high_kg
    assert r.distance_km > 5500


def test_business_higher_than_economy_same_route() -> None:
    y = compute_route_co2_v6("JFK", "LHR", "Y")
    c = compute_route_co2_v6("JFK", "LHR", "C")
    assert c.co2_kg > y.co2_kg


def test_first_class_falls_back_with_warning_when_unconfigured() -> None:
    # On JFK->LHR most aircraft have no F seats, so the engine must
    # fall back to economy for those aircraft and emit a warning.
    f = compute_route_co2_v6("JFK", "LHR", "F")
    assert f.co2_kg > 0
    assert any("falling back to economy" in w for w in f.warnings)


def test_first_higher_than_business_when_all_aircraft_serve_first() -> None:
    # On routes flown predominantly by 388 / 77W (which configure F),
    # the F-class result should exceed business.
    c = compute_route_co2_v6("DXB", "SYD", "C")
    f = compute_route_co2_v6("DXB", "SYD", "F")
    assert f.co2_kg >= c.co2_kg


def test_passengers_scale_linearly() -> None:
    one = compute_route_co2_v6("JFK", "LHR", "Y", passengers=1)
    five = compute_route_co2_v6("JFK", "LHR", "Y", passengers=5)
    assert five.co2_kg == pytest.approx(one.co2_kg * 5, rel=1e-12)


def test_unknown_airport_raises_friendly_error() -> None:
    with pytest.raises(UnknownAirportError, match="not recognised"):
        compute_route_co2_v6("ZZZ", "LHR", "Y")


def test_rail_station_code_explicitly_rejected() -> None:
    with pytest.raises(RailStationNotSupportedError, match="aviation"):
        compute_route_co2_v6("XPG", "LHR", "Y")


def test_unscheduled_route_attempts_one_stop_or_raises() -> None:
    # CPT and IST have no direct in our seed data; should attempt one-stop fallback.
    try:
        r = compute_route_co2_v6("CPT", "IST", "Y")
        assert "one-stop" in " ".join(r.warnings).lower()
        assert r.co2_kg > 0
    except NoScheduleError:
        pass


def test_determinism_same_inputs_same_outputs() -> None:
    a = compute_route_co2_v6("LHR", "DXB", "C")
    b = compute_route_co2_v6("LHR", "DXB", "C")
    assert a.co2_kg == b.co2_kg
    assert a.distance_km == b.distance_km


def test_methodology_badge_set() -> None:
    r = compute_route_co2_v6("JFK", "LHR", "Y")
    assert r.methodology.value == "v6.0"
    assert r.icec_version == "6.0"
