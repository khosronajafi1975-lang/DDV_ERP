from __future__ import annotations
import uuid
"""Canonical CRM ORM models.

This module is the **single** ORM definition of the CRM aggregate in the
whole codebase (``src/infrastructure/database/models/crm.py``).  Domain code
must never declare a second mapping for these tables; it consumes the pure
entities of :mod:`src.domains.crm.customer.models` instead.

Every persisted value space is imported from :mod:`src.core.enums`, so the
PostgreSQL ``ENUM`` types emitted by Alembic always match the ORM.
"""


from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.enums import (
    ContractStatus,
    CustomerStatus,
    CustomerTier,
    CustomerType,
    InteractionType,
    OpportunityStage,
)
from src.infrastructure.database.base import AuditMixin, Base
from src.infrastructure.database.base import GUID, UUIDv7


class Customer(Base, AuditMixin):
    """مشتریان (crm_customers) — the canonical customer aggregate root."""

    __tablename__ = "crm_customers"
    __table_args__ = (Index("ix_crm_customers_search", "customer_code", "name", "national_id"),)

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=UUIDv7.generate)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    customer_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    customer_type: Mapped[CustomerType] = mapped_column(
        SAEnum(CustomerType, name="crm_customer_type_enum"),
        default=CustomerType.CORPORATE,
        nullable=False,
    )
    tier: Mapped[CustomerTier] = mapped_column(
        SAEnum(CustomerTier, name="crm_customer_tier_enum"),
        default=CustomerTier.BRONZE,
        nullable=False,
    )
    status: Mapped[CustomerStatus] = mapped_column(
        SAEnum(CustomerStatus, name="crm_customer_status_enum"),
        default=CustomerStatus.ACTIVE,
        nullable=False,
    )

    # شناسه ملی / کد اقتصادی / شماره ثبت
    national_id: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)
    economic_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    registration_number: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # اطلاعات تماس
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    mobile: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(128), nullable=True)
    website: Mapped[str | None] = mapped_column(String(128), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(String(64), nullable=True)
    province: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # اطلاعات مالی و اعتباری
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    current_balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # روابط (Relationships)
    interactions: Mapped[list[CustomerInteraction]] = relationship(
        "CustomerInteraction", back_populates="customer", cascade="all, delete-orphan"
    )
    opportunities: Mapped[list[SalesOpportunity]] = relationship(
        "SalesOpportunity", back_populates="customer", cascade="all, delete-orphan"
    )
    contracts: Mapped[list[CustomerContract]] = relationship(
        "CustomerContract", back_populates="customer", cascade="all, delete-orphan"
    )
    contacts: Mapped[list[CustomerContact]] = relationship(
        "CustomerContact", back_populates="customer", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, code='{self.customer_code}', name='{self.name}')>"


class CustomerContact(Base, AuditMixin):
    """مخاطبین و افراد رابط مشتریان (crm_customer_contacts)."""

    __tablename__ = "crm_customer_contacts"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=UUIDv7.generate)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    first_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    role: Mapped[str | None] = mapped_column(String(100), nullable=True)
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    customer: Mapped[Customer] = relationship("Customer", back_populates="contacts")


class CustomerInteraction(Base, AuditMixin):
    """تاریخچه تعاملات، جلسات و تماس‌ها با مشتری (crm_interactions)."""

    __tablename__ = "crm_interactions"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=UUIDv7.generate)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False
    )

    interaction_type: Mapped[InteractionType] = mapped_column(
        SAEnum(InteractionType, name="crm_interaction_type_enum"),
        default=InteractionType.CALL,
        nullable=False,
    )
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    interaction_date: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped[Customer] = relationship("Customer", back_populates="interactions")


class SalesOpportunity(Base, AuditMixin):
    """فرصت‌های فروش و مراحل پایپ‌لاین (crm_opportunities)."""

    __tablename__ = "crm_opportunities"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=UUIDv7.generate)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    stage: Mapped[OpportunityStage] = mapped_column(
        SAEnum(OpportunityStage, name="crm_opportunity_stage_enum"),
        default=OpportunityStage.LEAD,
        nullable=False,
    )
    estimated_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    probability: Mapped[int] = mapped_column(Integer, default=10, nullable=False)  # 0 to 100 %
    expected_closing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped[Customer] = relationship("Customer", back_populates="opportunities")


class CustomerContract(Base, AuditMixin):
    """قراردادها و توافقات تجاری مشتریان (crm_contracts)."""

    __tablename__ = "crm_contracts"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=UUIDv7.generate)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("crm_customers.id", ondelete="CASCADE"), index=True, nullable=False
    )

    contract_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    total_value: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[ContractStatus] = mapped_column(
        SAEnum(ContractStatus, name="crm_contract_status_enum"),
        default=ContractStatus.DRAFT,
        nullable=False,
    )
    terms_and_conditions: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped[Customer] = relationship("Customer", back_populates="contracts")


__all__ = [
    "Customer",
    "CustomerContact",
    "CustomerContract",
    "CustomerInteraction",
    "SalesOpportunity",
]
