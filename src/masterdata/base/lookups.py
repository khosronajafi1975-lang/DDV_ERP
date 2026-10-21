"""Abstract base for master-data lookup tables.

``LookupBase`` provides the structural skeleton shared by every simple
reference table (code, Persian/English name, description, activation flag,
display order and audit columns).  It declares no table of its own and
therefore never appears in the database schema.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class LookupBase(Base):
    """Abstract structural base for master-data lookup tables."""

    __abstract__ = True

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, init=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name_fa: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(200), nullable=True, default=None)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True, default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        init=False,
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
        default=None,
        init=False,
    )
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    updated_by: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)


__all__ = ["LookupBase"]
