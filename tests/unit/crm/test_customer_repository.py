"""Unit tests for the SQLAlchemy customer repository."""

from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.enums import CustomerTier, CustomerType
from src.domains.crm.customer.models import (
    CustomerContactEntity,
    CustomerEntity,
    CustomerInteractionEntity,
)
from src.infrastructure.database.models.crm import Customer
from src.infrastructure.repositories.crm_repository import SqlCustomerRepository


def _customer(**overrides) -> CustomerEntity:
    """Build a valid customer entity."""
    payload = {
        "customer_code": "CUST-2001",
        "name": "شرکت مهندسی داده‌پردازان نوآور",
        "customer_type": CustomerType.CORPORATE,
        "tier": CustomerTier.GOLD,
        "phone": "02188776655",
        "email": "info@datapardazan.ir",
        "address": "تهران، خیابان ولیعصر، برج سپهر",
    }
    payload.update(overrides)
    return CustomerEntity(**payload)


def test_create_and_get_customer(customer_repository: SqlCustomerRepository) -> None:
    """A created customer is persisted and can be read back."""
    saved = customer_repository.create(_customer(national_id="10100011223"))

    assert saved.id is not None
    assert saved.customer_code == "CUST-2001"
    assert saved.name == "شرکت مهندسی داده‌پردازان نوآور"
    assert saved.tier == CustomerTier.GOLD
    assert saved.is_active is True

    retrieved = customer_repository.get_by_id(saved.id)
    assert retrieved is not None
    assert retrieved.name == saved.name


def test_unique_national_id_constraint(customer_repository: SqlCustomerRepository, db_session: Session) -> None:
    """Two customers cannot share the same national identifier."""
    customer_repository.create(_customer(customer_code="CUST-2002", national_id="0011223344"))

    duplicate = Customer(
        customer_code="CUST-2003",
        name="شرکت دوم",
        national_id="0011223344",
        phone="02100000000",
    )
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_list_customers_with_filters(customer_repository: SqlCustomerRepository) -> None:
    """Customers can be filtered by search term, type and tier."""
    customer_repository.create(_customer(customer_code="CUST-2101", name="حمل و نقل زاگرس", national_id="1111111111"))
    customer_repository.create(
        _customer(
            customer_code="CUST-2102",
            name="پتروشیمی جم",
            national_id="2222222222",
            tier=CustomerTier.PLATINUM,
        )
    )
    customer_repository.create(
        _customer(
            customer_code="CUST-2103",
            name="علی زاگرسی",
            national_id="3333333333",
            customer_type=CustomerType.INDIVIDUAL,
            tier=CustomerTier.BRONZE,
        )
    )

    search_result = customer_repository.list_customers(search="زاگرس")
    assert len(search_result) == 2

    corporate = customer_repository.list_customers(customer_type=CustomerType.CORPORATE)
    assert len(corporate) == 2

    platinum = customer_repository.list_customers(tier=CustomerTier.PLATINUM)
    assert len(platinum) == 1
    assert platinum[0].name == "پتروشیمی جم"


def test_soft_delete_customer(customer_repository: SqlCustomerRepository) -> None:
    """A soft deleted customer is no longer returned by the repository."""
    saved = customer_repository.create(
        _customer(customer_code="CUST-2201", name="شرکت نمونه", national_id="4444444444")
    )

    assert customer_repository.soft_delete(saved.id) is True
    assert customer_repository.get_by_id(saved.id) is None
    assert customer_repository.get_by_code("CUST-2201") is None


def test_customer_contacts_and_interactions(customer_repository: SqlCustomerRepository, db_session: Session) -> None:
    """Contacts and interactions are attached to the customer aggregate."""
    saved = customer_repository.create(
        _customer(customer_code="CUST-2301", name="شرکت همراهان بار", national_id="5555555555")
    )

    contact = customer_repository.add_contact(
        saved.id,
        CustomerContactEntity(name="مهندس صادقی", role="مدیر لجستیک", phone="09120000000"),
    )
    assert contact.id is not None

    interaction = customer_repository.add_interaction(
        saved.id,
        CustomerInteractionEntity(subject="استعلام نرخ حمل"),
    )
    assert interaction.id is not None

    db_session.expire_all()
    reloaded = customer_repository.get_by_id(saved.id)
    assert reloaded is not None
    assert db_session.get(Customer, saved.id) is not None
    assert len(db_session.query(Customer).one().contacts) == 1
    assert len(db_session.query(Customer).one().interactions) == 1
