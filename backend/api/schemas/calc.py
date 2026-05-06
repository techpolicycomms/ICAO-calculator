from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


CabinClass = Literal["Y", "W", "C", "F"]


class RouteCalcRequest(BaseModel):
    origin: str = Field(min_length=3, max_length=3, description="3-letter IATA code")
    destination: str = Field(min_length=3, max_length=3)
    cabin: CabinClass
    passengers: int = Field(default=1, ge=1, le=10_000)
    load_factor: float | None = Field(default=None, gt=0, le=1)
    icec_version: str = "6.0"


class AircraftBreakdown(BaseModel):
    aircraft: str
    name: str
    weekly_frequency: float
    co2_per_pax_kg: float


class RouteCalcResponse(BaseModel):
    origin: str
    destination: str
    distance_km: float
    cabin: CabinClass
    passengers: int
    co2_kg: float
    co2_low_kg: float
    co2_high_kg: float
    fuel_kg_per_pax: float
    methodology: str
    icec_version: str
    aircraft_breakdown: list[AircraftBreakdown]
    warnings: list[str] = Field(default_factory=list)


class BatchCalcItem(BaseModel):
    row_id: str | int | None = None
    origin: str
    destination: str
    cabin: CabinClass
    passengers: int = 1


class BatchCalcRequest(BaseModel):
    items: list[BatchCalcItem]
    load_factor: float | None = None
    icec_version: str = "6.0"


class BatchCalcResultRow(BaseModel):
    row_id: str | int | None
    co2_kg: float | None = None
    distance_km: float | None = None
    cabin: CabinClass | None = None
    error_code: str | None = None
    error_message: str | None = None
    warnings: list[str] = Field(default_factory=list)


class BatchCalcResponse(BaseModel):
    rows: list[BatchCalcResultRow]
    total_co2_kg: float
    total_distance_km: float
    flights_with_errors: int


class CharterAircraftRequest(BaseModel):
    aircraft_iata: str
    origin: str
    destination: str


class CharterPassengerRequest(BaseModel):
    aircraft_iata: str
    origin: str
    destination: str
    load_factor: float = Field(default=0.70, gt=0, le=1)


class CharterFuelRequest(BaseModel):
    quantity: float = Field(gt=0)
    unit: Literal["kg", "L", "gal"]
    fuel_type: Literal["jet_a1", "jet_a", "jp8", "saf_blend"]
    density_kg_per_l: float | None = None
    co2_factor_override: float | None = None


class CharterResponse(BaseModel):
    mode: Literal["aircraft", "passenger", "fuel"]
    total_co2_kg: float
    total_fuel_kg: float
    distance_km: float | None = None
    per_pax_co2_kg: float | None = None
    notes: list[str] = Field(default_factory=list)
