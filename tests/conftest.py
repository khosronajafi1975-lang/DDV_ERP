"""Shared pytest fixtures.

The unit tests run against an in-memory SQLite database.  SQLite has no
schema support, therefore the ``masterdata`` schema is emulated by attaching
a second in-memory database under that name; this keeps the ORM metadata
usable (``masterdata.md_units``, ``masterdata.md_document_sequences``, ...)
without any production code change.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.domains.crm.customer.service import CustomerService  # noqa: E402
from src.domains.shipment.repository import ShipmentRepository  # noqa: E402
from src.infrastructure.database.base import Base  # noqa: E402
from src.infrastructure.repositories.crm_repository import (  # noqa: E402
    SqlCustomerRepository,
)

#: Document sequences used by the operational modules.
DOCUMENT_SEQUENCES = (
    ("INQUIRY", "INQ-", "", 6, 0, True),
    ("SHIPMENT_FILE", "SF-", "", 6, 0, True),
    ("CUSTOMER", "CUST-", "", 6, 0, True),
)


def _attach_masterdata_schema(dbapi_connection, _connection_record) -> None:
    """Attach an in-memory database under the ``masterdata`` schema name."""
    dbapi_connection.execute("ATTACH DATABASE ':memory:' AS masterdata")


@pytest.fixture(scope="function")
def sqlite_engine() -> Iterator[Engine]:
    """Provide an in-memory SQLite engine holding the full ORM schema."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    event.listen(engine, "connect", _attach_masterdata_schema)
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture(scope="function")
def db_session(sqlite_engine: Engine) -> Iterator[Session]:
    """Provide a session bound to the in-memory database."""
    factory = sessionmaker(bind=sqlite_engine, autocommit=False, autoflush=False)
    session = factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def session_factory(sqlite_engine: Engine) -> sessionmaker:
    """Provide a session factory bound to the in-memory database."""
    return sessionmaker(bind=sqlite_engine, autocommit=False, autoflush=False, expire_on_commit=False)


@pytest.fixture(scope="function")
def document_sequences(db_session: Session) -> None:
    """Seed the numbering sequences used by the operational modules."""
    for document_type, prefix, suffix, padding, current_value, is_active in DOCUMENT_SEQUENCES:
        db_session.execute(
            text(
                "INSERT INTO masterdata.md_document_sequences "
                "(document_type, prefix, suffix, padding, current_value, is_active) "
                "VALUES (:document_type, :prefix, :suffix, :padding, :current_value, :is_active)"
            ),
            {
                "document_type": document_type,
                "prefix": prefix,
                "suffix": suffix,
                "padding": padding,
                "current_value": current_value,
                "is_active": is_active,
            },
        )
    db_session.commit()


@pytest.fixture(scope="function")
def customer_repository(db_session: Session) -> SqlCustomerRepository:
    """Provide the SQLAlchemy customer repository."""
    return SqlCustomerRepository(session=db_session)


@pytest.fixture(scope="function")
def customer_service(customer_repository: SqlCustomerRepository) -> CustomerService:
    """Provide the customer application service."""
    return CustomerService(customer_repository)


@pytest.fixture(scope="function")
def shipment_repository(session_factory: sessionmaker) -> ShipmentRepository:
    """Provide the canonical shipment repository."""
    return ShipmentRepository(session_factory)
