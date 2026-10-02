"""
Core logistics models for Master Data.
"""
from typing import Optional
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class HSCode(Base):
    __tablename__ = "hs_codes"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    description_en: Mapped[str] = mapped_column(String(500), nullable=False)
    description_fa: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    parent_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("masterdata.hs_codes.id"), nullable=True)

    parent: Mapped[Optional["HSCode"]] = relationship("HSCode", remote_side=[id], back_populates="children")
    children: Mapped[list["HSCode"]] = relationship("HSCode", back_populates="parent")
