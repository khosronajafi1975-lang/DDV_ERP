"""DG-01 Shipment Management — database models.

The module owns the operational shipment tables (``dg01_shipment_*``).  The
customer reference is **not** duplicated here: :class:`ShipmentCase` points
at the canonical CRM customer through a real foreign key
(``crm_customers.id``).

All tables are created exclusively by Alembic (``alembic/versions/``).
"""

from __future__ import annotations
import uuid

from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import ShipmentOperationType, ShipmentStatus
from src.infrastructure.database.base import Base, GUID

# Imported for its side effect: the ``crm_customers`` table must be part of
# the shared metadata before the ``dg01_shipment_cases.customer_id`` foreign
# key is resolved by SQLAlchemy.
from src.infrastructure.database.models import crm as _crm_models  # noqa: F401


class ShipmentCase(Base):
    """A shipment file (dg01_shipment_cases)."""

    __tablename__ = "dg01_shipment_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    inquiry_number: Mapped[str | None] = mapped_column(String(50), index=True)
    assigned_user: Mapped[str | None] = mapped_column(String(100))
    creation_date: Mapped[str | None] = mapped_column(String(50))

    # اطلاعات مشتری و قرارداد
    customer_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="SET NULL"), index=True, nullable=True
    )
    customer_name: Mapped[str | None] = mapped_column(String(200))
    cargo_owner: Mapped[str | None] = mapped_column(String(200))
    operation_type: Mapped[ShipmentOperationType | None] = mapped_column(
        Enum(ShipmentOperationType, name="shipment_operation_type_enum"), nullable=True
    )
    transport_mode: Mapped[str | None] = mapped_column(String(50))
    shipping_term: Mapped[str | None] = mapped_column(String(50))
    vehicle_type: Mapped[str | None] = mapped_column(String(100))
    incoterm: Mapped[str | None] = mapped_column(String(20))
    origin_destination: Mapped[str | None] = mapped_column(String(200))
    status: Mapped[ShipmentStatus] = mapped_column(
        Enum(ShipmentStatus, name="shipment_status_enum"),
        default=ShipmentStatus.DRAFT,
        nullable=False,
        index=True,
    )

    # اطلاعات فنی کالا
    commercial_name: Mapped[str | None] = mapped_column(String(150))
    goods_description_fa: Mapped[str | None] = mapped_column(String(255))
    goods_description_en: Mapped[str | None] = mapped_column(String(255))
    hs_code: Mapped[str | None] = mapped_column(String(50))
    approx_cbm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    package_type: Mapped[str | None] = mapped_column(String(50))
    imo_class: Mapped[str | None] = mapped_column(String(20))
    net_weight: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    unit_measure: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    invoice_value: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    requires_license: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # خدمات لجستیکی
    service_pickup: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_delivery: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_import_clearance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_export_clearance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_insurance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_inspection: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_labeling: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_branding: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_tir: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_carnet: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_dangerous: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_reefer: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_stackable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # کالای خطرناک (ADR)
    adr_imo_class: Mapped[str | None] = mapped_column(String(20))
    adr_packing_group: Mapped[str | None] = mapped_column(String(20))
    adr_technical_name: Mapped[str | None] = mapped_column(String(150))
    adr_un_number: Mapped[str | None] = mapped_column(String(20))
    adr_proper_shipping_name: Mapped[str | None] = mapped_column(String(150))
    adr_msds_file: Mapped[str | None] = mapped_column(String(255))

    # قیمت هدف مشتری
    target_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    target_currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    price_source_desc: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False
    )

    # ارتباط با جداول اقلام ابعاد و اسناد
    dimensions: Mapped[list[ShipmentDimensionItem]] = relationship(
        "ShipmentDimensionItem", back_populates="shipment", cascade="all, delete-orphan"
    )
    documents: Mapped[list[ShipmentDocumentItem]] = relationship(
        "ShipmentDocumentItem", back_populates="shipment", cascade="all, delete-orphan"
    )


class ShipmentDimensionItem(Base):
    """A cargo dimension line of a shipment case."""

    __tablename__ = "dg01_shipment_dimensions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    shipment_id: Mapped[int] = mapped_column(
        ForeignKey("dg01_shipment_cases.id", ondelete="CASCADE"), index=True, nullable=False
    )
    row_no: Mapped[int | None] = mapped_column(Integer)
    package_type: Mapped[str | None] = mapped_column(String(50))
    length_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    width_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    height_cm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_name: Mapped[str] = mapped_column(String(20), default="PCS", nullable=False)
    unit_cbm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_cbm: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    volumetric_weight_air: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    volumetric_weight_road: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    shipment: Mapped[ShipmentCase] = relationship("ShipmentCase", back_populates="dimensions")


class ShipmentDocumentItem(Base):
    """A document attached to a shipment case."""

    __tablename__ = "dg01_shipment_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    shipment_id: Mapped[int] = mapped_column(
        ForeignKey("dg01_shipment_cases.id", ondelete="CASCADE"), index=True, nullable=False
    )
    doc_title: Mapped[str | None] = mapped_column(String(150))
    file_name: Mapped[str | None] = mapped_column(String(200))
    file_size: Mapped[str | None] = mapped_column(String(50))
    upload_date: Mapped[str | None] = mapped_column(String(50))

    shipment: Mapped[ShipmentCase] = relationship("ShipmentCase", back_populates="documents")


__all__ = [
    "ShipmentCase",
    "ShipmentDimensionItem",
    "ShipmentDocumentItem",
]
