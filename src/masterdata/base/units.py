"""Master Data — measurement units (masterdata.md_units).

The unit dimension is persisted with the canonical
:class:`src.core.enums.UnitType` value space.
"""

from __future__ import annotations

from sqlalchemy import Boolean, Enum, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.enums import UnitType
from src.infrastructure.database.base import Base


class MeasurementUnit(Base):
    """Measurement unit reference data."""

    __tablename__ = "md_units"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name_fa: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    unit_type: Mapped[UnitType] = mapped_column(Enum(UnitType, name="unit_type_enum"), nullable=False)
    base_conversion_rate: Mapped[float] = mapped_column(Float, default=1.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


__all__ = ["MeasurementUnit"]
