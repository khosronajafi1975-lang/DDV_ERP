"""Universal Declarative Base with UUIDv7 and Timestamps"""
from datetime import datetime, timezone
from typing import Optional
import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from src.core.identifiers import GUID, UUIDv7

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        sort_order=900
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        sort_order=901
    )

class AuditMixin(TimestampMixin):
    created_by: Mapped[Optional[str]] = mapped_column(sa.String(100), nullable=True, sort_order=902)
    updated_by: Mapped[Optional[str]] = mapped_column(sa.String(100), nullable=True, sort_order=903)

class EntityBase(Base, AuditMixin):
    __abstract__ = True

    id: Mapped[GUID] = mapped_column(
        GUID,
        primary_key=True,
        default=UUIDv7.generate,
        sort_order=-100
    )

    version: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        default=1
    )
