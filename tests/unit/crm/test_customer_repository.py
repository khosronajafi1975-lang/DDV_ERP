"""Unit tests for CustomerRepository."""
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.domains.crm.customer.models import Customer, CustomerContact, CustomerInteraction
from src.domains.crm.customer.repository import CustomerRepository


def test_create_and_get_customer(customer_repository: CustomerRepository):
    customer = Customer(
        code="CUST-2001",
        name="شرکت مهندسی داده‌پردازان نوآور",
        national_id="10100011223",
        customer_type="حقوقی",
        tier="VIP",
        phone="02188776655",
        email="info@datapardazan.ir",
        address="تهران، خیابان ولیعصر، برج سپهر",
        is_active=True
    )
    saved = customer_repository.create(customer)
    assert saved.id is not None

    retrieved = customer_repository.get_by_id(saved.id)
    assert retrieved is not None
    assert retrieved.name == "شرکت مهندسی داده‌پردازان نوآور"
    assert retrieved.tier == "VIP"
    assert retrieved.is_active is True


def test_unique_national_id_constraint(customer_repository: CustomerRepository):
    customer1 = Customer(
        code="CUST-2002",
        name="شرکت اول",
        national_id="0011223344",
        is_active=True
    )
    customer_repository.create(customer1)

    customer2 = Customer(
        code="CUST-2003",
        name="شرکت دوم",
        national_id="0011223344",
        is_active=True
    )
    with pytest.raises(IntegrityError):
        customer_repository.create(customer2)


def test_list_customers_with_filters(customer_repository: CustomerRepository):
    c1 = Customer(name="حمل و نقل زاگرس", national_id="1111111111", customer_type="حقوقی", tier="A", is_active=True)
    c2 = Customer(name="پتروشیمی جم", national_id="2222222222", customer_type="حقوقی", tier="VIP", is_active=True)
    c3 = Customer(name="علی زاگرسی", national_id="3333333333", customer_type="حقیقی", tier="B", is_active=True)

    customer_repository.create(c1)
    customer_repository.create(c2)
    customer_repository.create(c3)

    search_res = customer_repository.list_customers(search="زاگرس")
    assert len(search_res) == 2

    type_res = customer_repository.list_customers(customer_type="حقوقی")
    assert len(type_res) == 2

    vip_res = customer_repository.list_customers(tier="VIP")
    assert len(vip_res) == 1
    assert vip_res[0].name == "پتروشیمی جم"


def test_soft_delete_customer(customer_repository: CustomerRepository):
    cust = Customer(name="شرکت نمونه", national_id="4444444444", is_active=True)
    saved = customer_repository.create(cust)

    success = customer_repository.soft_delete(saved.id)
    assert success is True

    retrieved = customer_repository.get_by_id(saved.id)
    assert retrieved is None


def test_customer_contacts_and_interactions_cascade(customer_repository: CustomerRepository, db_session: Session):
    customer = Customer(name="شرکت همراهان بار", national_id="5555555555", is_active=True)
    saved = customer_repository.create(customer)

    contact = CustomerContact(customer_id=saved.id, name="مهندس صادقی", role="مدیر لجستیک", phone="09120000000")
    db_session.add(contact)

    interaction = CustomerInteraction(customer_id=saved.id, type="CALL", subject="استعلام نرخ حمل")
    db_session.add(interaction)
    db_session.commit()

    reloaded_cust = customer_repository.get_by_id(saved.id)
    assert len(reloaded_cust.contacts) == 1
    assert reloaded_cust.contacts[0].name == "مهندس صادقی"
    assert len(reloaded_cust.interactions) == 1
    assert reloaded_cust.interactions[0].subject == "استعلام نرخ حمل"
