from __future__ import annotations

from pydantic import BaseModel


class AirportRef(BaseModel):
    iata: str
    name: str
    city: str
    country: str
    lat: float
    lon: float


class AircraftRef(BaseModel):
    iata: str
    name: str
    seats_y: int
    seats_w: int
    seats_c: int
    seats_f: int
    max_range_km: float


class IcecVersionRef(BaseModel):
    version: str
    is_active: bool
    methodology_notes: str | None = None
