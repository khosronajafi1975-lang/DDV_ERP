from __future__ import annotations

from typing import Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class HSCode(Base):
    __tablename__ = "hs_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parent_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("hs_codes.id"),
        nullable=True,
        index=True,
    )

    parent: Mapped[Optional["HSCode"]] = relationship(
        "HSCode",
        remote_side="HSCode.id",
        backref="children",
    )


__all__ = ["HSCode"]
