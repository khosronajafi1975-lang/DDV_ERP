"""Canonical CRM enumerations.

This module is the **single source of truth** for every CRM value space.
Persian domain terms are preserved as inline comments; the persisted member
names are ASCII and identical to their stored values so that the PostgreSQL
``ENUM`` types created by Alembic always match the ORM definition.

Persian term legend used across this package::

    حقیقی   -> INDIVIDUAL
    حقوقی   -> CORPORATE
    دولتی   -> GOVERNMENTAL
    برنزی   -> BRONZE
    نقره‌ای  -> SILVER
    طلایی   -> GOLD
    پلاتین  -> PLATINUM
    فعال    -> ACTIVE
    غیرفعال -> INACTIVE
    مسدود   -> BLOCKED
"""

from __future__ import annotations

from enum import StrEnum


class CustomerType(StrEnum):
    """Legal nature of a customer record."""

    INDIVIDUAL = "INDIVIDUAL"  # حقیقی
    CORPORATE = "CORPORATE"  # حقوقی
    GOVERNMENTAL = "GOVERNMENTAL"  # دولتی / سازمان دولتی


class CustomerTier(StrEnum):
    """Commercial service level of a customer."""

    BRONZE = "BRONZE"  # برنزی
    SILVER = "SILVER"  # نقره‌ای
    GOLD = "GOLD"  # طلایی
    PLATINUM = "PLATINUM"  # پلاتین


class CustomerStatus(StrEnum):
    """Operational lifecycle state of a customer record."""

    ACTIVE = "ACTIVE"  # فعال
    INACTIVE = "INACTIVE"  # غیرفعال
    BLOCKED = "BLOCKED"  # مسدود


class InteractionType(StrEnum):
    """Channel used for a customer interaction."""

    CALL = "CALL"  # تماس تلفنی
    MEETING = "MEETING"  # جلسه
    EMAIL = "EMAIL"  # ایمیل
    SUPPORT_TICKET = "SUPPORT_TICKET"  # تیکت پشتیبانی
    SITE_VISIT = "SITE_VISIT"  # بازدید از محل


class OpportunityStage(StrEnum):
    """Sales pipeline stage of an opportunity."""

    LEAD = "LEAD"  # سرنخ
    PROSPECT = "PROSPECT"  # ارزیابی نیاز
    PROPOSAL = "PROPOSAL"  # ارسال پیشنهاد / پیش‌فاکتور
    NEGOTIATION = "NEGOTIATION"  # مذاکره
    WON = "WON"  # بسته شده - موفق
    LOST = "LOST"  # بسته شده - ناموفق


class ContractStatus(StrEnum):
    """Lifecycle state of a customer contract."""

    DRAFT = "DRAFT"  # پیش‌نویس
    ACTIVE = "ACTIVE"  # فعال
    EXPIRED = "EXPIRED"  # منقضی
    TERMINATED = "TERMINATED"  # فسخ شده


__all__ = [
    "ContractStatus",
    "CustomerStatus",
    "CustomerTier",
    "CustomerType",
    "InteractionType",
    "OpportunityStage",
]
