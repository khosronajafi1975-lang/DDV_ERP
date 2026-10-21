# src/domains/shipment/models.py
"""
Legacy Domain Shipment Models - Compatibility Layer
Configured with extend_existing=True to prevent duplicate metadata registration
conflicts with src.modules.dg01_shipment_management.models.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from src.infrastructure.database.base import Base


class InquiryCase(Base):
    __tablename__ = "inquiry_cases"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    inquiry_number = Column(String(50), unique=True, nullable=False, index=True)
    customer_id = Column(Integer, nullable=True, index=True)
    customer_name = Column(String(200), nullable=True)
    status = Column(String(50), default="DRAFT", nullable=False, index=True)
    transport_mode = Column(String(50), nullable=True)
    cargo_type = Column(String(100), nullable=True)
    origin_country = Column(String(100), nullable=True)
    origin_city = Column(String(100), nullable=True)
    destination_country = Column(String(100), nullable=True)
    destination_city = Column(String(100), nullable=True)
    incoterm = Column(String(10), nullable=True)
    total_weight_kg = Column(Float, default=0.0)
    total_volume_cbm = Column(Float, default=0.0)
    target_price = Column(Numeric(18, 2), nullable=True)
    currency = Column(String(10), default="USD")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    cargo_dimensions = relationship(
        "InquiryCargoDimension",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )
    quote_lines = relationship(
        "InquiryQuoteLine",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )
    attachments = relationship(
        "InquiryAttachment",
        back_populates="inquiry_case",
        cascade="all, delete-orphan",
    )


class InquiryCargoDimension(Base):
    __tablename__ = "inquiry_cargo_dimensions"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    package_type = Column(String(50), nullable=True)
    quantity = Column(Integer, default=1, nullable=False)
    length_cm = Column(Float, default=0.0)
    width_cm = Column(Float, default=0.0)
    height_cm = Column(Float, default=0.0)
    gross_weight_kg = Column(Float, default=0.0)
    is_stackable = Column(Boolean, default=False)

    inquiry_case = relationship("InquiryCase", back_populates="cargo_dimensions")


class InquiryQuoteLine(Base):
    __tablename__ = "inquiry_quote_lines"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    service_type = Column(String(100), nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    buy_rate = Column(Numeric(18, 2), default=0.0)
    sell_rate = Column(Numeric(18, 2), default=0.0)
    carrier_agent = Column(String(200), nullable=True)
    validity_date = Column(DateTime, nullable=True)
    remarks = Column(Text, nullable=True)

    inquiry_case = relationship("InquiryCase", back_populates="quote_lines")


class InquiryAttachment(Base):
    __tablename__ = "inquiry_attachments"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    inquiry_case_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=True)
    file_size_kb = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    inquiry_case = relationship("InquiryCase", back_populates="attachments")
