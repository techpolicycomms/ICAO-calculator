from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from ._mixins import Timestamps, UUIDPK


class CabinMappingOverride(Base, UUIDPK, Timestamps):
    __tablename__ = "cabin_mappings"
    __table_args__ = (UniqueConstraint("agency_id", "raw_letter", name="uq_cabin_agency_letter"),)

    agency_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("agencies.id", ondelete="CASCADE"), index=True
    )
    raw_letter: Mapped[str] = mapped_column(String(2))
    mapped_class: Mapped[str] = mapped_column(String(1))  # Y | W | C | F
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
