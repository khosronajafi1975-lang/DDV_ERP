"""Unit tests for the shipment inquiry domain service."""

from __future__ import annotations

from decimal import Decimal

import pytest

from src.domains.shipment.inquiry_service import InquiryService, InquiryValidationError
from src.domains.shipment.repository import ShipmentRepository


@pytest.fixture
def service(shipment_repository: ShipmentRepository) -> InquiryService:
    """Provide an inquiry service bound to the test repository."""
    return InquiryService(shipment_repository)


def test_calculate_cbm(service: InquiryService) -> None:
    """CBM is derived from the three dimensions and the piece count."""
    assert service.calculate_cbm(100, 50, 40, 2) == Decimal("0.400000")
    assert service.calculate_cbm(100, 50, 40, 1) == Decimal("0.200000")


def test_calculate_volumetric_weight(service: InquiryService) -> None:
    """The air divisor is 6000 and the road divisor is 3000."""
    dimensions = [{"length_cm": 100, "width_cm": 50, "height_cm": 40, "qty": 2}]
    assert service.calculate_volumetric_weight(dimensions) == Decimal("66.667")
    assert service.calculate_volumetric_weight(dimensions, "road") == Decimal("133.333")


def test_chargeable_weight(service: InquiryService) -> None:
    """The chargeable weight is the greater of gross and volumetric weight."""
    assert service.chargeable_weight(70, 60) == 70
    assert service.chargeable_weight(50, 60) == 60


def test_create_inquiry_requires_customer_name(service: InquiryService) -> None:
    """A customer name is mandatory."""
    with pytest.raises(InquiryValidationError):
        service.create_inquiry({"customer_name": ""})


def test_empty_dimensions_raise(service: InquiryService) -> None:
    """An empty dimension list is rejected."""
    with pytest.raises(InquiryValidationError):
        service.calculate_volumetric_weight([], "road")


def test_create_inquiry_persists_the_case(
    service: InquiryService, shipment_repository: ShipmentRepository, document_sequences: None
) -> None:
    """The inquiry is persisted with its calculated values and a real number."""
    case = service.create_inquiry(
        {
            "customer_name": "Acme",
            "transport_mode": "air",
            "gross_weight": 40,
            "dimensions": [
                {"length_cm": 100, "width_cm": 50, "height_cm": 40, "qty": 2},
            ],
            "quote_lines": [
                {"charge_key": "freight", "charge_name_fa": "کرایه", "amount": 125},
            ],
        }
    )

    assert case.id is not None
    assert case.inquiry_number == "INQ-000001"
    assert case.total_volume_cbm == 0.4
    assert case.volumetric_weight == 66.667
    assert case.chargeable_weight == 66.667
    assert case.quote_total == 125
    assert len(case.cargo_dimensions) == 1
    assert case.cargo_dimensions[0].quantity == 2
    assert len(case.quote_lines) == 1
    assert case.quote_lines[0].service_type == "freight"

    stored = shipment_repository.get(case.id)
    assert stored is not None
    assert stored.inquiry_number == "INQ-000001"
    assert len(stored.cargo_dimensions) == 1
    assert len(stored.quote_lines) == 1
