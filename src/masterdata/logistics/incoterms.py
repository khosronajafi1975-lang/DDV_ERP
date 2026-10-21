"""Master Data — Incoterms entity.

Incoterms 2020 reference data for DDV ERP.  The table lives in the
``masterdata`` schema (``masterdata.md_incoterms``) and is created
exclusively by Alembic.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.enums import TransportModeCategory
from src.infrastructure.database.base import Base


class Incoterm(Base):
    """Incoterm reference data entity (Incoterms 2020)."""

    __tablename__ = "md_incoterms"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(4), default="2020", nullable=False)

    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_fa: Mapped[str] = mapped_column(String(128), nullable=False)

    transport_category: Mapped[TransportModeCategory] = mapped_column(
        Enum(TransportModeCategory, name="transport_mode_category_enum"),
        default=TransportModeCategory.ANY,
        nullable=False,
    )
    risk_transfer_point_en: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cost_transfer_point_en: Mapped[str | None] = mapped_column(String(255), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)

    def __repr__(self) -> str:
        return f"<Incoterm(code='{self.code}', version='{self.version}')>"


__all__ = ["Incoterm", "TransportModeCategory"]
