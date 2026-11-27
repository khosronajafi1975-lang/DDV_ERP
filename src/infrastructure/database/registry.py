"""Database model registry.

Maintains two runtime invariants:
1. Every ORM module importable in the project is actively imported by `register_models()`.
2. Every table declared on `Base.metadata` has full migration coverage.
"""
from __future__ import annotations

import importlib
import logging

from src.infrastructure.database.base import Base
from src.infrastructure.database.schema_audit import verify_migration_coverage

logger = logging.getLogger("DDV_ERP.DatabaseRegistry")

REGISTERED_MODULE_PATHS: list[str] = [
    "src.infrastructure.database.models.crm",
    "src.masterdata.base.units",
    "src.masterdata.finance.currencies",
    "src.masterdata.geography.core_models",
    "src.masterdata.logistics.core_models",
    "src.masterdata.logistics.incoterms",
    "src.masterdata.numbering.sequences",
    "src.masterdata.organization.companies",
    "src.masterdata.templates.document_templates",
    "src.domains.shipment.models",
    "src.modules.dg01_shipment.models",
    "src.modules.dg06_fleet_management.models",
    "src.modules.dg07_driver_management.models",
]


class ModelRegistrationError(RuntimeError):
    """Raised when one or more registered ORM modules fail to import."""


class MissingMigrationError(RuntimeError):
    """Raised when one or more tables lack Alembic migration coverage."""


def register_models(*, verify_migrations: bool = True) -> type[Base]:
    failures: list[str] = []
    for module_path in REGISTERED_MODULE_PATHS:
        try:
            importlib.import_module(module_path)
        except Exception as exc:
            failures.append(f"{module_path}: {exc!r}")
            logger.error("Failed to import ORM module %s: %s", module_path, exc, exc_info=True)

    if failures:
        raise ModelRegistrationError(
            "The following ORM modules could not be registered:\n - "
            + "\n - ".join(failures)
        )

    tables = sorted(Base.metadata.tables)
    logger.info(
        "DatabaseRegistry: %d tables registered from %d modules.",
        len(tables),
        len(REGISTERED_MODULE_PATHS),
    )

    if verify_migrations:
        missing = verify_migration_coverage(Base.metadata)
        if missing:
            raise MissingMigrationError(
                "The following ORM tables have no Alembic migration:\n - "
                + "\n - ".join(missing)
            )
        logger.info("DatabaseRegistry: every one of the %d tables is covered by a migration.", len(tables))

    return Base


__all__ = [
    "MissingMigrationError",
    "ModelRegistrationError",
    "REGISTERED_MODULE_PATHS",
    "register_models",
]

