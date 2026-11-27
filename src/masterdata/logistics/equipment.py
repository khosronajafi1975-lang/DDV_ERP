"""Master Data — equipment types (masterdata.md_equipment_*).

Categories and equipment types share :class:`src.masterdata.base.lookups.LookupBase`
(integer id, code, Persian/English name, activation, display order, audit).
EDI codes are a separate table because the same letter pair does not mean the
same thing as an equipment type code. Nothing here references a driver, a
cargo line, or a fleet vehicle.
"""

from __future__ import annotations

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base
from src.masterdata.base.lookups import LookupBase


class EquipmentCategory(LookupBase):
    """Equipment family such as van, reefer, or flatbed."""

    __tablename__ = "md_equipment_categories"
    __table_args__ = {"schema": "masterdata"}


class EquipmentType(LookupBase):
    """Base equipment code or a variant inside one category."""

    __tablename__ = "md_equipment_types"
    __table_args__ = {"schema": "masterdata"}

    category_code: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    item_type: Mapped[str] = mapped_column(String(8), nullable=False)  # base | sub


class EquipmentEdiCode(Base):
    """External EDI equipment code. Not an equipment-type code."""

    __tablename__ = "md_equipment_edi_codes"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(8), unique=True, index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


__all__ = ["EquipmentCategory", "EquipmentEdiCode", "EquipmentType"]

