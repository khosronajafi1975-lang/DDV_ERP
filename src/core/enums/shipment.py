"""Canonical shipment and inquiry enumerations.

Persian term legend::

    در حال ثبت     -> DRAFT
    در حال انجام   -> IN_PROGRESS
    تکمیل شده      -> COMPLETED
    ابطال شده      -> CANCELLED
    استعلام‌شده    -> QUOTED
    تأیید شده      -> CONFIRMED
    منقضی         -> EXPIRED
    صادرات        -> EXPORT
    واردات        -> IMPORT
"""

from __future__ import annotations

from enum import StrEnum


class ShipmentStatus(StrEnum):
    """Lifecycle state of a shipment case."""

    DRAFT = "DRAFT"  # در حال ثبت
    IN_PROGRESS = "IN_PROGRESS"  # در حال انجام
    COMPLETED = "COMPLETED"  # تکمیل شده
    CANCELLED = "CANCELLED"  # ابطال شده


class InquiryStatus(StrEnum):
    """Lifecycle state of a shipment inquiry."""

    DRAFT = "DRAFT"  # در حال ثبت
    QUOTED = "QUOTED"  # استعلام‌شده
    CONFIRMED = "CONFIRMED"  # تأیید شده
    CANCELLED = "CANCELLED"  # ابطال شده
    EXPIRED = "EXPIRED"  # منقضی


class ShipmentOperationType(StrEnum):
    """Direction of the transport operation."""

    EXPORT = "EXPORT"  # صادرات
    IMPORT = "IMPORT"  # واردات
    TRANSIT = "TRANSIT"  # ترانزیت


__all__ = ["InquiryStatus", "ShipmentOperationType", "ShipmentStatus"]
