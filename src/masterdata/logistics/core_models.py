"""Core logistics master-data models.

The single home of the ``HSCode`` entity (masterdata.hs_codes).
"""

from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class HSCode(Base):
    """Harmonised System commodity code (masterdata.hs_codes)."""

    __tablename__ = "hs_codes"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    description_en: Mapped[str] = mapped_column(String(500), nullable=False)
    description_fa: Mapped[str | None] = mapped_column(String(500), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("masterdata.hs_codes.id"), nullable=True, index=True
    )

    parent: Mapped[HSCode | None] = relationship("HSCode", remote_side=[id], back_populates="children")
    children: Mapped[list[HSCode]] = relationship("HSCode", back_populates="parent")


__all__ = ["HSCode"]
