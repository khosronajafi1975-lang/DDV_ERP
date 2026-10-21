# src/infrastructure/database/models/crm.py
# =====================================================================
# DDV_ERP Industrial System - CRM ORM Models
# Architecture: SQLAlchemy 2.0+ Mapped Columns with AuditMixin
# =====================================================================

import enum
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import (
    String, Text, Boolean, Integer, Numeric, Date, DateTime, 
    ForeignKey, Enum as SAEnum
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base, AuditMixin


class CustomerType(str, enum.Enum):
    INDIVIDUAL = "INDIVIDUAL"       # حقیقی
    CORPORATE = "CORPORATE"         # حقوقی
    GOVERNMENTAL = "GOVERNMENTAL"   # دولتی / سازمان


class CustomerTier(str, enum.Enum):
    BRONZE = "BRONZE"
    SILVER = "SILVER"
    GOLD = "GOLD"
    PLATINUM = "PLATINUM"


class InteractionType(str, enum.Enum):
    CALL = "CALL"
    MEETING = "MEETING"
    EMAIL = "EMAIL"
    SUPPORT_TICKET = "SUPPORT_TICKET"
    SITE_VISIT = "SITE_VISIT"


class OpportunityStage(str, enum.Enum):
    LEAD = "LEAD"                   # سرنخ
    PROSPECT = "PROSPECT"           # ارزیابی نیاز
    PROPOSAL = "PROPOSAL"           # ارسال پیشنهاد / پیش‌فاکتور
    NEGOTIATION = "NEGOTIATION"     # مذاکره
    WON = "WON"                     # بسته شده - موفق
    LOST = "LOST"                   # بسته شده - ناموفق


class ContractStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    TERMINATED = "TERMINATED"


class Customer(Base, AuditMixin):
    """انتیتی جامع مشخصات مشتریان"""
    __tablename__ = "crm_customers"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    customer_type: Mapped[CustomerType] = mapped_column(
        SAEnum(CustomerType, name="crm_customer_type_enum"),
        default=CustomerType.CORPORATE,
        nullable=False
    )
    tier: Mapped[CustomerTier] = mapped_column(
        SAEnum(CustomerTier, name="crm_customer_tier_enum"),
        default=CustomerTier.BRONZE,
        nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False)
    
    # شناسه ملی / کد اقتصادی / شماره ثبت
    national_id: Mapped[Optional[str]] = mapped_column(String(50), unique=True, index=True, nullable=True)
    economic_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    registration_no: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    registration_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # اطلاعات تماس
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    mobile: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    province: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    
    # اطلاعات مالی و اعتباری
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    current_balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True, nullable=False)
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
    contacts: Mapped[List["CustomerContact"]] = relationship(
        "CustomerContact", back_populates="customer", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, code='{self.customer_code}', name='{self.name}')>"


class CustomerContact(Base, AuditMixin):
    """مخاطبین و افراد رابط مشتریان"""
    __tablename__ = "crm_customer_contacts"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    last_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="contacts")


class CustomerInteraction(Base, AuditMixin):
    """تاریخچه تعاملات، جلسات و تماس‌ها با مشتری"""
    __tablename__ = "crm_interactions"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False)
    
    interaction_type: Mapped[InteractionType] = mapped_column(
        SAEnum(InteractionType, name="crm_interaction_type_enum"),
        default=InteractionType.CALL,
        nullable=False
    )
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    interaction_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    customer: Mapped["Customer"] = relationship("Customer", back_populates="interactions")


class SalesOpportunity(Base, AuditMixin):
    """فرصت‌های فروش و مراحل پایپ‌لاین (Pipeline)"""
    __tablename__ = "crm_opportunities"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False)
    
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    stage: Mapped[OpportunityStage] = mapped_column(
        SAEnum(OpportunityStage, name="crm_opportunity_stage_enum"),
        default=OpportunityStage.LEAD,
        nullable=False
    )
    estimated_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    probability: Mapped[int] = mapped_column(Integer, default=10, nullable=False)  # 0 to 100 %
    expected_closing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    customer: Mapped["Customer"] = relationship("Customer", back_populates="opportunities")


class CustomerContract(Base, AuditMixin):
    """قراردادها و توافقات تجاری مشتریان"""
    __tablename__ = "crm_contracts"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False)
    
    contract_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    total_value: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[ContractStatus] = mapped_column(
        SAEnum(ContractStatus, name="crm_contract_status_enum"),
        default=ContractStatus.DRAFT,
        nullable=False
    )
    terms_and_conditions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    customer: Mapped["Customer"] = relationship("Customer", back_populates="contracts")
