from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import AuditMixin, Base


class CustomerType(str, enum.Enum):
    LEGAL = "LEGAL"            # حقوقی (شرکت)
    INDIVIDUAL = "INDIVIDUAL"  # حقیقی


class CustomerTier(str, enum.Enum):
    BRONZE = "BRONZE"
    SILVER = "SILVER"
    GOLD = "GOLD"
    PLATINUM = "PLATINUM"
    VIP = "VIP"


class InteractionType(str, enum.Enum):
    PHONE_CALL = "PHONE_CALL"
    MEETING = "MEETING"
    EMAIL = "EMAIL"
    INQUIRY = "INQUIRY"
    NEGOTIATION = "NEGOTIATION"
    SUPPORT_TICKET = "SUPPORT_TICKET"


class OpportunityStage(str, enum.Enum):
    DISCOVERY = "DISCOVERY"        # شناسایی نیاز
    QUALIFIED = "QUALIFIED"        # واجد شرایط
    PROPOSAL_SENT = "PROPOSAL_SENT"# ارسال پیش‌فاکتور / استعلام
    NEGOTIATION = "NEGOTIATION"    # مذاکره قیمت
    CLOSED_WON = "CLOSED_WON"      # تبدیل به قرارداد / موفق
    CLOSED_LOST = "CLOSED_LOST"    # لغو / از دست رفته


class ContractStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    TERMINATED = "TERMINATED"


class Customer(Base, AuditMixin):
    """انتیتی جامع مشخصات مشتریان در دیتا مستر سازمانی"""
    __tablename__ = "crm_customers"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    customer_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    customer_type: Mapped[CustomerType] = mapped_column(
        Enum(CustomerType, name="crm_customer_type_enum"),
        default=CustomerType.LEGAL,
        nullable=False
    )
    tier: Mapped[CustomerTier] = mapped_column(
        Enum(CustomerTier, name="crm_customer_tier_enum"),
        default=CustomerTier.BRONZE,
        nullable=False
    )
    national_id: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    economic_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    
    phone: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    mobile: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"))
    currency: Mapped[str] = mapped_column(String(3), default="IRR")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # روابط (Relationships)
    interactions: Mapped[List["CustomerInteraction"]] = relationship(
        "CustomerInteraction", back_populates="customer", cascade="all, delete-orphan"
    )
    opportunities: Mapped[List["SalesOpportunity"]] = relationship(
        "SalesOpportunity", back_populates="customer", cascade="all, delete-orphan"
    )
    contracts: Mapped[List["CustomerContract"]] = relationship(
        "CustomerContract", back_populates="customer", cascade="all, delete-orphan"
    )


class CustomerInteraction(Base, AuditMixin):
    """تاریخچه کلیه تعاملات، تماس‌ها، جلسات و ایمیل‌ها"""
    __tablename__ = "crm_customer_interactions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("crm_customers.id", ondelete="CASCADE"), nullable=False, index=True)
    interaction_type: Mapped[InteractionType] = mapped_column(
        Enum(InteractionType, name="crm_interaction_type_enum"),
        default=InteractionType.PHONE_CALL,
        nullable=False
    )
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interaction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    performed_by: Mapped[Optional[str]] = mapped_column(String(128), nullable=True) # کاربر ثبت‌کننده
    next_follow_up: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="interactions")


class SalesOpportunity(Base, AuditMixin):
    """فرصت‌های فروش و مراحل تبدیل استعلام به قرارداد (Pipeline)"""
    __tablename__ = "crm_sales_opportunities"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("crm_customers.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    stage: Mapped[OpportunityStage] = mapped_column(
        Enum(OpportunityStage, name="crm_opportunity_stage_enum"),
        default=OpportunityStage.DISCOVERY,
        nullable=False
    )
    estimated_revenue: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    probability_percent: Mapped[int] = mapped_column(default=50)
    expected_close_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="opportunities")


class CustomerContract(Base, AuditMixin):
    """قراردادها و توافق‌نامه‌های بلندمدت حمل و نقل و ترخیص"""
    __tablename__ = "crm_customer_contracts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("crm_customers.id", ondelete="CASCADE"), nullable=False, index=True)
    contract_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[ContractStatus] = mapped_column(
        Enum(ContractStatus, name="crm_contract_status_enum"),
        default=ContractStatus.ACTIVE,
        nullable=False
    )
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    contract_value: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    attachment_file_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="contracts")
