from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from .models import InquiryCase


class ShipmentRepository:
    """Persistence boundary; each mutating operation owns an atomic transaction."""

    def __init__(self, session_factory):
        self.session_factory = session_factory

    @contextmanager
    def transaction(self):
        session = self.session_factory()
        try:
            with session.begin():
                yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def create(self, case: InquiryCase) -> InquiryCase:
        with self.transaction() as s:
            s.add(case)
            s.flush()
            s.refresh(case)
            s.expunge(case)
            return case

    def get(self, case_id: int) -> Optional[InquiryCase]:
        with self.session_factory() as s:
            return s.scalar(
                select(InquiryCase)
                .options(
                    selectinload(InquiryCase.dimensions),
                    selectinload(InquiryCase.quote_lines),
                    selectinload(InquiryCase.attachments),
                )
                .where(InquiryCase.id == case_id)
            )

    def get_by_number(self, number: str) -> Optional[InquiryCase]:
        with self.session_factory() as s:
            return s.scalar(
                select(InquiryCase)
                .options(
                    selectinload(InquiryCase.dimensions),
                    selectinload(InquiryCase.quote_lines),
                    selectinload(InquiryCase.attachments),
                )
                .where(InquiryCase.inquiry_no == number)
            )

    def update(self, case_id: int, values: Dict[str, Any]) -> InquiryCase:
        allowed_fields = {
            "status", "priority", "transport_mode", "incoterm",
            "origin_country", "origin_city", "destination_country", "destination_city",
            "gross_weight", "cbm_total", "volumetric_weight", "chargeable_weight",
            "quote_total", "customer_name", "inquiry_no"
        }
        with self.transaction() as s:
            obj = s.get(InquiryCase, case_id)
            if obj is None:
                raise LookupError(f"Inquiry {case_id} not found")
            for key, value in values.items():
                if key in {"id", "created_at", "updated_at"}:
                    raise ValueError(f"Invalid field: {key}")
                if key not in allowed_fields and not hasattr(obj, key):
                    raise ValueError(f"Invalid field: {key}")
                setattr(obj, key, value)
            s.flush()
            s.refresh(obj)
            s.expunge(obj)
            return obj

    def delete(self, case_id: int) -> bool:
        with self.transaction() as s:
            obj = s.get(InquiryCase, case_id)
            if obj is None:
                return False
            s.delete(obj)
            return True

    def list(
        self,
        customer_name: Optional[str] = None,
        *,
        filters: Optional[Dict[str, Any]] = None,
        offset: int = 0,
        limit: int = 100
    ) -> List[InquiryCase]:
        merged_filters = dict(filters or {})
        if customer_name:
            merged_filters["customer_name"] = customer_name

        stmt = select(InquiryCase).options(
            selectinload(InquiryCase.dimensions),
            selectinload(InquiryCase.quote_lines),
        )
        for key, value in merged_filters.items():
            if key not in {"status", "priority", "customer_name", "transport_mode", "inquiry_no", "branch"}:
                raise ValueError(f"Unsupported filter: {key}")
            col = getattr(InquiryCase, key)
            stmt = stmt.where(col.contains(value) if key == "customer_name" else col == value)

        stmt = stmt.order_by(InquiryCase.id.desc()).offset(max(0, offset)).limit(min(max(1, limit), 500))
        with self.session_factory() as s:
            return list(s.scalars(stmt))

    def count(self, *, prefix: Optional[str] = None) -> int:
        stmt = select(func.count()).select_from(InquiryCase)
        if prefix:
            stmt = stmt.where(InquiryCase.inquiry_no.like(prefix + "%"))
        with self.session_factory() as s:
            return s.scalar(stmt) or 0
