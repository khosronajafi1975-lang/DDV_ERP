"""Shipment inquiry persistence boundary.

This module owns the **only** class named ``ShipmentRepository`` in the
codebase.  Every mutating operation runs inside its own atomic transaction;
read operations use a short-lived session.
"""

from __future__ import annotations

import builtins
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from src.domains.shipment.models import InquiryCase
from src.infrastructure.repositories.numbering_repository import (
    DocumentNumberGenerator,
)

#: Document type used for the inquiry business number.
INQUIRY_DOCUMENT_TYPE = "INQUIRY"


class ShipmentRepository:
    """Persistence boundary for the shipment inquiry aggregate."""

    def __init__(self, session_factory) -> None:
        """Bind the repository to a SQLAlchemy session factory."""
        self.session_factory = session_factory

    @contextmanager
    def transaction(self) -> Iterator[Session]:
        """Yield a session inside an atomic transaction."""
        session: Session = self.session_factory()
        try:
            with session.begin():
                yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def next_document_number(self, document_type: str) -> str:
        """Allocate the next document number in its own transaction."""
        with self.transaction() as session:
            return DocumentNumberGenerator(session).next_number(document_type)

    def create(self, case: InquiryCase, *, document_type: str | None = None) -> InquiryCase:
        """Persist an inquiry case.

        When ``document_type`` is given the business number is allocated
        inside the very same transaction, so a failed insert never consumes a
        number.
        """
        with self.transaction() as session:
            if document_type is not None:
                case.inquiry_number = DocumentNumberGenerator(session).next_number(document_type)
            session.add(case)
            session.flush()
            session.refresh(case)
            session.refresh(case, attribute_names=["cargo_dimensions", "quote_lines", "attachments"])
            session.expunge(case)
            return case

    def get(self, case_id: int) -> InquiryCase | None:
        """Return an inquiry case with its children, or ``None``."""
        with self.session_factory() as session:
            return session.scalar(
                select(InquiryCase)
                .options(
                    selectinload(InquiryCase.cargo_dimensions),
                    selectinload(InquiryCase.quote_lines),
                    selectinload(InquiryCase.attachments),
                )
                .where(InquiryCase.id == case_id)
            )

    def get_by_number(self, number: str) -> InquiryCase | None:
        """Return an inquiry case by its business number, or ``None``."""
        with self.session_factory() as session:
            return session.scalar(
                select(InquiryCase)
                .options(
                    selectinload(InquiryCase.cargo_dimensions),
                    selectinload(InquiryCase.quote_lines),
                    selectinload(InquiryCase.attachments),
                )
                .where(InquiryCase.inquiry_number == number)
            )

    def update(self, case_id: int, values: dict[str, Any]) -> InquiryCase:
        """Apply ``values`` to an inquiry case and persist them."""
        allowed_fields = {
            "status",
            "transport_mode",
            "cargo_type",
            "incoterm",
            "origin_country",
            "origin_city",
            "destination_country",
            "destination_city",
            "customer_id",
            "customer_name",
            "total_weight_kg",
            "total_volume_cbm",
            "volumetric_weight",
            "chargeable_weight",
            "quote_total",
            "target_price",
            "currency",
            "notes",
            "inquiry_number",
        }
        with self.transaction() as session:
            obj = session.get(InquiryCase, case_id)
            if obj is None:
                raise LookupError(f"Inquiry {case_id} not found")
            for key, value in values.items():
                if key in {"id", "created_at", "updated_at"}:
                    raise ValueError(f"Invalid field: {key}")
                if key not in allowed_fields:
                    raise ValueError(f"Invalid field: {key}")
                setattr(obj, key, value)
            session.flush()
            session.refresh(obj)
            session.expunge(obj)
            return obj

    def delete(self, case_id: int) -> bool:
        """Delete an inquiry case and its children."""
        with self.transaction() as session:
            obj = session.get(InquiryCase, case_id)
            if obj is None:
                return False
            session.delete(obj)
            return True

    def list(
        self,
        customer_name: str | None = None,
        *,
        filters: dict[str, Any] | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> builtins.list[InquiryCase]:
        """Return a filtered list of inquiry cases."""
        merged_filters = dict(filters or {})
        if customer_name:
            merged_filters["customer_name"] = customer_name

        stmt = select(InquiryCase).options(
            selectinload(InquiryCase.cargo_dimensions),
            selectinload(InquiryCase.quote_lines),
        )
        for key, value in merged_filters.items():
            if key not in {
                "status",
                "customer_name",
                "transport_mode",
                "inquiry_number",
                "cargo_type",
            }:
                raise ValueError(f"Unsupported filter: {key}")
            column = getattr(InquiryCase, key)
            stmt = stmt.where(column.contains(value) if key == "customer_name" else column == value)

        stmt = stmt.order_by(InquiryCase.id.desc()).offset(max(0, offset)).limit(min(max(1, limit), 500))
        with self.session_factory() as session:
            return list(session.scalars(stmt))

    def count(self, *, prefix: str | None = None) -> int:
        """Return the number of inquiry cases, optionally filtered by prefix."""
        stmt = select(func.count()).select_from(InquiryCase)
        if prefix:
            stmt = stmt.where(InquiryCase.inquiry_number.like(prefix + "%"))
        with self.session_factory() as session:
            return session.scalar(stmt) or 0


__all__ = ["INQUIRY_DOCUMENT_TYPE", "ShipmentRepository"]
