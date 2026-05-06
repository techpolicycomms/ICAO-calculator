from __future__ import annotations

import uuid

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from ._mixins import Timestamps, UUIDPK


class Flight(Base, UUIDPK, Timestamps):
    __tablename__ = "flights"

    inventory_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("inventories.id", ondelete="CASCADE"), index=True
    )
    row_number: Mapped[int] = mapped_column(Integer)
    origin: Mapped[str] = mapped_column(String(3))
    destination: Mapped[str] = mapped_column(String(3))
    raw_cabin: Mapped[str | None] = mapped_column(String(2), nullable=True)
    mapped_cabin: Mapped[str | None] = mapped_column(String(1), nullable=True)
    passengers: Mapped[int] = mapped_column(Integer, default=1)
    distance_km: Mapped[float | None] = mapped_column(Float, nullable=True)
    co2_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    co2_low_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    co2_high_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    icec_version: Mapped[str | None] = mapped_column(String(10), nullable=True)
    warnings: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    errors: Mapped[list | None] = mapped_column(JSONB, nullable=True)


class CharterFlight(Base, UUIDPK, Timestamps):
    __tablename__ = "charter_flights"

    inventory_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("inventories.id", ondelete="CASCADE"), index=True
    )
    mode: Mapped[str] = mapped_column(String(20))  # aircraft | passenger | fuel
    aircraft_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    origin: Mapped[str | None] = mapped_column(String(3), nullable=True)
    destination: Mapped[str | None] = mapped_column(String(3), nullable=True)
    load_factor: Mapped[float | None] = mapped_column(Float, nullable=True)
    fuel_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    fuel_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    co2_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[list | None] = mapped_column(JSONB, nullable=True)
