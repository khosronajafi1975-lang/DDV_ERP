"""
DDV_ERP Master Data - Geography Module
File: DDV_ERP/src/masterdata/geography/countries.py
Purpose: Country domain reference model complying with ISO 3166-1 standards.
"""

from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CountryModel(Base):
    """
    SQLAlchemy 2.0 model for storing ISO 3166-1 country master data.
    Pure reference data table with zero business or transactional logic.
    """
    __tablename__ = "md_countries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso_alpha2: Mapped[str] = mapped_column(String(2), unique=True, nullable=False, index=True)
    iso_alpha3: Mapped[str] = mapped_column(String(3), unique=True, nullable=False, index=True)
    iso_numeric: Mapped[str] = mapped_column(String(3), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_fa: Mapped[str] = mapped_column(String(100), nullable=False)
    dial_code: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    is_sanctioned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class CountrySchema(BaseModel):
    """Pydantic schema for Country data validation and serialization."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    iso_alpha2: str = Field(..., min_length=2, max_length=2, description="ISO 3166-1 Alpha-2 Code")
    iso_alpha3: str = Field(..., min_length=3, max_length=3, description="ISO 3166-1 Alpha-3 Code")
    iso_numeric: str = Field(..., min_length=3, max_length=3, description="ISO 3166-1 Numeric Code")
    name_en: str = Field(..., max_length=100)
    name_fa: str = Field(..., max_length=100)
    dial_code: Optional[str] = Field(None, max_length=10)
    is_sanctioned: bool = False
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
