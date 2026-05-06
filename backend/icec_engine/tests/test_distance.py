from __future__ import annotations

import math

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from icec_engine.distance import correction_km, great_circle_km, route_distance_km


def test_zero_distance_for_same_point() -> None:
    assert great_circle_km(40.0, -73.0, 40.0, -73.0) == pytest.approx(0.0, abs=1e-6)


def test_jfk_to_lhr_within_tolerance() -> None:
    # JFK 40.6413, -73.7781  LHR 51.4700, -0.4543. Published GCD ~5550 km.
    d = great_circle_km(40.6413, -73.7781, 51.4700, -0.4543)
    assert 5500 < d < 5600


@given(
    st.floats(min_value=-89.5, max_value=89.5, allow_nan=False),
    st.floats(min_value=-179.5, max_value=179.5, allow_nan=False),
    st.floats(min_value=-89.5, max_value=89.5, allow_nan=False),
    st.floats(min_value=-179.5, max_value=179.5, allow_nan=False),
)
@settings(max_examples=200, deadline=None)
def test_distance_is_symmetric(lat1: float, lon1: float, lat2: float, lon2: float) -> None:
    a = great_circle_km(lat1, lon1, lat2, lon2)
    b = great_circle_km(lat2, lon2, lat1, lon1)
    assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)


@given(
    st.floats(min_value=-89.5, max_value=89.5, allow_nan=False),
    st.floats(min_value=-179.5, max_value=179.5, allow_nan=False),
    st.floats(min_value=-89.5, max_value=89.5, allow_nan=False),
    st.floats(min_value=-179.5, max_value=179.5, allow_nan=False),
)
@settings(max_examples=200, deadline=None)
def test_distance_is_non_negative_and_bounded(lat1: float, lon1: float, lat2: float, lon2: float) -> None:
    d = great_circle_km(lat1, lon1, lat2, lon2)
    assert d >= 0.0
    # Half the circumference (~20015 km) is the upper bound for any pair.
    assert d <= 20100.0


def test_correction_buckets_are_monotonic_step() -> None:
    assert correction_km(0) == 50
    assert correction_km(549) == 50
    assert correction_km(550) == 100
    assert correction_km(5499) == 100
    assert correction_km(5500) == 125


def test_correction_rejects_negative() -> None:
    with pytest.raises(ValueError):
        correction_km(-1)


def test_route_distance_includes_correction() -> None:
    pure = great_circle_km(40.6413, -73.7781, 51.4700, -0.4543)
    rd = route_distance_km(40.6413, -73.7781, 51.4700, -0.4543)
    assert rd == pure + correction_km(pure)
