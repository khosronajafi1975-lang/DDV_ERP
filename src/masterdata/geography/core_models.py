"""
Core geography models: Country, Location, Branch.
Integrated directly with Central Base metadata.
"""
from __future__ import annotations

import enum
import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text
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
    iso_code_2: Mapped[str] = mapped_column(
        String(2), unique=True, index=True, nullable=False
    )
    iso_code_3: Mapped[Optional[str]] = mapped_column(
        String(3), unique=True, index=True, nullable=True
    )
    name_fa: Mapped[str] = mapped_column(
        String(150), index=True, nullable=False
    )
    name_en: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True
    )
    phone_code: Mapped[Optional[str]] = mapped_column(
        String(10), nullable=True
    )

    locations: Mapped[list["Location"]] = relationship(
        "Location", back_populates="country"
    )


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
