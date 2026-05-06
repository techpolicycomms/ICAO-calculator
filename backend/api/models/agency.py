from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from ._mixins import Timestamps, UUIDPK


class Agency(Base, UUIDPK, Timestamps):
    __tablename__ = "agencies"

    name: Mapped[str] = mapped_column(String(200), unique=True)
    un_entity_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    baseline_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    data_residency: Mapped[str] = mapped_column(String(2), default="EU")
    retention_years: Mapped[int] = mapped_column(Integer, default=10)
