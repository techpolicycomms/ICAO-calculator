"""Typed dataclasses shared across the engine.

The engine is intentionally split into small modules; these types are
the lingua franca between distance, fuel, allocation, and route.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal


CabinClass = Literal["Y", "W", "C", "F"]
CABIN_CLASSES: tuple[CabinClass, ...] = ("Y", "W", "C", "F")


class Methodology(str, Enum):
    V6_FOUR_CABIN = "v6.0"
    V5_TWO_CABIN = "v5.x-two-cabin"


@dataclass(frozen=True, slots=True)
class Airport:
    iata: str
    name: str
    city: str
    country: str
    lat: float
    lon: float


@dataclass(frozen=True, slots=True)
class Aircraft:
    iata: str
    name: str
    seats_y: int
    seats_w: int
    seats_c: int
    seats_f: int
    fuel_a: float
    fuel_b: float
    fuel_c: float
    max_range_km: float

    @property
    def total_seats(self) -> int:
        return self.seats_y + self.seats_w + self.seats_c + self.seats_f


@dataclass(frozen=True, slots=True)
class Schedule:
    origin: str
    destination: str
    aircraft_iata: str
    weekly_frequency: int


@dataclass(frozen=True, slots=True)
class LoadFactor:
    region: str
    factor: float


@dataclass(frozen=True, slots=True)
class CabinAllocation:
    Y: float
    W: float
    C: float
    F: float

    def total(self) -> float:
        return self.Y + self.W + self.C + self.F


@dataclass(slots=True)
class RouteResult:
    origin: str
    destination: str
    distance_km: float
    cabin: CabinClass
    co2_kg: float
    co2_low_kg: float
    co2_high_kg: float
    fuel_kg_per_pax: float
    aircraft_breakdown: list[dict[str, float | str]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    methodology: Methodology = Methodology.V6_FOUR_CABIN
    icec_version: str = "6.0"
