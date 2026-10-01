# G:\DDV_ERP\src\masterdata\base\units.py
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, Float
from src.infrastructure.database.base import Base

class MeasurementUnit(Base):
    __tablename__ = "md_units"
    __table_args__ = {"schema": "masterdata"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name_fa: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=True)
    unit_type: Mapped[str] = mapped_column(String(50), nullable=False)  # Weight, Volume, Length, Quantity
    base_conversion_rate: Mapped[float] = mapped_column(Float, default=1.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
