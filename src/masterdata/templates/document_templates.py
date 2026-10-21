"""Master Data — document templates (masterdata.md_document_templates).

Reusable document layout templates plus the Pydantic schema used by the
presentation layer.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class DocumentTemplate(Base):
    """Reusable document template reference data."""

    __tablename__ = "md_document_templates"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    content_html: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(10), default="1.0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class TemplateSchema(BaseModel):
    """Serialisation schema for :class:`DocumentTemplate`."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    content_html: str
    version: str = "1.0"


__all__ = ["DocumentTemplate", "TemplateSchema"]
