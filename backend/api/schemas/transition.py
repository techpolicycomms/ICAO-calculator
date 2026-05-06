from __future__ import annotations

from pydantic import BaseModel, Field

from .calc import BatchCalcItem, CabinClass


class RecalculateRequest(BaseModel):
    flights: list[BatchCalcItem]
    icec_version: str = "6.0"


class CabinTotals(BaseModel):
    Y: float = 0.0
    W: float = 0.0
    C: float = 0.0
    F: float = 0.0


class RecalculateResponse(BaseModel):
    total_co2_v6_kg: float
    total_co2_v5_kg: float
    delta_kg: float
    delta_pct: float
    per_cabin_v6_kg: CabinTotals
    per_cabin_v5_kg: CabinTotals
    flights_evaluated: int
    flights_skipped: int


class ConversionCoefficientsRequest(BaseModel):
    sample: list[BatchCalcItem] = Field(min_length=1)


class ConversionCoefficientsResponse(BaseModel):
    per_cabin: dict[CabinClass, float]
    per_cabin_residual_pct: dict[CabinClass, float]
    sample_size: int
    note: str
