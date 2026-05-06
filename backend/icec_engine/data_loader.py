"""Load reference CSVs into typed dataclasses.

Each ICEC version has its own folder under `data/`. The loader is
versioned so callers can recompute against any historical version
("recalculate baseline year with v6").
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .errors import RailStationNotSupportedError, UnknownAircraftError, UnknownAirportError
from .types import Aircraft, Airport, LoadFactor, Schedule


_HERE = Path(__file__).parent
_DATA_ROOT = _HERE / "data"

# Common rail station codes that masquerade as IATA airport codes in
# travel exports. Reject explicitly per ICAO guidance — never coerce.
RAIL_STATION_CODES: frozenset[str] = frozenset(
    {"XPG", "QKL", "ZWS", "ZDG", "ZYR", "XHQ", "XQT", "XER", "XDB", "XEW"}
)


@dataclass(frozen=True, slots=True)
class ReferenceData:
    version: str
    airports: dict[str, Airport]
    aircraft: dict[str, Aircraft]
    schedules: tuple[Schedule, ...]
    load_factors: dict[str, LoadFactor]

    def airport(self, iata: str) -> Airport:
        code = (iata or "").strip().upper()
        if code in RAIL_STATION_CODES:
            raise RailStationNotSupportedError(
                "Rail station codes are not supported. ICEC calculates aviation emissions only."
            )
        if code not in self.airports:
            raise UnknownAirportError(f"Airport code not recognised: {iata!r}.")
        return self.airports[code]

    def aircraft_by_code(self, iata: str) -> Aircraft:
        code = (iata or "").strip().upper()
        if code not in self.aircraft:
            raise UnknownAircraftError(f"Aircraft code not recognised: {iata!r}.")
        return self.aircraft[code]

    def schedules_for(self, origin: str, destination: str) -> tuple[Schedule, ...]:
        o = origin.strip().upper()
        d = destination.strip().upper()
        return tuple(s for s in self.schedules if s.origin == o and s.destination == d)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _load_airports(path: Path) -> dict[str, Airport]:
    return {
        row["iata"]: Airport(
            iata=row["iata"],
            name=row["name"],
            city=row["city"],
            country=row["country"],
            lat=float(row["lat"]),
            lon=float(row["lon"]),
        )
        for row in _read_csv(path)
    }


def _load_aircraft(path: Path) -> dict[str, Aircraft]:
    return {
        row["iata"]: Aircraft(
            iata=row["iata"],
            name=row["name"],
            seats_y=int(row["seats_y"]),
            seats_w=int(row["seats_w"]),
            seats_c=int(row["seats_c"]),
            seats_f=int(row["seats_f"]),
            fuel_a=float(row["fuel_a"]),
            fuel_b=float(row["fuel_b"]),
            fuel_c=float(row["fuel_c"]),
            max_range_km=float(row["max_range_km"]),
        )
        for row in _read_csv(path)
    }


def _load_schedules(path: Path) -> tuple[Schedule, ...]:
    return tuple(
        Schedule(
            origin=row["origin"],
            destination=row["destination"],
            aircraft_iata=row["aircraft_iata"],
            weekly_frequency=int(row["weekly_frequency"]),
        )
        for row in _read_csv(path)
    )


def _load_load_factors(path: Path) -> dict[str, LoadFactor]:
    return {
        row["region"]: LoadFactor(region=row["region"], factor=float(row["factor"]))
        for row in _read_csv(path)
    }


@lru_cache(maxsize=8)
def load_reference_data(version: str = "6.0") -> ReferenceData:
    """Load all CSVs for the given ICEC version (cached).

    Folder layout: backend/icec_engine/data/v<version>/{airports,aircraft,schedules,load_factors}.csv
    """
    folder = _DATA_ROOT / f"v{version}"
    if not folder.is_dir():
        raise FileNotFoundError(f"No reference data shipped for ICEC v{version} at {folder}")
    return ReferenceData(
        version=version,
        airports=_load_airports(folder / "airports.csv"),
        aircraft=_load_aircraft(folder / "aircraft.csv"),
        schedules=_load_schedules(folder / "schedules.csv"),
        load_factors=_load_load_factors(folder / "load_factors.csv"),
    )
