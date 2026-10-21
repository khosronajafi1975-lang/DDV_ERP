"""Canonical master-data enumerations.

This module is the **single source of truth** for every master-data value
space.  The persisted member names are ASCII and identical to their stored
values so that the PostgreSQL ``ENUM`` types created by Alembic always match
the ORM definition.

Persian term legend used across this package::

    کشور      -> COUNTRY
    استان     -> PROVINCE
    شهر       -> CITY
    بندر      -> PORT
    فرودگاه   -> AIRPORT
    مرز       -> BORDER
    گمرک      -> CUSTOMS
    انبار     -> WAREHOUSE
    ترمینال   -> TERMINAL
    سایر      -> OTHER
    وزن       -> WEIGHT
    حجم       -> VOLUME
    تعداد     -> QUANTITY
    بعد       -> DIMENSION
    بسته‌بندی  -> PACKAGE
    کانتینر   -> CONTAINER
"""

from __future__ import annotations

from enum import StrEnum


class LocationType(StrEnum):
    """Nature of a geographical master-data location."""

    COUNTRY = "COUNTRY"  # کشور
    PROVINCE = "PROVINCE"  # استان
    CITY = "CITY"  # شهر
    PORT = "PORT"  # بندر
    AIRPORT = "AIRPORT"  # فرودگاه
    BORDER = "BORDER"  # مرز
    CUSTOMS = "CUSTOMS"  # گمرک
    WAREHOUSE = "WAREHOUSE"  # انبار
    TERMINAL = "TERMINAL"  # ترمینال
    OTHER = "OTHER"  # سایر


class UnitType(StrEnum):
    """Physical dimension a measurement unit belongs to."""

    WEIGHT = "WEIGHT"  # وزن
    VOLUME = "VOLUME"  # حجم
    QUANTITY = "QUANTITY"  # تعداد
    DIMENSION = "DIMENSION"  # طول / بعد
    PACKAGE = "PACKAGE"  # بسته‌بندی
    CONTAINER = "CONTAINER"  # کانتینر


class ContactType(StrEnum):
    """Preferred communication channel of a contact point."""

    PHONE = "PHONE"  # تلفن ثابت
    MOBILE = "MOBILE"  # تلفن همراه
    EMAIL = "EMAIL"  # پست الکترونیک
    WHATSAPP = "WHATSAPP"  # واتس‌اپ
    TELEGRAM = "TELEGRAM"  # تلگرام


class TransactionStatus(StrEnum):
    """Approval workflow state of a transactional master-data document."""

    DRAFT = "DRAFT"  # پیش‌نویس
    PENDING = "PENDING"  # در انتظار تأیید
    APPROVED = "APPROVED"  # تأیید شده
    REJECTED = "REJECTED"  # رد شده
    CANCELLED = "CANCELLED"  # ابطال شده
    COMPLETED = "COMPLETED"  # تکمیل شده


class TransportModeCategory(StrEnum):
    """Transport mode family an incoterm may be restricted to."""

    ANY = "ANY"  # همهٔ روش‌های حمل
    SEA_WATERWAY = "SEA_WATERWAY"  # حمل دریایی


__all__ = [
    "ContactType",
    "LocationType",
    "TransactionStatus",
    "TransportModeCategory",
    "UnitType",
]
