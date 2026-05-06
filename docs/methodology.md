# ICEC v6 methodology (icec-web summary)

> **Unofficial summary.** For the canonical reference see the ICAO Carbon Emissions Calculator user guide. icec-web mirrors the v6 4-cabin methodology and additionally implements a transition bridge to the legacy 2-cabin baseline.

## Per-route calculation

```
              ┌────────────────────────────────────────────────────────────┐
              │ 1. Resolve airport pair                                     │
              │    GCD (haversine) + ICAO route-correction km               │
              └────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
              ┌────────────────────────────────────────────────────────────┐
              │ 2. Look up scheduled aircraft (direct + one-stop fallback) │
              └────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
              ┌────────────────────────────────────────────────────────────┐
              │ 3. Per aircraft:                                            │
              │      fuel_kg = a + b·d + c·d²                               │
              │      cabin share = seat_area / Σ seat_area                  │
              │           Y=1.0  W=1.5  C=4.0  F=5.0                        │
              │      per-pax fuel = fuel·share / (seats·load_factor)        │
              │      per-pax CO₂ = per-pax fuel × 3.16                      │
              └────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
              ┌────────────────────────────────────────────────────────────┐
              │ 4. Weighted average across aircraft (weight = freq)         │
              │    Scenario range = min..max across aircraft                │
              └────────────────────────────────────────────────────────────┘
```

## Cabin-letter mapping

Defaults — overridable per agency:

| Class               | Letters                                  |
| ------------------- | ---------------------------------------- |
| Y · Economy         | Y B M H K L Q T V X N S G U O            |
| W · Premium economy | W E P                                    |
| C · Business        | C J D I Z R                              |
| F · First           | F A                                      |

Letters not in the active mapping are reported as **unresolved** — never silently coerced.

## Charter / fuel-based flows

| Mode          | Inputs                              | Output            |
| ------------- | ----------------------------------- | ----------------- |
| `aircraft`    | aircraft IATA, origin, destination  | total flight CO₂  |
| `passenger`   | + load factor (default 0.7)         | per-pax CO₂       |
| `fuel`        | quantity, unit (kg/L/gal), fuel type | total CO₂         |

Fuel types: `jet_a1` (default), `jet_a`, `jp8`, `saf_blend` (30 % SAF).

## Error catalogue

| Code                  | Meaning                                                                                    |
| --------------------- | ------------------------------------------------------------------------------------------ |
| `unknown_airport`     | Airport code not recognised.                                                               |
| `rail_not_supported`  | Rail station codes are not supported. ICEC calculates aviation emissions only.             |
| `no_schedule`         | Unable to find direct flight or one-stop connection. Suggest a stopover.                   |
| `cabin_unavailable`   | Cabin not configured on aircraft (engine falls back to economy and emits a warning).       |
| `unknown_aircraft`    | Aircraft IATA code not recognised.                                                         |
| `invalid_fuel_input`  | Fuel mode received an invalid quantity / unit / type.                                      |
| `rate_limited`        | Too many requests; retry after the suggested delay.                                        |

All errors are returned as RFC 7807 problem-details (`application/problem+json`).

## Reproducibility

A computed result can be re-run from raw inputs + ICEC version + cabin mappings + timestamp:

- `engine` is deterministic (aircraft sorted by IATA before averaging; floats accumulated in a fixed order).
- Each inventory records the ICEC version it used; that version is immutable after compute.
- Per-row mapping decisions are persisted, so re-running the engine on the same row will produce byte-identical CO₂.
