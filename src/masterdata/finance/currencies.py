"""Master Data — currency reference data (masterdata.md_currencies).

ISO 4217 currency reference table plus the Pydantic schema used by the
presentation layer.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class Currency(Base):
    """ISO 4217 currency reference data."""

    __tablename__ = "md_currencies"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    symbol: Mapped[str | None] = mapped_column(String(10))
    decimal_places: Mapped[int] = mapped_column(Integer, default=2)
    is_base: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class CurrencySchema(BaseModel):
    """Serialisation schema for :class:`Currency`."""

    model_config = ConfigDict(from_attributes=True)

    code: str = Field(..., min_length=3, max_length=3)
    name: str = Field(..., max_length=50)
    symbol: str | None = None
    decimal_places: int = 2
    is_base: bool = False
    is_active: bool = True


__all__ = ["Currency", "CurrencySchema"]
