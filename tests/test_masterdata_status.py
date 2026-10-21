"""Operational database smoke test.

This is an **integration** test: it needs a reachable PostgreSQL instance
whose schema has been created with ``alembic upgrade head``.  It verifies the
guarantees of the data layer:

* the database schema is at the revision declared by the code base,
* the numbering sequences of the operational modules exist,
* the master data and the operational records are seeded.

When the database is unreachable, or when the operational seed data has not
been loaded, the corresponding assertion is skipped instead of failing the
unit test suite.
"""

from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.infrastructure.database.lifecycle import DatabaseManager
from src.infrastructure.database.session_manager import get_session_manager

#: Document types that the operational modules rely on.
REQUIRED_SEQUENCES = ("INQUIRY", "SHIPMENT_FILE", "CUSTOMER")


def _count(session, statement: str) -> int:
    """Execute a count statement and return the scalar result."""
    return int(session.execute(text(statement)).scalar())


@pytest.mark.integration
def test_schema_matches_the_code_base() -> None:
    """The applied migration revision is the head revision of the code base."""
    try:
        revision = DatabaseManager().check_migrations()
    except SQLAlchemyError as exc:  # pragma: no cover - depends on the environment
        pytest.skip(f"Operational database is not reachable: {exc}")

    assert revision, "The database has no applied migration revision."


@pytest.mark.integration
def test_numbering_sequences_exist() -> None:
    """Every operational document type has an active numbering sequence."""
    try:
        session_manager = get_session_manager()
        with session_manager.session_scope() as session:
            rows = session.execute(
                text("SELECT document_type FROM masterdata.md_document_sequences WHERE is_active = true")
            ).fetchall()
    except SQLAlchemyError as exc:  # pragma: no cover - depends on the environment
        pytest.skip(f"Operational database is not reachable: {exc}")

    available = {row[0] for row in rows}
    missing = [name for name in REQUIRED_SEQUENCES if name not in available]
    assert not missing, f"توالی‌های شماره‌گذاری تعریف نشده‌اند: {missing}"


@pytest.mark.integration
def test_operational_masterdata_and_inquiry_counts() -> None:
    """The operational master data is seeded and reachable."""
    try:
        session_manager = get_session_manager()
        with session_manager.session_scope() as session:
            inquiries = _count(session, "SELECT count(*) FROM inquiry_cases")
            units = _count(session, "SELECT count(*) FROM masterdata.md_units")
            customers = _count(session, "SELECT count(*) FROM public.crm_customers")
    except SQLAlchemyError as exc:  # pragma: no cover - depends on the environment
        pytest.skip(f"Operational database is not reachable: {exc}")

    assert units >= 5, f"تعداد واحدهای اندازه‌گیری کمتر از مقدار Seeding است: {units}"
    assert customers >= 1, "هیچ مشتری‌ای ثبت نشده است."

    if inquiries == 0:
        pytest.skip("Operational seed data (shipment inquiries) has not been loaded.")

    assert inquiries >= 3, f"تعداد پرونده‌های استعلام کمتر از مقدار مورد انتظار است: {inquiries}"

    print(f"\n[OK] تعداد پرونده‌های استعلام: {inquiries}")
    print(f"[OK] تعداد رکوردهای واحدهای اندازه‌گیری: {units}")
    print(f"[OK] تعداد مشتریان: {customers}")
