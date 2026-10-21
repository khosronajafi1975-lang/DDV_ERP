"""
DDV ERP - Unit Tests: Customer Service
Target Architecture: Feature-Slice (DG02 Customer Management)
Full Production Test Suite - Zero Omissions.
"""

import pytest

from src.modules.dg02_customer_management.service import CustomerService


@pytest.fixture
def service() -> CustomerService:
    """Provides initialized CustomerService instance."""
    return CustomerService()


def test_service_create_customer(service: CustomerService) -> None:
    """Test creating a customer through the service layer."""
    payload = {
        "company_name": "شرکت پتروشیمی زاگرس",
        "trade_name": "زاگرس",
        "national_id": "10109988112",
        "customer_type": "LEGAL",
        "tier": "A",
        "email": "zagros@petro.com",
        "phone": "+982188009988",
    }
    result = service.create_customer(payload)
    assert result is not None
    assert result.id > 0
    assert result.company_name == "شرکت پتروشیمی زاگرس"
    assert result.code.startswith("CUST-")


def test_service_duplicate_national_id_raises_error(service: CustomerService) -> None:
    """Test that attempting to create a duplicate customer raises ValueError."""
    payload = {
        "company_name": "شرکت تکراری",
        "national_id": "10103847291",  # Pre-existing in initial mock data
        "customer_type": "LEGAL",
        "tier": "B",
    }
    with pytest.raises(ValueError) as excinfo:
        service.create_customer(payload)
    assert "شناسه ملی" in str(excinfo.value) or "قبلاً ثبت شده" in str(excinfo.value)


def test_service_update_customer(service: CustomerService) -> None:
    """Test updating an existing customer."""
    updates = {
        "phone": "+982199887766",
        "tier": "VIP",
        "notes": "مشتری استراتژیک حوزه ترانزیت",
    }
    updated = service.update_customer(1, updates)
    assert updated is not None
    assert updated.phone == "+982199887766"
    assert updated.tier == "VIP"
    assert updated.notes == "مشتری استراتژیک حوزه ترانزیت"
