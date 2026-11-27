"""Pure CRM domain model for the customer aggregate.

This module contains **no** ORM and **no** SQLAlchemy import whatsoever.  It
declares the domain entities of the customer aggregate and the
:class:`CustomerRepository` *protocol* that the application layer depends on.
The single concrete ORM implementation lives in
:mod:`src.infrastructure.repositories.crm_repository` and satisfies this
protocol.
"""

from __future__ import annotations

import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Protocol, runtime_checkable

from src.core.enums import (
    CustomerStatus,
    CustomerTier,
    CustomerType,
    InteractionType,
)


@dataclass(slots=True)
class CustomerContactEntity:
    """A contact person attached to a customer."""

    id: uuid.UUID | None = None
    customer_id: uuid.UUID | None = None
    name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    role: str | None = None
    email: str | None = None
    phone: str | None = None
    is_primary: bool = False


@dataclass(slots=True)
class CustomerInteractionEntity:
    """A logged interaction (call, meeting, e-mail, ...) with a customer."""

    id: uuid.UUID | None = None
    customer_id: uuid.UUID | None = None
    interaction_type: InteractionType = InteractionType.CALL
    subject: str = ""
    interaction_date: datetime | None = None
    description: str | None = None
    follow_up_date: date | None = None
    is_completed: bool = True
    notes: str | None = None


@dataclass(slots=True)
class CustomerEntity:
    """The customer aggregate root as the domain sees it."""

    id: uuid.UUID | None = None
    customer_code: str = ""
    name: str = ""
    company_name: str | None = None
    customer_type: CustomerType = CustomerType.CORPORATE
    tier: CustomerTier = CustomerTier.BRONZE
    status: CustomerStatus = CustomerStatus.ACTIVE
    national_id: str | None = None
    economic_code: str | None = None
    registration_number: str | None = None
    phone: str = ""
    mobile: str | None = None
    email: str | None = None
    website: str | None = None
    postal_code: str | None = None
    address: str | None = None
    city: str | None = None
    province: str | None = None
    credit_limit: Decimal = field(default_factory=lambda: Decimal("0.00"))
    current_balance: Decimal = field(default_factory=lambda: Decimal("0.00"))
    is_active: bool = True
    is_deleted: bool = False
    notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


@runtime_checkable
class CustomerRepository(Protocol):
    """Persistence contract required by the customer domain.

    The only concrete implementation is
    :class:`src.infrastructure.repositories.crm_repository.SqlCustomerRepository`.
    Implementations MUST translate between the ORM rows and the domain
    entities declared in this module and MUST never leak ORM instances to the
    domain layer.
    """

    def create(self, customer: CustomerEntity) -> CustomerEntity:
        """Persist a new customer and return the stored entity."""
        ...

    def get_by_id(self, customer_id: uuid.UUID) -> CustomerEntity | None:
        """Return a customer by primary key, or ``None`` when not found."""
        ...

    def get_by_code(self, customer_code: str) -> CustomerEntity | None:
        """Return a customer by its unique business code, or ``None``."""
        ...

    def get_by_national_id(self, national_id: str) -> CustomerEntity | None:
        """Return a customer by national identifier, or ``None``."""
        ...

    def list_customers(
        self,
        *,
        search: str | None = None,
        customer_type: CustomerType | None = None,
        tier: CustomerTier | None = None,
        status: CustomerStatus | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[CustomerEntity]:
        """Return a filtered, paginated list of active customers."""
        ...

    def update(self, customer_id: uuid.UUID, updates: Mapping[str, Any]) -> CustomerEntity | None:
        """Apply ``updates`` to a customer and return the new state."""
        ...

    def soft_delete(self, customer_id: uuid.UUID) -> bool:
        """Deactivate a customer (soft delete). Returns ``True`` on success."""
        ...

    def add_contact(self, customer_id: uuid.UUID, contact: CustomerContactEntity) -> CustomerContactEntity:
        """Attach a contact person to a customer."""
        ...

    def add_interaction(self, customer_id: uuid.UUID, interaction: CustomerInteractionEntity) -> CustomerInteractionEntity:
        """Append an interaction to the customer history."""
        ...


__all__ = [
    "CustomerContactEntity",
    "CustomerEntity",
    "CustomerInteractionEntity",
    "CustomerRepository",
]
