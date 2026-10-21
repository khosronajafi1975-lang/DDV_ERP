"""Integration tests of the shipment inquiry aggregate against a real database.

The tests run against an in-memory SQLite database with the full ORM schema
(see ``tests/conftest.py``).
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from src.domains.shipment.inquiry_service import InquiryService
from src.domains.shipment.models import (
    InquiryAttachment,
    InquiryCargoDimension,
    InquiryCase,
    InquiryQuoteLine,
)
from src.domains.shipment.repository import ShipmentRepository


def test_create_query_relationships_and_crud(shipment_repository: ShipmentRepository, document_sequences: None) -> None:
    """A full inquiry life-cycle works against the database."""
    service = InquiryService(shipment_repository)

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

    assert case.inquiry_number == "INQ-000001"
    assert case.total_volume_cbm == 0.4
    assert case.volumetric_weight == 66.667
    assert case.chargeable_weight == 66.667
    assert case.quote_total == 125

    loaded = shipment_repository.get(case.id)
    assert loaded is not None
    assert len(loaded.cargo_dimensions) == 1
    assert len(loaded.quote_lines) == 1
    assert len(shipment_repository.list(filters={"customer_name": "Acme"})) == 1
    assert shipment_repository.count() == 1

    shipment_repository.update(case.id, {"status": "QUOTED"})
    reloaded = shipment_repository.get(case.id)
    assert reloaded is not None
    assert reloaded.status == "QUOTED"

    assert shipment_repository.delete(case.id) is True
    assert shipment_repository.count() == 0


def test_second_inquiry_gets_the_next_number(shipment_repository: ShipmentRepository, document_sequences: None) -> None:
    """The numbering sequence is incremented for every inquiry."""
    service = InquiryService(shipment_repository)

    first = service.create_inquiry({"customer_name": "Acme"})
    second = service.create_inquiry({"customer_name": "Globex"})

    assert first.inquiry_number == "INQ-000001"
    assert second.inquiry_number == "INQ-000002"


def test_all_model_types_persist(
    shipment_repository: ShipmentRepository, db_session: Session, document_sequences: None
) -> None:
    """Every model of the inquiry aggregate can be written directly."""
    with shipment_repository.transaction() as session:
        case = InquiryCase(inquiry_number="INQ-X-000001", customer_name="Persist")
        session.add(case)
        session.flush()
        session.add_all(
            [
                InquiryCargoDimension(inquiry_case_id=case.id, length_cm=10, width_cm=20, height_cm=30, quantity=1),
                InquiryQuoteLine(inquiry_case_id=case.id, service_type="x", sell_rate=4),
                InquiryAttachment(
                    inquiry_case_id=case.id,
                    file_name="a.pdf",
                    file_path="/tmp/a.pdf",
                    file_size_kb=10,
                ),
            ]
        )

    assert db_session.query(InquiryCase).count() == 1
    assert db_session.query(InquiryCargoDimension).count() == 1
    assert db_session.query(InquiryQuoteLine).count() == 1
    assert db_session.query(InquiryAttachment).count() == 1
