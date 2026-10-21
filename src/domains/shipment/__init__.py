"""Shipment domain package.

Exposes the inquiry ORM models, the canonical :class:`ShipmentRepository` and
the :class:`InquiryService` domain service.
"""

from src.domains.shipment.inquiry_service import InquiryService, InquiryValidationError
from src.domains.shipment.models import (
    InquiryAttachment,
    InquiryCargoDimension,
    InquiryCase,
    InquiryQuoteLine,
)
from src.domains.shipment.repository import ShipmentRepository

__all__ = [
    "InquiryAttachment",
    "InquiryCargoDimension",
    "InquiryCase",
    "InquiryQuoteLine",
    "InquiryService",
    "InquiryValidationError",
    "ShipmentRepository",
]
