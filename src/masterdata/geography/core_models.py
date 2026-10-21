"""Core geography master-data models: Country, Location and Branch.

This module is the single home of the geography master-data entities.  Every
table lives in the ``masterdata`` schema and is created exclusively by
Alembic (see ``alembic/versions/``).

The persisted value spaces are imported from :mod:`src.core.enums` so that a
single definition of every enum exists in the whole codebase.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import LocationType
from src.infrastructure.database.base import Base


class Country(Base):
    """ISO country reference data (masterdata.countries)."""

    __tablename__ = "countries"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Canonical ISO fields
    iso_code_2: Mapped[str] = mapped_column(String(2), unique=True, index=True, nullable=False)
    iso_code_3: Mapped[str | None] = mapped_column(String(3), unique=True, index=True, nullable=True)
    iso_numeric: Mapped[str | None] = mapped_column(String(3), nullable=True)

    # Names
    name_fa: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(150), nullable=True)

    # Telecom / sanctions / activation
    phone_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    is_sanctioned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Audit timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False
    )

    # Relationships
    locations: Mapped[list[Location]] = relationship("Location", back_populates="country")

    # Compatibility accessors
    @property
    def iso_alpha2(self) -> str:
        """Return the ISO 3166-1 alpha-2 code."""
        return self.iso_code_2

    @property
    def iso_alpha3(self) -> str | None:
        """Return the ISO 3166-1 alpha-3 code."""
        return self.iso_code_3

    @property
    def dial_code(self) -> str | None:
        """Return the international dialing prefix."""
        return self.phone_code

    def __repr__(self) -> str:
        return f"<Country(id={self.id}, code='{self.iso_code_2}', name_fa='{self.name_fa}')>"


class Location(Base):
    """Hierarchical geographical location (masterdata.locations)."""

    __tablename__ = "locations"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    country_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.countries.id"),
        nullable=False,
        index=True,
    )
    parent_location_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.locations.id"),
        nullable=True,
        index=True,
    )
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)
    name_fa: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(150), nullable=True)
    location_type: Mapped[LocationType] = mapped_column(
        Enum(LocationType, name="location_type_enum"),
        nullable=False,
        index=True,
    )
    unlocode: Mapped[str | None] = mapped_column(String(10), unique=True, index=True, nullable=True)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 6), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 6), nullable=True)

    country: Mapped[Country] = relationship("Country", back_populates="locations")
    parent_location: Mapped[Location | None] = relationship(
        "Location",
        remote_side=[id],
        back_populates="children",
    )
    children: Mapped[list[Location]] = relationship("Location", back_populates="parent_location")
    branches: Mapped[list[Branch]] = relationship("Branch", back_populates="location")


class Branch(Base):
    """Company branch attached to a location (masterdata.branches)."""

    __tablename__ = "branches"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    location_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("masterdata.locations.id"),
        nullable=True,
        index=True,
    )
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    location: Mapped[Location | None] = relationship("Location", back_populates="branches")


__all__ = ["Branch", "Country", "Location", "LocationType"]
