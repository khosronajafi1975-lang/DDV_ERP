"""Master Data — document numbering sequences (masterdata.md_document_sequences).

The table stores one row per business document type.  It is the only source
of truth for generated document numbers (inquiry numbers, shipment file
numbers, customer codes, ...).

The *allocation* logic (transactional row lock and counter increment) lives
in :mod:`src.infrastructure.repositories.numbering_repository` so that this
module stays a pure structural definition.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class DocumentSequence(Base):
    """Numbering sequence of a single business document type."""

    __tablename__ = "md_document_sequences"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_type: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    prefix: Mapped[str] = mapped_column(String(10), nullable=False)
    suffix: Mapped[str] = mapped_column(String(10), default="")
    padding: Mapped[int] = mapped_column(Integer, default=6)
    current_value: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class SequenceSchema(BaseModel):
    """Serialisation schema for :class:`DocumentSequence`."""

    model_config = ConfigDict(from_attributes=True)

    document_type: str
    prefix: str
    padding: int = 6
    current_value: int = 0


__all__ = ["DocumentSequence", "SequenceSchema"]
