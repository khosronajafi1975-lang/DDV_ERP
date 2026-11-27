"""Shipment inquiry ORM models.

These tables are the operational storage of the logistics inquiry aggregate.
They are created exclusively by Alembic (``alembic/versions/``).

Field naming contract used by the whole shipment slice:

* ``inquiry_number`` -- the business number of an inquiry.
* ``cargo_dimensions`` -- relationship to :class:`InquiryCargoDimension`.
* ``quantity`` -- piece count of a cargo dimension row.
* ``service_type`` -- the charge key of a quote line.
"""

from __future__ import annotations
import uuid

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import InquiryStatus
from src.infrastructure.database.base import Base, GUID

# Imported for its side effect: the ``crm_customers`` table must be present in
# the shared metadata before the ``inquiry_cases.customer_id`` foreign key is
# resolved by SQLAlchemy.
from src.infrastructure.database.models import crm as _crm_models  # noqa: F401


class InquiryCase(Base):
    """A customer logistics inquiry (inquiry_cases)."""

    __tablename__ = "inquiry_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inquiry_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    customer_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="SET NULL"), index=True, nullable=True
    )
    customer_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    status: Mapped[InquiryStatus] = mapped_column(
        Enum(InquiryStatus, name="inquiry_status_enum"),
        default=InquiryStatus.DRAFT,
        nullable=False,
        index=True,
    )
    transport_mode: Mapped[str | None] = mapped_column(String(50), nullable=True)
    cargo_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    origin_country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    origin_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    destination_country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    destination_city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    incoterm: Mapped[str | None] = mapped_column(String(10), nullable=True)
    total_weight_kg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_volume_cbm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    volumetric_weight: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    chargeable_weight: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    quote_total: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    target_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False
    )

    cargo_dimensions: Mapped[list[InquiryCargoDimension]] = relationship(
        "InquiryCargoDimension",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )
    quote_lines: Mapped[list[InquiryQuoteLine]] = relationship(
        "InquiryQuoteLine",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )
    attachments: Mapped[list[InquiryAttachment]] = relationship(
        "InquiryAttachment",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )


class InquiryCargoDimension(Base):
    """A single cargo dimension line of an inquiry."""

    __tablename__ = "inquiry_cargo_dimensions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id: Mapped[int] = mapped_column(
        ForeignKey("inquiry_cases.id", ondelete="CASCADE"), index=True, nullable=False
    )
    package_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    length_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    width_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    height_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    gross_weight_kg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_stackable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    inquiry_case: Mapped[InquiryCase] = relationship("InquiryCase", back_populates="cargo_dimensions")


class InquiryQuoteLine(Base):
    """A single priced service line of an inquiry."""

    __tablename__ = "inquiry_quote_lines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id: Mapped[int] = mapped_column(
        ForeignKey("inquiry_cases.id", ondelete="CASCADE"), index=True, nullable=False
    )
    service_type: Mapped[str] = mapped_column(String(100), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    buy_rate: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0.0, nullable=False)
    sell_rate: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0.0, nullable=False)
    carrier_agent: Mapped[str | None] = mapped_column(String(200), nullable=True)
    validity_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)

    inquiry_case: Mapped[InquiryCase] = relationship("InquiryCase", back_populates="quote_lines")


class InquiryAttachment(Base):
    """A document attached to an inquiry."""

    __tablename__ = "inquiry_attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id: Mapped[int] = mapped_column(
        ForeignKey("inquiry_cases.id", ondelete="CASCADE"), index=True, nullable=False
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    file_size_kb: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)

    inquiry_case: Mapped[InquiryCase] = relationship("InquiryCase", back_populates="attachments")


__all__ = [
    "InquiryAttachment",
    "InquiryCargoDimension",
    "InquiryCase",
    "InquiryQuoteLine",
]
