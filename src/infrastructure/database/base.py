"""Universal Declarative Base with UUIDv7, Timestamps, and Audit Governance"""

from datetime import datetime, timezone
from typing import Any, Optional

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from src.core.identifiers import GUID, UUIDv7


class Base(DeclarativeBase):
    """Canonical base for all DDV_ERP SQLAlchemy models."""

    def to_dict(self) -> dict[str, Any]:
        """Serialize model instance attributes to a dictionary."""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        sort_order=900,
        comment="Record creation timestamp (UTC)",
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        sort_order=901,
        comment="Record last update timestamp (UTC)",
    )


class AuditMixin(TimestampMixin):
    created_by: Mapped[Optional[str]] = mapped_column(
        sa.String(100), nullable=True, sort_order=902, comment="Audit user ID of creator"
    )
    updated_by: Mapped[Optional[str]] = mapped_column(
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
