from datetime import datetime
import enum
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Boolean,
    DateTime,
    Enum as SQLEnum,
    Text,
)
from sqlalchemy.orm import relationship

from src.infrastructure.database.base import Base, TimestampMixin


class Priority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TransportMode(str, enum.Enum):
    AIR = "air"
    SEA = "sea"
    ROAD = "road"
    RAIL = "rail"


class Incoterms(str, enum.Enum):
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


class InquiryCase(Base, TimestampMixin):
    __tablename__ = "inquiry_cases"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_no = Column(String(50), unique=True, index=True, nullable=False)
    file_no = Column(String(50), nullable=True)

    # اطلاعات مشتری
    customer_id = Column(String(50), nullable=True)
    customer_name = Column(String(200), nullable=True)

    # مسیر و وضعیت
    status = Column(String(30), default="draft", nullable=False)
    priority = Column(String(20), default="normal", nullable=False)
    transport_mode = Column(String(20), default="air", nullable=False)
    incoterm = Column(String(10), default="FOB", nullable=True)
    origin_country = Column(String(100), nullable=True)
    origin_city = Column(String(100), nullable=True)
    destination_country = Column(String(100), nullable=True)
    destination_city = Column(String(100), nullable=True)

    # کالاهای خطرناک (ADR / IMO)
    is_dangerous_goods = Column(Boolean, default=False)
    imo_class = Column(String(20), nullable=True)
    un_number = Column(String(20), nullable=True)
    package_group = Column(String(20), nullable=True)
    psn = Column(String(200), nullable=True)

    # چک‌لیست عملیات
    customs_clearance = Column(Boolean, default=False)
    insurance = Column(Boolean, default=False)
    local_charges = Column(Boolean, default=False)
    packaging_service = Column(Boolean, default=False)
    warehousing = Column(Boolean, default=False)

    # محاسبات وزنی و ابعادی سرجمع
    gross_weight_kg = Column(Float, default=0.0)
    volumetric_weight_kg = Column(Float, default=0.0)
    chargeable_weight_kg = Column(Float, default=0.0)
    total_cbm = Column(Float, default=0.0)

    # روابط (Relationships)
    dimensions = relationship(
        "Dimension", back_populates="inquiry", cascade="all, delete-orphan"
    )
    quote_lines = relationship(
        "InquiryQuoteLine", back_populates="inquiry", cascade="all, delete-orphan"
    )
    attachments = relationship(
        "InquiryAttachment", back_populates="inquiry", cascade="all, delete-orphan"
    )


class Dimension(Base, TimestampMixin):
    __tablename__ = "inquiry_cargo_dimensions"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False)

    package_type = Column(String(50), default="Carton")
    package_type_name_fa = Column(String(100), nullable=True)
    quantity = Column(Integer, default=1, nullable=False)
    length_cm = Column(Float, default=0.0, nullable=False)
    width_cm = Column(Float, default=0.0, nullable=False)
    height_cm = Column(Float, default=0.0, nullable=False)
    gross_weight_kg = Column(Float, default=0.0, nullable=False)
    cbm = Column(Float, default=0.0, nullable=False)

    inquiry = relationship("InquiryCase", back_populates="dimensions")


# الیاس برای سازگاری در صورت استفاده از نام دیگر
InquiryCargoDimension = Dimension
CargoItem = Dimension


class InquiryQuoteLine(Base, TimestampMixin):
    __tablename__ = "inquiry_quote_lines"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False)

    charge_key = Column(String(50), nullable=False)
    charge_name_fa = Column(String(100), nullable=False)
    amount = Column(Float, default=0.0, nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    is_active = Column(Boolean, default=True)

    inquiry = relationship("InquiryCase", back_populates="quote_lines")


class InquiryAttachment(Base, TimestampMixin):
    __tablename__ = "inquiry_attachments"

    id = Column(Integer, primary_key=True, index=True)
    inquiry_id = Column(Integer, ForeignKey("inquiry_cases.id", ondelete="CASCADE"), nullable=False)

    file_name = Column(String(255), nullable=False)
    file_path = Column(Text, nullable=True)
    file_type = Column(String(50), nullable=True)
    file_size_bytes = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    inquiry = relationship("InquiryCase", back_populates="attachments")

