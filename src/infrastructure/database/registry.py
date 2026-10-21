"""Database model registry.

The registry is the single place that knows which ORM modules belong to the
application.  Every entry must point at a module that really exists and
really declares ORM models; importing a broken module is a **hard error**,
never a silently skipped entry.

Two invariants are enforced on every call:

1. every module of :data:`REGISTERED_MODULE_PATHS` imports successfully;
2. every table declared in ``Base.metadata`` is covered by an Alembic
   migration (see :mod:`src.infrastructure.database.schema_audit`).
"""

from __future__ import annotations

import importlib
import logging

from src.infrastructure.database.base import Base
from src.infrastructure.database.schema_audit import verify_migration_coverage

logger = logging.getLogger("DDV_ERP.DatabaseRegistry")

#: Every module that declares ORM models.  The list mirrors the real tree.
REGISTERED_MODULE_PATHS: list[str] = [
    # Infrastructure — canonical CRM ORM
    "src.infrastructure.database.models.crm",
    # Master data — reference tables of the ``masterdata`` schema
    "src.masterdata.base.units",
    "src.masterdata.finance.currencies",
    "src.masterdata.geography.core_models",
    "src.masterdata.logistics.core_models",
    "src.masterdata.logistics.incoterms",
    "src.masterdata.numbering.sequences",
    "src.masterdata.organization.companies",
    "src.masterdata.templates.document_templates",
    # Operational aggregates
    "src.domains.shipment.models",
    "src.modules.dg01_shipment.models",
]


class ModelRegistrationError(RuntimeError):
    """Raised when one or more ORM modules could not be registered."""


class MissingMigrationError(RuntimeError):
    """Raised when an ORM table has no corresponding Alembic migration."""


def register_models(*, verify_migrations: bool = True) -> type[Base]:
    """Import every registered ORM module and return the shared ``Base``.

    Args:
        verify_migrations: when ``True`` (default) the ORM tables are
            compared against the Alembic revision files and a
            :class:`MissingMigrationError` is raised on any gap.  The
            ``alembic`` environment disables the check while generating a new
            revision, because the pending revision does not exist yet.

    Raises:
        ModelRegistrationError: when at least one module fails to import.
        MissingMigrationError: when an ORM table has no migration.
    """
    failures: list[str] = []
    for module_path in REGISTERED_MODULE_PATHS:
        try:
            importlib.import_module(module_path)
        except Exception as exc:  # noqa: BLE001 - collected and re-raised below
            failures.append(f"{module_path}: {exc!r}")
            logger.error("Failed to import model module '%s': %s", module_path, exc)

    if failures:
        message = "The following ORM modules could not be registered:\n - " + "\n - ".join(failures)
        raise ModelRegistrationError(message)

    tables = sorted(Base.metadata.tables)
    logger.info(
        "DatabaseRegistry: %d tables registered from %d modules.",
        len(tables),
        len(REGISTERED_MODULE_PATHS),
    )

    if verify_migrations:
        missing = verify_migration_coverage(Base.metadata)
        if missing:
            message = "The following ORM tables have no Alembic migration:\n - " + "\n - ".join(missing)
            raise MissingMigrationError(message)
        logger.info(
            "DatabaseRegistry: every one of the %d tables is covered by a migration.",
            len(tables),
        )

    return Base


__all__ = [
    "MissingMigrationError",
    "ModelRegistrationError",
    "REGISTERED_MODULE_PATHS",
    "register_models",
]
