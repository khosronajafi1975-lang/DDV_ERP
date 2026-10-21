from pathlib import Path

core_models_content = """\
\"\"\"
Core geography models: Country, Location, Branch.
Integrated directly with Central Base metadata.

CANONICAL NOTE:
- This file is authoritative for geography masterdata mappings.
- Avoid duplicate SQLAlchemy class names across modules.
\"\"\"
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class LocationType(str, enum.Enum):
    COUNTRY = "COUNTRY"
    PROVINCE = "PROVINCE"
    CITY = "CITY"
    PORT = "PORT"
    AIRPORT = "AIRPORT"
    BORDER = "BORDER"
    CUSTOMS = "CUSTOMS"
    OTHER = "OTHER"


class Country(Base):
    __tablename__ = "countries"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    # Canonical ISO fields
    iso_code_2: Mapped[str] = mapped_column(
        String(2), unique=True, index=True, nullable=False
    )
    iso_code_3: Mapped[Optional[str]] = mapped_column(
        String(3), unique=True, index=True, nullable=True
    )
    iso_numeric: Mapped[Optional[str]] = mapped_column(
        String(3), nullable=True
    )

    # Names
    name_fa: Mapped[str] = mapped_column(
        String(150), index=True, nullable=False
    )
    name_en: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True
    )

    # Telecom / sanctions / activation
    phone_code: Mapped[Optional[str]] = mapped_column(
        String(10), nullable=True
    )
    is_sanctioned: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    # Audit timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    locations: Mapped[list["Location"]] = relationship(
        "Location", back_populates="country"
    )

    # Compatibility accessors
    @property
    def iso_alpha2(self) -> str:
        return self.iso_code_2

    @property
    def iso_alpha3(self) -> Optional[str]:
        return self.iso_code_3

    @property
    def dial_code(self) -> Optional[str]:
        return self.phone_code

    def __repr__(self) -> str:
        return f"<Country(id={self.id}, code='{self.iso_code_2}', name_fa='{self.name_fa}')>"


class Location(Base):
    __tablename__ = "locations"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    country_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.countries.id"),
        nullable=False,
        index=True,
    )
    parent_location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.locations.id"),
        nullable=True,
        index=True,
    )
    code: Mapped[str] = mapped_column(
        String(30), unique=True, index=True, nullable=False
    )
    name_fa: Mapped[str] = mapped_column(
        String(150), index=True, nullable=False
    )
    name_en: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True
    )
    location_type: Mapped[LocationType] = mapped_column(
        Enum(LocationType, name="location_type_enum"),
        nullable=False,
        index=True,
    )
    unlocode: Mapped[Optional[str]] = mapped_column(
        String(10), unique=True, index=True, nullable=True
    )
    latitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 6), nullable=True
    )
    longitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 6), nullable=True
    )

    country: Mapped["Country"] = relationship("Country", back_populates="locations")
    parent_location: Mapped[Optional["Location"]] = relationship(
        "Location",
        remote_side=[id],
        back_populates="children",
    )
    children: Mapped[list["Location"]] = relationship(
        "Location", back_populates="parent_location"
    )
    branches: Mapped[list["Branch"]] = relationship(
        "Branch", back_populates="location"
    )


class Branch(Base):
    __tablename__ = "branches"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    code: Mapped[str] = mapped_column(
        String(30), unique=True, index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(
        String(150), index=True, nullable=False
    )
    location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.locations.id"),
        nullable=True,
        index=True,
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(120), nullable=True
    )
    address: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    location: Mapped[Optional["Location"]] = relationship(
        "Location", back_populates="branches"
    )


__all__ = ["Country", "Location", "Branch", "LocationType"]
"""

countries_proxy_content = """\
\"\"\"
Master Data - Countries Module Proxy.

Path: src/masterdata/geography/countries.py

This module re-exports the canonical Country entity from core_models to prevent
SQLAlchemy metadata collisions while preserving import stability.
\"\"\"

from src.masterdata.geography.core_models import Country

__all__ = ["Country"]
"""

core_path = Path("src/masterdata/geography/core_models.py")
countries_path = Path("src/masterdata/geography/countries.py")

core_path.write_text(core_models_content, encoding="utf-8")
countries_path.write_text(countries_proxy_content, encoding="utf-8")
print("[SUCCESS] Files successfully unified and overwritten.")
