"""Universal Declarative Base with UUIDv7, Timestamps, and Audit Governance"""

from datetime import UTC, datetime
from typing import Any

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from src.core.identifiers import GUID, UUIDv7

#: قرارداد نام‌گذاری قطعی قیدها.
#:
#: بدون این قرارداد، قیدهای ``unique=True`` در سطح ستون نام قطعی ندارند و
#: ``alembic check`` نمی‌تواند آن‌ها را با قیدهای موجود در پایگاه داده تطبیق
#: دهد و به اشتباه «remove_constraint» پیشنهاد می‌کند.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Canonical base for all DDV_ERP SQLAlchemy models."""

    metadata = sa.MetaData(naming_convention=NAMING_CONVENTION)

    def to_dict(self) -> dict[str, Any]:
        """Serialize model instance attributes to a dictionary."""
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        sort_order=900,
        comment="Record creation timestamp (UTC)",
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        sort_order=901,
        comment="Record last update timestamp (UTC)",
    )


class AuditMixin(TimestampMixin):
    created_by: Mapped[str | None] = mapped_column(
        sa.String(100), nullable=True, sort_order=902, comment="Audit user ID of creator"
    )
    updated_by: Mapped[str | None] = mapped_column(
        sa.String(100), nullable=True, sort_order=903, comment="Audit user ID of modifier"
    )
    is_active: Mapped[bool] = mapped_column(
        sa.Boolean,
        default=True,
        nullable=False,
        sort_order=904,
        comment="Record operational state flag",
    )
    is_deleted: Mapped[bool] = mapped_column(
        sa.Boolean,
        default=False,
        nullable=False,
        sort_order=905,
        comment="Soft-delete audit flag (Hard delete strictly prohibited)",
    )


class EntityBase(Base, AuditMixin):
    """Abstract entity base enforcing UUIDv7, versioning, and full audit trail."""

    __abstract__ = True

    id: Mapped[GUID] = mapped_column(
        GUID,
        primary_key=True,
        default=UUIDv7.generate,
        sort_order=-100,
        comment="Time-ordered primary identifier (UUIDv7)",
    )

    version: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        default=1,
        comment="Optimistic locking version counter",
    )
