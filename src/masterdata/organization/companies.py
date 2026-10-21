"""Master Data — legal entities (masterdata.md_companies).

Company reference data with an optional self-referencing parent (group
structure) plus the Pydantic schema used by the presentation layer.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class Company(Base):
    """Legal entity reference data."""

    __tablename__ = "md_companies"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_local: Mapped[str | None] = mapped_column(String(200))
    tax_id: Mapped[str | None] = mapped_column(String(50))
    registration_no: Mapped[str | None] = mapped_column(String(50))
    is_group_parent: Mapped[bool] = mapped_column(Boolean, default=False)
    parent_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("masterdata.md_companies.id"), index=True, nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class CompanySchema(BaseModel):
    """Serialisation schema for :class:`Company`."""

    model_config = ConfigDict(from_attributes=True)

    code: str = Field(..., max_length=20)
    name_en: str = Field(..., max_length=200)
    name_local: str | None = None
    tax_id: str | None = None
    registration_no: str | None = None
    is_active: bool = True


__all__ = ["Company", "CompanySchema"]
