"""تولید migration از روی metadata واقعی SQLAlchemy.

این ابزار تضمین می‌کند که migrationها **دقیقاً** با مدل‌های ORM منطبق باشند.
به‌جای نوشتن دستی DDL (که منبع اصلی ایرادهای درینگ در این پروژه بود)،
ستون‌ها، قیدها، ایندکس‌ها، کامنت‌ها و نوع‌های enum مستقیماً از
``Base.metadata`` استخراج می‌شوند.

کاربرد::

    python -m tools.generate_migration <revision_id> <down_revision> <table> [<table> ...]
    python -m tools.generate_migration <revision_id> <down_revision> masterdata.countries ...

نام جدول‌ها می‌تواند به‌صورت ``schema.table`` نوشته شود.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import sqlalchemy as sa  # noqa: E402
from sqlalchemy import Index, UniqueConstraint  # noqa: E402

from src.infrastructure.database.base import Base  # noqa: E402
from src.infrastructure.database.registry import register_models  # noqa: E402

TEMPLATE = '''"""{message}

Revision ID: {revision_id}
Revises: {down_revision}

این فایل **به‌صورت خودکار** از ``Base.metadata`` تولید شده است
(``python -m tools.generate_migration``). ستون‌ها، قیدها، ایندکس‌ها،
کامنت‌ها و نوع‌های enum دقیقاً با مدل‌های ORM منطبق‌اند؛ بنابراین drift بین
مدل و اسکیما ساختاراً ناممکن است.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = {revision_id!r}
down_revision: Union[str, None] = {down_revision!r}
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """{message}"""
{upgrade_body}


