# Benchmark vs ICAO ICEC v6 Excel

## Purpose

§14 of the project plan requires that `icec_engine` matches the official ICAO ICEC v6 Excel tool to within **±1 %** on a 100-route benchmark.

## How to enable

1. Open the ICEC v6 Excel tool, run your 100 reference routes, and copy the
   results into `backend/icec_engine/tests/benchmark.csv` with this header:

   ```csv
   origin,destination,cabin,passengers,expected_co2_kg
   JFK,LHR,Y,1,1234.5
   ```

2. Run:

   ```bash
   uv run pytest -k benchmark
   ```

3. Any route exceeding ±1 % drift is reported as a failure.

## Calibration knobs

If the benchmark fails, the deltas almost certainly trace to one of three
places — all isolated to single files so they can be retuned without
touching calculation logic:

| Discrepancy                                | File                                              | Fix                                              |
| ------------------------------------------ | ------------------------------------------------- | ------------------------------------------------ |
| Distance off by a constant kilometre count | `backend/icec_engine/distance.py`                 | Adjust `correction_km()` piecewise table         |
| Per-aircraft fuel burn off                 | `backend/icec_engine/data/v6.0/aircraft.csv`      | Replace `fuel_a/b/c` columns from licensed data  |
| Cabin allocation off                       | `backend/icec_engine/allocation.py:CABIN_WEIGHTS` | Adjust the four `Y/W/C/F` weights               |

Schedule frequency mismatches surface as a *scenario range* drift
(`co2_low_kg` / `co2_high_kg`), not a mean drift.

## Status

The committed seed data is synthetic but structurally faithful (real
airport coordinates, plausible fuel-burn coefficients). Drop in the licensed
ICAO distribution to lock down ±1 % parity.
