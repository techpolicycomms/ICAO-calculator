# ICEC v6.0 reference data

This directory holds the reference CSVs that the calculation engine reads:

- `airports.csv` — IATA airport directory used for great-circle distance and country lookup.
- `aircraft.csv` — Aircraft type catalogue (IATA codes, seat configurations, fuel-burn coefficients).
- `schedules.csv` — Scheduled-flight extract used to weight aircraft assignments per route.
- `load_factors.csv` — Default per-route or per-region passenger load factors.

These files are **not** committed to the repository because the ICAO ICEC distribution
that ships with v6.0 is licence-restricted. After accepting the ICEC licence terms,
drop your copies into this directory before running Phase 1 calculations or the
Alembic seed migration.

A future Phase 1 milestone will document the column schema each file must conform to.
Until then, expect calculation endpoints to return `501 Not Implemented`.