def downgrade() -> None:
    """برگشت به وضعیت قبل."""
{downgrade_body}
'''


def _column_literal(column) -> str:
    """یک ستون را به عبارت ``sa.Column(...)`` تبدیل می‌کند."""
    parts: list[str] = []
    col_type = column.type

    if isinstance(col_type, sa.Enum) and col_type.enum_class is not None:
        members = ", ".join(repr(member.value) for member in col_type.enum_class)
        # نوع enum پیش از ساخت جدول به‌صورت صریح ساخته می‌شود؛ بنابراین
        # در تعریف ستون create_type=False است تا از ساخت دوباره جلوگیری شود.
        parts.append(
            "postgresql.ENUM(\n"
            f"            {members},\n"
            f"            name={col_type.name!r},\n"
            "            create_type=False,\n"
            "        )"
        )
    else:
        # repr یک نوع SQLAlchemy یک عبارت سازندهٔ معتبر پایتون می‌دهد
        # (نمونه: ``String(length=50)`` یا ``DateTime(timezone=True)``).
        parts.append(f"sa.{col_type!r}")

    # کلید خارجی باید پیش از آرگومان‌های کلیدی بیاید.
    for fk in column.foreign_keys:
        parts.append(f"sa.ForeignKey({fk.target_fullname!r}, ondelete={fk.ondelete!r})")

    parts.append(f"name={column.name!r}")
    if column.primary_key:
        parts.append("primary_key=True")
        if column.autoincrement is False:
            parts.append("autoincrement=False")
    if not column.nullable:
        parts.append("nullable=False")
    # در SQLAlchemy 2.x، ``unique=True, index=True`` به‌معنای «ایندکس یکتا» است
    # (نه قید یکتا). اگر هر دو را در DDL بیاوریم، پایگاه داده یک قید یکتای
    # اضافه می‌گیرد که مدل آن را ندارد و autogenerate آن را «remove_constraint»
    # گزارش می‌کند.
    if column.unique and not column.index:
        parts.append("unique=True")
    if column.comment:
        parts.append(f"comment={column.comment!r}")
    return "sa.Column(\n            " + ",\n            ".join(parts) + ",\n        )"


def _index_literal(index: Index, schema: str | None = None) -> str:
    """یک ایندکس را به عبارت ``op.create_index(...)`` تبدیل می‌کند."""
    unique = ", unique=True" if index.unique else ""
    columns = ", ".join(repr(column.name) for column in index.columns)
    schema_kw = f", schema={schema!r}" if schema else ""
    return f"    op.create_index(op.f({index.name!r}), {index.table.name!r}, [{columns}]{unique}{schema_kw})"


def _table_constraints(table) -> list[str]:
    """قیدهای یکتای سطح جدول (غیر ستونی)."""
    lines: list[str] = []
    for constraint in table.constraints:
        if isinstance(constraint, UniqueConstraint) and not any(column.unique for column in constraint.columns):
            columns = ", ".join(repr(column.name) for column in constraint.columns)
            lines.append(f"        sa.UniqueConstraint({columns}),")
    return lines


def generate(
    revision_id: str,
    down_revision: str | None,
    table_names: list[str],
) -> str:
    """متن migration را برای جدول‌های داده‌شده تولید می‌کند."""
    register_models(verify_migrations=False)

    upgrade_lines: list[str] = []
    downgrade_lines: list[str] = []
    schemas: list[str] = []

    for qualified in table_names:
        if "." in qualified:
            schema, name = qualified.split(".", 1)
        else:
            schema, name = None, qualified
        table = Base.metadata.tables[qualified]
        if schema and schema not in schemas:
            schemas.append(schema)

        enum_types: dict[str, list[str]] = {}
        for column in table.columns:
            col_type = column.type
            if (
                isinstance(col_type, sa.Enum)
                and col_type.name
                and col_type.enum_class is not None
                and col_type.name not in enum_types
            ):
                enum_types[col_type.name] = [member.value for member in col_type.enum_class]

        for enum_name, members in enum_types.items():
            values = ", ".join(repr(value) for value in members)
            # نوع enum باید همراه با مقادیرش ساخته شود؛ ساخت نوع خالی و سپس
            # افزودن مقادیر در DDL ممکن نیست.
            upgrade_lines.append(
                f"    {enum_name}_type = postgresql.ENUM(\n"
                f"        {values},\n"
                f"        name={enum_name!r},\n"
                "        create_type=True,\n"
                "    )"
            )
            upgrade_lines.append(f"    {enum_name}_type.create(op.get_bind(), checkfirst=True)")

        columns = ",\n".join(_column_literal(column) for column in table.columns)
        constraints = "\n".join(_table_constraints(table))

        body = f"    op.create_table(\n        {name!r},\n{columns},\n"
        if constraints:
            body += constraints + "\n"
        if schema:
            body += f"        schema={schema!r},\n"
        body += "    )"
        upgrade_lines.append(body)

        for index in sorted(table.indexes, key=lambda item: item.name or ""):
            upgrade_lines.append(_index_literal(index, schema))

        schema_kw = f", schema={schema!r}" if schema else ""
        downgrade_lines.append(f"    op.drop_table({name!r}{schema_kw})")

    # ایجاد اسکیما در ابتدای upgrade و حذف آن در downgrade.
    for schema_name in schemas:
        upgrade_lines.insert(
            0,
            f'    op.execute("CREATE SCHEMA IF NOT EXISTS {schema_name}")',
        )
        downgrade_lines.append(f'    op.execute("DROP SCHEMA IF EXISTS {schema_name} CASCADE")')

    return TEMPLATE.format(
        message="create " + ", ".join(table_names),
        revision_id=revision_id,
        down_revision=down_revision,
        upgrade_body="\n".join(upgrade_lines),
        downgrade_body="\n".join(reversed(downgrade_lines)),
    )


def main(argv: list[str] | None = None) -> int:
    """نقطهٔ ورود ابزار."""
    args = list(argv if argv is not None else sys.argv[1:])
    if len(args) < 3:
        print(
            "usage: python -m tools.generate_migration <revision_id> <down_revision> <table> [<table> ...]",
            file=sys.stderr,
        )
        return 2

    revision_id, down_revision, table_names = args[0], args[1], args[2:]
    if down_revision.lower() in {"none", "null", ""}:
        down_revision = None
    content = generate(revision_id, down_revision, table_names)
    target = ROOT / "alembic" / "versions" / f"{revision_id}_generated.py"
    target.write_text(content, encoding="utf-8")
    print(f"written: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
