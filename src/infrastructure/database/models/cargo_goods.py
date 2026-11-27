import uuid
"""
DDV_ERP - Cargo & Goods Database Model (DG05)
Path: src/infrastructure/database/models/cargo_goods.py
"""

from __future__ import annotations

from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from src.infrastructure.database import Base, AuditMixin
from src.infrastructure.database.base import GUID, UUIDv7


class CargoGoods(Base, AuditMixin):
    """مدل دیتابیس برای کالاها و انبارداری (DG05)"""
    __tablename__ = "dg05_cargo_goods"

    id = Column(GUID(), primary_key=True, default=UUIDv7.generate)
    version = Column(Integer, nullable=False, default=1)
    goods_code = Column(String(50), unique=True, nullable=False, index=True)      # کد کالا
    goods_name = Column(String(255), nullable=False, index=True)                  # نام کالا
    hs_code = Column(String(20), nullable=True, index=True)                       # کد تعرفه (HS Code)
    goods_category = Column(String(100), nullable=True)                          # دسته‌بندی کالا
    packaging_type = Column(String(50), nullable=True)                           # نوع بسته‌بندی (پالت، کارتن، فله و...)
    unit_of_measure = Column(String(30), default="کیلوگرم")                       # واحد سنجش
    unit_weight = Column(Float, default=0.0)                                     # وزن واحد (کیلوگرم)
    volume_cbm = Column(Float, default=0.0)                                      # حجم بر حسب متر مکعب
    is_hazardous = Column(Boolean, default=False)                                # آیا کالای خطرناک است؟ (DG)
    hazard_class = Column(String(50), nullable=True)                             # کلاس خطر (IMO / ADR)
    temperature_control = Column(String(50), nullable=True)                      # شرایط دمایی (یخچالی/عادی)
    description = Column(Text, nullable=True)                                     # توضیحات تکمیلی
    status = Column(String(30), default="فعال")                                   # وضعیت کالا (فعال/غیرفعال)

    def to_dict(self) -> dict:
        """تبدیل نمونه مدل به دیکشنری جهت استفاده در لایه پویای ویو"""
        return {
            "id": self.id,
            "goods_code": self.goods_code,
            "goods_name": self.goods_name,
            "hs_code": self.hs_code or "-",
            "goods_category": self.goods_category or "-",
            "packaging_type": self.packaging_type or "-",
            "unit_of_measure": self.unit_of_measure or "-",
            "unit_weight": self.unit_weight,
            "volume_cbm": self.volume_cbm,
            "is_hazardous": "بله" if self.is_hazardous else "خیر",
            "hazard_class": self.hazard_class or "-",
            "temperature_control": self.temperature_control or "عادی",
            "status": self.status or "فعال",
            "description": self.description or ""
        }
