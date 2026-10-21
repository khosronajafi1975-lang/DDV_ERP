"""Master Data - Incoterms Entity.

Incoterms 2020 reference data entity for DDV ERP.
Refactored in Task-001 to inherit from unified declarative Base.
"""

from datetime import datetime
from enum import Enum
from typing import Optional
from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class TransportModeCategory(str, Enum):
    ANY = "ANY"
    SEA_WATERWAY = "SEA_WATERWAY"


class Incoterm(Base):
    """Incoterm reference data entity (Incoterms 2020)."""

    __tablename__ = "md_incoterms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(4), default="2020", nullable=False)

    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_fa: Mapped[str] = mapped_column(String(128), nullable=False)

    transport_category: Mapped[str] = mapped_column(String(32), nullable=False)
    risk_transfer_point_en: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cost_transfer_point_en: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Incoterm(code='{self.code}', version='{self.version}')>"
