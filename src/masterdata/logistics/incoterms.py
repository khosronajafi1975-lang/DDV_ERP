"""
DDV_ERP Master Data - Logistics Module
File: DDV_ERP/src/masterdata/logistics/incoterms.py
Purpose: Incoterms 2020 international trade rules reference model.
"""

from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, DateTime, Enum as SQLEnum, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TransportModeCategory(str, Enum):
    ANY = "ANY"
    SEA_WATERWAY = "SEA_WATERWAY"


class IncotermModel(Base):
    """
    SQLAlchemy 2.0 model for Incoterms (ICC 2020) reference data.
    """
    __tablename__ = "md_incoterms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, default=2020, nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_fa: Mapped[str] = mapped_column(String(100), nullable=False)
    transport_category: Mapped[TransportModeCategory] = mapped_column(
        SQLEnum(TransportModeCategory), nullable=False
    )
    risk_transfer_point_en: Mapped[str] = mapped_column(String(255), nullable=False)
    risk_transfer_point_fa: Mapped[str] = mapped_column(String(255), nullable=False)
    cost_transfer_point_en: Mapped[str] = mapped_column(String(255), nullable=False)
    cost_transfer_point_fa: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class IncotermSchema(BaseModel):
    """Pydantic schema for Incoterms serialization."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str = Field(..., min_length=3, max_length=3, description="3-letter Incoterm rule code")
    version: int = 2020
    name_en: str
    name_fa: str
    transport_category: TransportModeCategory
    risk_transfer_point_en: str
    risk_transfer_point_fa: str
    cost_transfer_point_en: str
    cost_transfer_point_fa: str
    is_active: bool = True
    created_at: datetime
