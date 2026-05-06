from __future__ import annotations

from icec_engine.transition import FlightInput, conversion_coefficients, recalculate


SAMPLE = [
    FlightInput("JFK", "LHR", "Y", passengers=1),
    FlightInput("JFK", "LHR", "C", passengers=1),
    FlightInput("LHR", "DXB", "Y", passengers=1),
    FlightInput("LHR", "DXB", "C", passengers=1),
    FlightInput("DXB", "SIN", "Y", passengers=1),
    FlightInput("FRA", "SIN", "C", passengers=1),
    FlightInput("CDG", "JFK", "Y", passengers=1),
]


def test_recalculate_returns_both_methodologies() -> None:
    r = recalculate(SAMPLE)
    assert r.flights_evaluated > 0
    assert r.total_co2_v5_kg > 0
    assert r.total_co2_v6_kg > 0


def test_recalculate_per_cabin_totals_sum_to_grand_total() -> None:
    r = recalculate(SAMPLE)
    assert sum(r.per_cabin_v6_kg.values()) == r.total_co2_v6_kg
    assert sum(r.per_cabin_v5_kg.values()) == r.total_co2_v5_kg


def test_conversion_coefficients_returns_per_cabin() -> None:
    c = conversion_coefficients(SAMPLE)
    assert set(c.per_cabin) == {"Y", "W", "C", "F"}
    # In our seed data v6 should raise C-class emissions vs the 2-cabin baseline.
    assert c.per_cabin["C"] >= 1.0
    # Y should drop or stay close (premium cabins absorb a bigger share).
    assert c.per_cabin["Y"] <= 1.05


def test_conversion_coefficients_residual_pct_non_negative() -> None:
    c = conversion_coefficients(SAMPLE)
    for v in c.per_cabin_residual_pct.values():
        assert v >= 0
