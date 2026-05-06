from __future__ import annotations

import pytest

from icec_engine.data_loader import load_reference_data
from icec_engine.errors import RailStationNotSupportedError, UnknownAirportError


def test_loads_v6_seed() -> None:
    data = load_reference_data("6.0")
    assert data.version == "6.0"
    assert "JFK" in data.airports
    assert "77W" in data.aircraft
    assert any(s.origin == "JFK" and s.destination == "LHR" for s in data.schedules)
    assert data.load_factors["GLOBAL"].factor > 0


def test_rail_codes_rejected() -> None:
    data = load_reference_data("6.0")
    with pytest.raises(RailStationNotSupportedError):
        data.airport("XPG")


def test_unknown_airport_friendly() -> None:
    data = load_reference_data("6.0")
    with pytest.raises(UnknownAirportError):
        data.airport("ZZZ")


def test_aircraft_codes_in_schedules_exist_in_catalogue() -> None:
    data = load_reference_data("6.0")
    missing = sorted(
        {s.aircraft_iata for s in data.schedules if s.aircraft_iata not in data.aircraft}
    )
    assert not missing, f"Schedules reference unknown aircraft: {missing}"


def test_airport_codes_in_schedules_exist() -> None:
    data = load_reference_data("6.0")
    missing = sorted(
        {s.origin for s in data.schedules if s.origin not in data.airports}
        | {s.destination for s in data.schedules if s.destination not in data.airports}
    )
    assert not missing, f"Schedules reference unknown airports: {missing}"
