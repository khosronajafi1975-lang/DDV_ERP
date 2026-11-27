"""SQLAlchemy implementation of the CRM customer repository.

This is the **only** concrete implementation of the
:class:`src.domains.crm.customer.models.CustomerRepository` protocol.  It maps
the canonical ORM rows of :mod:`src.infrastructure.database.models.crm` onto
the pure domain entities, so the domain layer never sees an ORM instance.
"""

from __future__ import annotations

import uuid
from collections.abc import Mapping
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from src.core.enums import CustomerStatus, CustomerTier, CustomerType
from src.domains.crm.customer.models import (
    CustomerContactEntity,
    CustomerEntity,
    CustomerInteractionEntity,
    CustomerRepository,
)
from src.infrastructure.database.models.crm import (
    Customer,
    CustomerContact,
    CustomerInteraction,
)


class SqlCustomerRepository(CustomerRepository):
    """PostgreSQL/SQLAlchemy backed customer repository."""

    def __init__(self, session: Session) -> None:
        """Bind the repository to an open SQLAlchemy session."""
        self.session = session

    # ------------------------------------------------------------------
    # Mapping helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _to_entity(row: Customer) -> CustomerEntity:
        """Translate an ORM customer row into a domain entity."""
        return CustomerEntity(
            id=row.id,
            customer_code=row.customer_code,
            name=row.name,
            company_name=row.company_name,
            customer_type=row.customer_type,
            tier=row.tier,
            status=row.status,
            national_id=row.national_id,
            economic_code=row.economic_code,
            registration_number=row.registration_number,
            phone=row.phone,
            mobile=row.mobile,
            email=row.email,
            website=row.website,
            postal_code=row.postal_code,
            address=row.address,
            city=row.city,
            province=row.province,
            credit_limit=row.credit_limit,
            current_balance=row.current_balance,
            is_active=row.is_active,
            is_deleted=row.is_deleted,
            notes=row.notes,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    @staticmethod
    def _contact_to_entity(row: CustomerContact) -> CustomerContactEntity:
        """Translate an ORM contact row into a domain entity."""
        return CustomerContactEntity(
            id=row.id,
            customer_id=row.customer_id,
            name=row.name,
            first_name=row.first_name,
            last_name=row.last_name,
            role=row.role,
            email=row.email,
            phone=row.phone,
            is_primary=row.is_primary,
        )

    @staticmethod
    def _interaction_to_entity(row: CustomerInteraction) -> CustomerInteractionEntity:
        """Translate an ORM interaction row into a domain entity."""
        return CustomerInteractionEntity(
            id=row.id,
            customer_id=row.customer_id,
            interaction_type=row.interaction_type,
            subject=row.subject,
            interaction_date=row.interaction_date,
            description=row.description,
            follow_up_date=row.follow_up_date,
            is_completed=row.is_completed,
            notes=row.notes,
        )

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------
    def get_by_id(self, customer_id: uuid.UUID) -> CustomerEntity | None:
        """Return the active customer with the given primary key."""
        row = self.session.get(Customer, customer_id)
        if row is None or not row.is_active or row.is_deleted:
            return None
        return self._to_entity(row)

    def get_by_code(self, customer_code: str) -> CustomerEntity | None:
        """Return the active customer with the given business code."""
        stmt = select(Customer).where(Customer.customer_code == customer_code)
        row = self.session.scalars(stmt).first()
        if row is None or not row.is_active or row.is_deleted:
            return None
        return self._to_entity(row)

    def get_by_national_id(self, national_id: str) -> CustomerEntity | None:
        """Return the active customer with the given national identifier."""
        stmt = select(Customer).where(Customer.national_id == national_id)
        row = self.session.scalars(stmt).first()
        if row is None or not row.is_active or row.is_deleted:
            return None
        return self._to_entity(row)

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
        stmt = select(Customer).where(Customer.is_active.is_(True), Customer.is_deleted.is_(False))
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Customer.name.ilike(pattern),
                    Customer.customer_code.ilike(pattern),
                    Customer.company_name.ilike(pattern),
                    Customer.phone.ilike(pattern),
                    Customer.national_id.ilike(pattern),
                )
            )
        if customer_type is not None:
            stmt = stmt.where(Customer.customer_type == customer_type)
        if tier is not None:
            stmt = stmt.where(Customer.tier == tier)
        if status is not None:
            stmt = stmt.where(Customer.status == status)
        stmt = stmt.order_by(Customer.id.desc()).offset(max(0, offset)).limit(limit)
        return [self._to_entity(row) for row in self.session.scalars(stmt).all()]

    def list_all(self, skip: int = 0, limit: int = 100) -> list[CustomerEntity]:
        """Return every active customer ordered by descending id."""
        stmt = (
            select(Customer)
            .where(Customer.is_active.is_(True), Customer.is_deleted.is_(False))
            .order_by(Customer.id.desc())
            .offset(max(0, skip))
            .limit(limit)
        )
        return [self._to_entity(row) for row in self.session.scalars(stmt).all()]

    def count(self) -> int:
        """Return the number of active customers."""
        stmt = select(func.count(Customer.id)).where(Customer.is_active.is_(True), Customer.is_deleted.is_(False))
        return int(self.session.scalar(stmt) or 0)

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------
    def create(self, customer: CustomerEntity) -> CustomerEntity:
        """Persist a new customer row and return the stored entity."""
        row = Customer(
            customer_code=customer.customer_code,
            name=customer.name,
            company_name=customer.company_name,
            customer_type=customer.customer_type,
            tier=customer.tier,
            status=customer.status,
            national_id=customer.national_id,
            economic_code=customer.economic_code,
            registration_number=customer.registration_number,
            phone=customer.phone,
            mobile=customer.mobile,
            email=customer.email,
            website=customer.website,
            postal_code=customer.postal_code,
            address=customer.address,
            city=customer.city,
            province=customer.province,
            credit_limit=customer.credit_limit,
            current_balance=customer.current_balance,
            is_active=customer.is_active,
            is_deleted=customer.is_deleted,
            notes=customer.notes,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return self._to_entity(row)

    def update(self, customer_id: uuid.UUID, updates: Mapping[str, Any]) -> CustomerEntity | None:
        """Apply ``updates`` to a customer row and return the new state."""
        row = self.session.get(Customer, customer_id)
        if row is None:
            return None
        for key, value in updates.items():
            if not hasattr(row, key):
                raise AttributeError(f"Unknown customer field: {key}")
            setattr(row, key, value)
        self.session.commit()
        self.session.refresh(row)
        return self._to_entity(row)

    def soft_delete(self, customer_id: uuid.UUID) -> bool:
        """Deactivate a customer. Hard deletes are prohibited by the audit policy."""
        row = self.session.get(Customer, customer_id)
        if row is None:
            return False
        row.is_active = False
        row.is_deleted = True
        self.session.commit()
        return True

    def add_contact(self, customer_id: uuid.UUID, contact: CustomerContactEntity) -> CustomerContactEntity:
        """Attach a contact person to a customer."""
        row = CustomerContact(
            customer_id=customer_id,
            name=contact.name,
            first_name=contact.first_name,
            last_name=contact.last_name,
            role=contact.role,
            email=contact.email,
            phone=contact.phone,
            is_primary=contact.is_primary,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return self._contact_to_entity(row)

    def add_interaction(self, customer_id: uuid.UUID, interaction: CustomerInteractionEntity) -> CustomerInteractionEntity:
        """Append an interaction to the customer history."""
        row = CustomerInteraction(
            customer_id=customer_id,
            interaction_type=interaction.interaction_type,
            subject=interaction.subject,
            interaction_date=interaction.interaction_date,
            description=interaction.description,
            follow_up_date=interaction.follow_up_date,
            is_completed=interaction.is_completed,
            notes=interaction.notes,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return self._interaction_to_entity(row)


__all__ = ["SqlCustomerRepository"]
