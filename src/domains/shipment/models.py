from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, Text, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from src.infrastructure.database.base import Base

def utc_now():
    return datetime.now(timezone.utc)

class Priority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class TransportMode(str, Enum):
    AIR = "air"
    SEA = "sea"
    ROAD = "road"
    RAIL = "rail"

class Incoterms(str, Enum):
    EXW = "EXW"
    FCA = "FCA"
    CPT = "CPT"
    CIP = "CIP"
    DAP = "DAP"
    DPU = "DPU"
    DDP = "DDP"
    FAS = "FAS"
    FOB = "FOB"
    CFR = "CFR"
    CIF = "CIF"

class InquiryCase(Base):
    __tablename__ = "inquiry_cases"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_no = Column(String(50), unique=True, nullable=False, index=True)
    customer_name = Column(String(255), nullable=False)
    status = Column(String(50), default="draft")
    priority = Column(String(50), default="normal")
    transport_mode = Column(String(50), default="air")
    incoterm = Column(String(20), nullable=True)
    origin_country = Column(String(100), nullable=True)
    origin_city = Column(String(100), nullable=True)
    destination_country = Column(String(100), nullable=True)
    destination_city = Column(String(100), nullable=True)
    gross_weight = Column(Float, default=0.0)
    cbm_total = Column(Float, default=0.0)
    volumetric_weight = Column(Float, default=0.0)
    chargeable_weight = Column(Float, default=0.0)
    quote_total = Column(Float, default=0.0)
    created_at = Column(DateTime, default=utc_now)

    dimensions = relationship("Dimension", back_populates="inquiry", cascade="all, delete-orphan")
    quote_lines = relationship("InquiryQuoteLine", back_populates="inquiry", cascade="all, delete-orphan")
    attachments = relationship("InquiryAttachment", back_populates="inquiry", cascade="all, delete-orphan")

    def __init__(self, **kwargs):
        if "inquiry_number" in kwargs and "inquiry_no" not in kwargs:
            kwargs["inquiry_no"] = kwargs.pop("inquiry_number")
        super().__init__(**kwargs)

class Dimension(Base):
    __tablename__ = "inquiry_cargo_dimensions"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=True)
    length_cm = Column(Float, nullable=False, default=0.0)
    width_cm = Column(Float, nullable=False, default=0.0)
    height_cm = Column(Float, nullable=False, default=0.0)
    qty = Column(Integer, nullable=False, default=1)
    weight_kg = Column(Float, nullable=True, default=0.0)
    cbm = Column(Float, nullable=True, default=0.0)

    inquiry = relationship("InquiryCase", back_populates="dimensions")

    def __init__(self, **kwargs):
        if "case_id" in kwargs:
            kwargs["inquiry_id"] = kwargs.pop("case_id")
        if "quantity" in kwargs and "qty" not in kwargs:
            kwargs["qty"] = kwargs.pop("quantity")
        super().__init__(**kwargs)

InquiryCargoDimension = Dimension
CargoItem = Dimension

class InquiryQuoteLine(Base):
    __tablename__ = "inquiry_quote_lines"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=True)
    charge_key = Column(String(100), nullable=False)
    charge_name_fa = Column(String(255), nullable=True)
    amount = Column(Float, nullable=False, default=0.0)
    currency = Column(String(10), default="USD")

    inquiry = relationship("InquiryCase", back_populates="quote_lines")

    def __init__(self, **kwargs):
        if "case_id" in kwargs:
            kwargs["inquiry_id"] = kwargs.pop("case_id")
        super().__init__(**kwargs)

class InquiryAttachment(Base):
    __tablename__ = "inquiry_attachments"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True, default=0)
    uploaded_at = Column(DateTime, default=utc_now)

    inquiry = relationship("InquiryCase", back_populates="attachments")

    def __init__(self, **kwargs):
        if "case_id" in kwargs:
            kwargs["inquiry_id"] = kwargs.pop("case_id")
        if "file_size_bytes" in kwargs and "file_size" not in kwargs:
            kwargs["file_size"] = kwargs.pop("file_size_bytes")
        super().__init__(**kwargs)
