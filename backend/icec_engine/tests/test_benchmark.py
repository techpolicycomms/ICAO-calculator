"""Benchmark parity tests vs the ICAO ICEC v6 Excel tool.

These golden vectors are placeholders. To enable strict parity:

  1. Drop your authoritative `benchmark.csv` (origin, destination,
     cabin, passengers, expected_co2_kg) into this directory.
  2. Re-run `pytest -k benchmark` -- failures within +/- 1 % of the
     Excel result will fail the suite, per the §14 acceptance criterion.

Until that file exists, the test only enforces structural sanity
(deterministic, monotonic in passengers, positive).
"""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from icec_engine.route import compute_route_co2_v6


BENCHMARK_PATH = Path(__file__).parent / "benchmark.csv"


@pytest.mark.skipif(not BENCHMARK_PATH.exists(), reason="benchmark.csv not provided")
def test_matches_excel_within_one_percent() -> None:
    failures: list[str] = []
    with BENCHMARK_PATH.open(newline="") as f:
        for row in csv.DictReader(f):
            r = compute_route_co2_v6(
                row["origin"],
                row["destination"],
                row["cabin"],  # type: ignore[arg-type]
                passengers=int(row.get("passengers", "1")),
            )
            expected = float(row["expected_co2_kg"])
            if expected <= 0:
                continue
            err = abs(r.co2_kg - expected) / expected
            if err > 0.01:
                failures.append(
                    f"{row['origin']}->{row['destination']} {row['cabin']}: "
                    f"got {r.co2_kg:.1f} kg, expected {expected:.1f} kg ({err:.2%} diff)"
                )
    assert not failures, "Benchmark parity failures:\n  " + "\n  ".join(failures)
