from typing import Optional
from sqlalchemy import String, Boolean, Numeric, Integer
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.database.base import Base
from pydantic import BaseModel, Field, ConfigDict

class Currency(Base):
    __tablename__ = "md_currencies"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, index=True, nullable=False)  # ISO 4217
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    symbol: Mapped[Optional[str]] = mapped_column(String(10))
    decimal_places: Mapped[int] = mapped_column(Integer, default=2)
    is_base: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class CurrencySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    code: str = Field(..., min_length=3, max_length=3)
    name: str = Field(..., max_length=50)
    symbol: Optional[str] = None
    decimal_places: int = 2
    is_base: bool = False
    is_active: bool = True
