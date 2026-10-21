"""Unit tests for the customer application service.

The service performs real persistence through the repository protocol; there
is no in-memory fallback and no seeded fixture data.
"""

from __future__ import annotations

import pytest

from src.core.enums import CustomerTier, CustomerType
from src.domains.crm.customer.service import (
    CustomerService,
    CustomerValidationError,
)


@pytest.fixture
def payload() -> dict:
    """Return a valid customer payload."""
    return {
        "customer_code": "CUST-0001",
        "company_name": "شرکت پتروشیمی زاگرس",
        "name": "شرکت پتروشیمی زاگرس",
        "national_id": "10109988112",
        "customer_type": CustomerType.CORPORATE,
        "tier": CustomerTier.GOLD,
        "email": "zagros@petro.com",
        "phone": "+982188009988",
    }


def test_service_create_customer(customer_service: CustomerService, payload: dict) -> None:
    """A customer is created and persisted."""
    result = customer_service.create_customer(payload)

    assert result is not None
    assert result.id is not None and result.id > 0
    assert result.customer_code == "CUST-0001"
    assert result.company_name == "شرکت پتروشیمی زاگرس"
    assert result.customer_type == CustomerType.CORPORATE
    assert result.tier == CustomerTier.GOLD

    assert customer_service.get_customer(result.id) is not None


def test_service_duplicate_national_id_raises_error(customer_service: CustomerService, payload: dict) -> None:
    """A duplicate national identifier is rejected."""
    customer_service.create_customer(payload)

    duplicate = dict(payload, customer_code="CUST-0002")
    with pytest.raises(CustomerValidationError) as excinfo:
        customer_service.create_customer(duplicate)

    assert "شناسه ملی" in str(excinfo.value)


def test_service_duplicate_code_raises_error(customer_service: CustomerService, payload: dict) -> None:
    """A duplicate business code is rejected."""
    customer_service.create_customer(payload)

    with pytest.raises(CustomerValidationError):
        customer_service.create_customer(dict(payload, national_id="9999999999"))


def test_service_update_customer(customer_service: CustomerService, payload: dict) -> None:
    """Updates are applied to the persisted customer."""
    created = customer_service.create_customer(payload)

    updated = customer_service.update_customer(
        created.id,
        {
            "phone": "+982199887766",
            "tier": CustomerTier.PLATINUM,
            "notes": "مشتری استراتژیک حوزه ترانزیت",
        },
    )

    assert updated.phone == "+982199887766"
    assert updated.tier == CustomerTier.PLATINUM
    assert updated.notes == "مشتری استراتژیک حوزه ترانزیت"

    stored = customer_service.get_customer(created.id)
    assert stored is not None
    assert stored.tier == CustomerTier.PLATINUM


def test_service_update_unknown_customer_raises(customer_service: CustomerService) -> None:
    """Updating a missing customer raises a lookup error."""
    with pytest.raises(LookupError):
        customer_service.update_customer(4242, {"phone": "02100000000"})


def test_service_requires_name_and_phone(customer_service: CustomerService) -> None:
    """Mandatory fields are validated before touching the database."""
    with pytest.raises(CustomerValidationError):
        customer_service.create_customer({"customer_code": "CUST-0003"})

    with pytest.raises(CustomerValidationError):
        customer_service.create_customer({"customer_code": "CUST-0004", "name": "بدون تلفن"})


def test_service_deactivate_customer(customer_service: CustomerService, payload: dict) -> None:
    """A deactivated customer disappears from the repository."""
    created = customer_service.create_customer(payload)

    assert customer_service.deactivate_customer(created.id) is True
    assert customer_service.get_customer(created.id) is None
