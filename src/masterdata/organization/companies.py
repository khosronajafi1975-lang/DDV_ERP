from typing import Optional
from sqlalchemy import String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.database.base import Base
from pydantic import BaseModel, Field, ConfigDict

class Company(Base):
    __tablename__ = "md_companies"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_local: Mapped[Optional[str]] = mapped_column(String(200))
    tax_id: Mapped[Optional[str]] = mapped_column(String(50))
    registration_no: Mapped[Optional[str]] = mapped_column(String(50))
    is_group_parent: Mapped[bool] = mapped_column(Boolean, default=False)
    parent_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("masterdata.md_companies.id"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class CompanySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str = Field(..., max_length=20)
    name_en: str = Field(..., max_length=200)
    name_local: Optional[str] = None
    tax_id: Optional[str] = None
    registration_no: Optional[str] = None
    is_active: bool = True
