"""Customer application service.

The service depends exclusively on the
:class:`src.domains.crm.customer.models.CustomerRepository` protocol.  There
is no in-memory fallback, no seed data and no hidden state: every call either
persists through the repository or raises.
"""

from __future__ import annotations

import uuid
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any

from src.core.enums import CustomerStatus, CustomerTier, CustomerType
from src.domains.crm.customer.models import CustomerEntity, CustomerRepository


class CustomerValidationError(ValueError):
    """Raised when a customer payload violates a domain invariant."""


class CustomerService:
    """Use cases around the customer aggregate."""

    def __init__(self, repo: CustomerRepository) -> None:
        """Bind the service to a repository implementation."""
        self.repo = repo

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _require(payload: Mapping[str, Any], field: str) -> str:
        """Return a mandatory string field or raise a validation error."""
        value = payload.get(field)
        if value is None or not str(value).strip():
            raise CustomerValidationError(f"فیلد «{field}» الزامی است.")
        return str(value).strip()

    @staticmethod
    def _to_decimal(value: Any, field: str) -> Decimal:
        """Convert a value into a :class:`~decimal.Decimal` safely."""
        if value is None:
            return Decimal("0.00")
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError) as exc:
            raise CustomerValidationError(f"مقدار «{field}» عددی معتبر نیست.") from exc

    @staticmethod
    def _to_enum(enum_cls: Any, value: Any, default: Any) -> Any:
        """Coerce ``value`` into ``enum_cls``, falling back to ``default``."""
        if value is None:
            return default
        if isinstance(value, enum_cls):
            return value
        try:
            return enum_cls(str(value).strip().upper())
        except ValueError:
            return default

    # ------------------------------------------------------------------
    # Use cases
    # ------------------------------------------------------------------
    def create_customer(self, payload: Mapping[str, Any]) -> CustomerEntity:
        """Create and persist a customer.

        ``customer_code`` is mandatory unless it can be derived from the
        caller supplied ``code`` alias.
        """
        name = self._require(payload, "name")
        phone = self._require(payload, "phone")
        customer_code = payload.get("customer_code") or payload.get("code")
        if customer_code is None or not str(customer_code).strip():
            raise CustomerValidationError("فیلد «customer_code» الزامی است.")
        customer_code = str(customer_code).strip()

        national_id = payload.get("national_id")
        national_id = str(national_id).strip() if national_id else None
        if national_id and self.repo.get_by_national_id(national_id) is not None:
            raise CustomerValidationError(f"مشتری با شناسه ملی {national_id} قبلاً در سیستم ثبت شده است.")
        if self.repo.get_by_code(customer_code) is not None:
            raise CustomerValidationError(f"مشتری با کد {customer_code} قبلاً در سیستم ثبت شده است.")

        entity = CustomerEntity(
            customer_code=customer_code,
            name=name,
            company_name=payload.get("company_name"),
            customer_type=self._to_enum(CustomerType, payload.get("customer_type"), CustomerType.CORPORATE),
            tier=self._to_enum(CustomerTier, payload.get("tier"), CustomerTier.BRONZE),
            status=self._to_enum(CustomerStatus, payload.get("status"), CustomerStatus.ACTIVE),
            national_id=national_id,
            economic_code=payload.get("economic_code"),
            registration_number=payload.get("registration_number"),
            phone=phone,
            mobile=payload.get("mobile"),
            email=payload.get("email"),
            website=payload.get("website"),
            postal_code=payload.get("postal_code"),
            address=payload.get("address"),
            city=payload.get("city"),
            province=payload.get("province"),
            credit_limit=self._to_decimal(payload.get("credit_limit"), "credit_limit"),
            current_balance=self._to_decimal(payload.get("current_balance"), "current_balance"),
            notes=payload.get("notes"),
        )
        return self.repo.create(entity)

    def update_customer(self, customer_id: uuid.UUID, updates: Mapping[str, Any]) -> CustomerEntity:
        """Apply ``updates`` to an existing customer and persist them."""
        if self.repo.get_by_id(customer_id) is None:
            raise LookupError(f"مشتری با شناسه {customer_id} یافت نشد.")

        payload = dict(updates)
        if "national_id" in payload:
            national_id = payload["national_id"]
            national_id = str(national_id).strip() if national_id else None
            existing = self.repo.get_by_national_id(national_id) if national_id else None
            if existing is not None and existing.id != customer_id:
                raise CustomerValidationError(f"مشتری با شناسه ملی {national_id} قبلاً در سیستم ثبت شده است.")
            payload["national_id"] = national_id
        if "customer_type" in payload:
            payload["customer_type"] = self._to_enum(CustomerType, payload["customer_type"], CustomerType.CORPORATE)
        if "tier" in payload:
            payload["tier"] = self._to_enum(CustomerTier, payload["tier"], CustomerTier.BRONZE)
        if "status" in payload:
            payload["status"] = self._to_enum(CustomerStatus, payload["status"], CustomerStatus.ACTIVE)
        if "credit_limit" in payload:
            payload["credit_limit"] = self._to_decimal(payload["credit_limit"], "credit_limit")
        if "current_balance" in payload:
            payload["current_balance"] = self._to_decimal(payload["current_balance"], "current_balance")

        updated = self.repo.update(customer_id, payload)
        if updated is None:
            raise LookupError(f"مشتری با شناسه {customer_id} یافت نشد.")
        return updated

    def get_customer(self, customer_id: uuid.UUID) -> CustomerEntity | None:
        """Return a customer by id, or ``None``."""
        return self.repo.get_by_id(customer_id)

    def list_customers(
        self,
        *,
        search: str | None = None,
        customer_type: CustomerType | None = None,
        tier: CustomerTier | None = None,
        status: CustomerStatus | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[CustomerEntity]:
        """Return a filtered list of customers."""
        return self.repo.list_customers(
            search=search,
            customer_type=customer_type,
            tier=tier,
            status=status,
            limit=limit,
            offset=offset,
        )

    def deactivate_customer(self, customer_id: uuid.UUID) -> bool:
        """Soft-delete a customer."""
        return self.repo.soft_delete(customer_id)


__all__ = ["CustomerService", "CustomerValidationError"]
