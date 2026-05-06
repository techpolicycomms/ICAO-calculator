from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from .calc import CabinClass


class InventoryCreate(BaseModel):
    reporting_period: str
    icec_version: str = "6.0"
    note: str | None = None


class InventorySummary(BaseModel):
    id: UUID
    agency_id: UUID
    reporting_period: str
    status: Literal["draft", "computed", "finalised", "archived"]
    icec_version: str
    created_at: datetime
    updated_at: datetime
    total_co2_kg: float | None = None
    flights_count: int | None = None


class InventoryDetail(InventorySummary):
    note: str | None = None


class MappingDiffItem(BaseModel):
    row_number: int
    raw: str
    mapped: CabinClass | None
    source: Literal["default", "override", "unresolved"]
    note: str | None = None


class InventoryUploadPreview(BaseModel):
    total_rows: int
    sample_rows: list[dict]
    mapping_diff: list[MappingDiffItem]
    unresolved_count: int
    detected_delimiter: str
    detected_encoding: str


class InventoryComputeResponse(BaseModel):
    inventory_id: UUID
    flights_computed: int
    flights_with_errors: int
    total_co2_kg: float
    total_distance_km: float
    methodology: str
    icec_version: str


class InventoryVersionCreate(BaseModel):
    note: str | None = Field(default=None, max_length=2000)
