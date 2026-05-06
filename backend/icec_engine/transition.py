"""Baseline transition bridge: 2-cabin <-> 4-cabin reconciliation.

Two modes per the April 2026 ICAO call:

  recalculate    Re-run a historical inventory under v6 alongside the
                 user's chosen historical version; emit a per-year
                 delta report.
  coefficients   Compute per-cabin conversion factors (and residual
                 standard error) on a representative sample so the
                 user can apply them to past inventories.
"""
from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable

from .data_loader import ReferenceData, load_reference_data
from .route import compute_route_co2_v5_two_cabin, compute_route_co2_v6
from .types import CABIN_CLASSES, CabinClass


@dataclass(slots=True)
class FlightInput:
    origin: str
    destination: str
    cabin: CabinClass
    passengers: int = 1


@dataclass(slots=True)
class RecalculationReport:
    total_co2_v6_kg: float
    total_co2_v5_kg: float
    delta_kg: float
    delta_pct: float
    per_cabin_v6_kg: dict[CabinClass, float]
    per_cabin_v5_kg: dict[CabinClass, float]
    flights_evaluated: int
    flights_skipped: int


@dataclass(slots=True)
class TransitionCoefficients:
    per_cabin: dict[CabinClass, float]
    per_cabin_residual_pct: dict[CabinClass, float]
    sample_size: int
    note: str = (
        "Approximate factors. Apply with care — residual %% is the "
        "sample standard error of the v6/v5 ratio."
    )


def recalculate(
    flights: Iterable[FlightInput],
    *,
    data: ReferenceData | None = None,
) -> RecalculationReport:
    data = data or load_reference_data()
    total_v6 = total_v5 = 0.0
    per_cabin_v6: dict[CabinClass, float] = dict.fromkeys(CABIN_CLASSES, 0.0)
    per_cabin_v5: dict[CabinClass, float] = dict.fromkeys(CABIN_CLASSES, 0.0)
    evaluated = skipped = 0
    for f in flights:
        try:
            v6 = compute_route_co2_v6(f.origin, f.destination, f.cabin, passengers=f.passengers, data=data)
            v5 = compute_route_co2_v5_two_cabin(f.origin, f.destination, f.cabin, passengers=f.passengers, data=data)
        except Exception:
            skipped += 1
            continue
        evaluated += 1
        total_v6 += v6.co2_kg
        total_v5 += v5.co2_kg
        per_cabin_v6[f.cabin] += v6.co2_kg
        per_cabin_v5[f.cabin] += v5.co2_kg
    delta = total_v6 - total_v5
    pct = (delta / total_v5 * 100.0) if total_v5 > 0 else 0.0
    return RecalculationReport(
        total_co2_v6_kg=total_v6,
        total_co2_v5_kg=total_v5,
        delta_kg=delta,
        delta_pct=pct,
        per_cabin_v6_kg=per_cabin_v6,
        per_cabin_v5_kg=per_cabin_v5,
        flights_evaluated=evaluated,
        flights_skipped=skipped,
    )


def conversion_coefficients(
    sample: Iterable[FlightInput],
    *,
    data: ReferenceData | None = None,
) -> TransitionCoefficients:
    """Compute v6/v5 ratio per cabin from a sample.

    The standard error of the per-flight ratios (expressed as a
    percentage of the mean) is reported alongside, so the user can
    judge the residual approximation error.
    """
    data = data or load_reference_data()
    ratios: dict[CabinClass, list[float]] = defaultdict(list)
    for f in sample:
        try:
            v6 = compute_route_co2_v6(f.origin, f.destination, f.cabin, passengers=1, data=data)
            v5 = compute_route_co2_v5_two_cabin(f.origin, f.destination, f.cabin, passengers=1, data=data)
        except Exception:
            continue
        if v5.co2_kg > 0:
            ratios[f.cabin].append(v6.co2_kg / v5.co2_kg)
    per_cabin: dict[CabinClass, float] = {}
    residuals: dict[CabinClass, float] = {}
    n = 0
    for cabin in CABIN_CLASSES:
        rs = ratios.get(cabin, [])
        n += len(rs)
        if not rs:
            per_cabin[cabin] = 1.0
            residuals[cabin] = 0.0
            continue
        mean = sum(rs) / len(rs)
        per_cabin[cabin] = mean
        if len(rs) > 1:
            var = sum((r - mean) ** 2 for r in rs) / (len(rs) - 1)
            stderr = math.sqrt(var / len(rs))
            residuals[cabin] = (stderr / mean * 100.0) if mean else 0.0
        else:
            residuals[cabin] = 0.0
    return TransitionCoefficients(
        per_cabin=per_cabin,
        per_cabin_residual_pct=residuals,
        sample_size=n,
    )
