"""Static audit between the ORM metadata and the Alembic migration files.

The audit parses the ``op.create_table`` calls of every revision file with
the :mod:`ast` module (no migration is executed) and compares the result with
``Base.metadata``.  It is used

* by :func:`src.infrastructure.database.registry.register_models` to guarantee
  that every declared table has a migration, and
* by the verification tooling to report an exact table/column/primary-key
  diff.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from sqlalchemy import MetaData

#: Schema used by PostgreSQL when a table is created without an explicit one.
DEFAULT_SCHEMA = "public"


def project_root() -> Path:
    """Return the repository root (the parent of the ``src`` package)."""
    return Path(__file__).resolve().parents[3]


def default_versions_dir() -> Path:
    """Return the directory holding the Alembic revision files."""
    return project_root() / "alembic" / "versions"


def _literal(node: ast.AST) -> Any:
    """Evaluate a literal AST node, returning ``None`` when impossible."""
    try:
        return ast.literal_eval(node)
    except (ValueError, SyntaxError):
        return None


def _is_op_call(node: ast.AST, attribute: str) -> bool:
    """Return ``True`` when ``node`` is a call to ``op.<attribute>``."""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == attribute
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "op"
    )


def _primary_key_columns(call: ast.Call) -> set[str]:
    """Return the primary key columns declared by an ``op.create_table`` call.

    Both styles are supported: an explicit ``sa.PrimaryKeyConstraint(...)``
    and an inline ``sa.Column(..., primary_key=True)``.
    """
    columns: set[str] = set()
    for constraint in call.args[1:]:
        if not isinstance(constraint, ast.Call):
            continue
        if not isinstance(constraint.func, ast.Attribute):
            continue
        if constraint.func.attr == "PrimaryKeyConstraint":
            for argument in constraint.args:
                name = _literal(argument)
                if isinstance(name, str):
                    columns.add(name)
        elif constraint.func.attr == "Column":
            for keyword in constraint.keywords:
                if (
                    keyword.arg == "primary_key"
                    and isinstance(keyword.value, ast.Constant)
                    and keyword.value.value is True
                ):
                    columns |= _column_names(constraint)
    return columns


def _added_primary_keys(node: ast.Call) -> tuple[str, set[str]]:
    """Return ``(table_key, primary key columns)`` of an ``op.create_primary_key``.

    Incremental revisions may add a primary key to an already existing table;
    the audit has to take those calls into account as well.
    """
    if len(node.args) < 3:
        return "", set()
    table_name = _literal(node.args[1])
    if not isinstance(table_name, str):
        return "", set()
    schema: str | None = None
    for keyword in node.keywords:
        if keyword.arg == "schema":
            value = _literal(keyword.value)
            schema = value if isinstance(value, str) else None
    columns: set[str] = set()
    column_list = node.args[2]
    if isinstance(column_list, (ast.List, ast.Tuple)):
        for element in column_list.elts:
            name = _literal(element)
            if isinstance(name, str):
                columns.add(name)
    key = f"{schema}.{table_name}" if schema else table_name
    return key, columns


def _column_names(node: ast.AST) -> set[str]:
    """Extract the column names of a ``sa.Column(...)`` call."""
    if not isinstance(node, ast.Call):
        return set()
    if not (isinstance(node.func, ast.Attribute) and node.func.attr == "Column"):
        return set()
    if node.args:
        name = _literal(node.args[0])
        if isinstance(name, str):
            return {name}
    for keyword in node.keywords:
        if keyword.arg == "name":
            name = _literal(keyword.value)
            return {name} if isinstance(name, str) else set()
    return set()


def _collect_migration_structure(
    versions_dir: Path | None = None,
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Return the tables and the primary keys declared by the migration files."""
    directory = versions_dir or default_versions_dir()
    tables: dict[str, set[str]] = {}
    primary_keys: dict[str, set[str]] = {}

    if not directory.is_dir():
        return tables, primary_keys

    for revision in sorted(directory.glob("*.py")):
        tree = ast.parse(revision.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if not _is_op_call(node, "create_table"):
                continue
            if not isinstance(node, ast.Call) or not node.args:
                continue
            call: ast.Call = node
            table_name = _literal(call.args[0])
            if not isinstance(table_name, str):
                continue

            schema: str | None = None
            columns: set[str] = set()
            for keyword in call.keywords:
                if keyword.arg == "schema":
                    value = _literal(keyword.value)
                    schema = value if isinstance(value, str) else None
                elif keyword.arg == "columns" and isinstance(keyword.value, (ast.List, ast.Tuple)):
                    for element in keyword.value.elts:
                        if isinstance(element, ast.Call):
                            columns |= _column_names(element)
            for argument in call.args[1:]:
                if isinstance(argument, (ast.List, ast.Tuple)):
                    for element in argument.elts:
                        if isinstance(element, ast.Call):
                            columns |= _column_names(element)
                else:
                    columns |= _column_names(argument)

            key = f"{schema}.{table_name}" if schema else table_name
            tables.setdefault(key, set()).update(columns)
            primary_keys.setdefault(key, set()).update(_primary_key_columns(call))

        for node in ast.walk(tree):
            if not _is_op_call(node, "create_primary_key"):
                continue
            if not isinstance(node, ast.Call):
                continue
            key, columns = _added_primary_keys(node)
            if key:
                primary_keys.setdefault(key, set()).update(columns)
    return tables, primary_keys


def collect_migration_tables(
    versions_dir: Path | None = None,
) -> dict[str, set[str]]:
    """Return ``{table_key: {column names}}`` declared by the migration files.

    ``table_key`` follows the SQLAlchemy convention: ``"name"`` for the
    default schema and ``"schema.name"`` for schema-qualified tables.
    """
    tables, _ = _collect_migration_structure(versions_dir)
    return tables


def collect_migration_primary_keys(
    versions_dir: Path | None = None,
) -> dict[str, set[str]]:
    """Return ``{table_key: {primary key columns}}`` of the migration files."""
    _, primary_keys = _collect_migration_structure(versions_dir)
    return primary_keys


def collect_metadata_tables(
    metadata: MetaData,
) -> dict[str, set[str]]:
    """Return ``{table_key: {column names}}`` declared by the ORM metadata."""
    return {key: {column.name for column in table.columns} for key, table in metadata.tables.items()}


def collect_metadata_primary_keys(
    metadata: MetaData,
) -> dict[str, set[str]]:
    """Return ``{table_key: {primary key columns}}`` of the ORM metadata."""
    return {key: {column.name for column in table.primary_key.columns} for key, table in metadata.tables.items()}


def diff_metadata_against_migrations(
    metadata: MetaData,
    versions_dir: Path | None = None,
) -> dict[str, Any]:
    """Return a structured diff between the ORM metadata and the migrations."""
    metadata_tables = collect_metadata_tables(metadata)
    migration_tables = collect_migration_tables(versions_dir)
    metadata_pks = collect_metadata_primary_keys(metadata)
    migration_pks = collect_migration_primary_keys(versions_dir)

    missing_tables = sorted(set(metadata_tables) - set(migration_tables))
    orphan_tables = sorted(set(migration_tables) - set(metadata_tables))

    column_mismatches: list[dict[str, Any]] = []
    primary_key_mismatches: list[dict[str, Any]] = []
    for key in sorted(set(metadata_tables) & set(migration_tables)):
        orm_columns = metadata_tables[key]
        migration_columns = migration_tables[key]
        only_in_orm = sorted(orm_columns - migration_columns)
        only_in_migration = sorted(migration_columns - orm_columns)
        if only_in_orm or only_in_migration:
            column_mismatches.append(
                {
                    "table": key,
                    "only_in_orm": only_in_orm,
                    "only_in_migration": only_in_migration,
                }
            )

        orm_pk = metadata_pks.get(key, set())
        migration_pk = migration_pks.get(key, set())
        if orm_pk != migration_pk:
            primary_key_mismatches.append(
                {
                    "table": key,
                    "orm_primary_key": sorted(orm_pk),
                    "migration_primary_key": sorted(migration_pk),
                }
            )

    return {
        "missing_tables": missing_tables,
        "orphan_tables": orphan_tables,
        "column_mismatches": column_mismatches,
        "primary_key_mismatches": primary_key_mismatches,
        "metadata_tables": metadata_tables,
        "migration_tables": migration_tables,
    }


def verify_migration_coverage(
    metadata: MetaData,
    versions_dir: Path | None = None,
) -> list[str]:
    """Return the list of ORM tables that have no migration.

    An empty list means the schema is fully covered by Alembic.
    """
    return diff_metadata_against_migrations(metadata, versions_dir)["missing_tables"]


__all__ = [
    "DEFAULT_SCHEMA",
    "collect_metadata_primary_keys",
    "collect_metadata_tables",
    "collect_migration_primary_keys",
    "collect_migration_tables",
    "default_versions_dir",
    "diff_metadata_against_migrations",
    "project_root",
    "verify_migration_coverage",
]
