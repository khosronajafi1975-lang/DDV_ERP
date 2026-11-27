"""
DDV_ERP - Cargo & Goods Repository (DG05)
Path: src/modules/dg05_cargo_goods/repository.py
"""

from __future__ import annotations

from typing import List, Optional
from src.infrastructure.database.session import session_scope
from src.infrastructure.database.models.cargo_goods import CargoGoods


class CargoGoodsRepository:
    """مخزن داده برای مدیریت کالاها و انبارداری (DG05)"""

    @staticmethod
    def get_all() -> List[CargoGoods]:
        """دریافت لیست تمام کالاها از دیتابیس"""
        with session_scope() as session:
            return session.query(CargoGoods).all()

    @staticmethod
    def get_by_code(goods_code: str) -> Optional[CargoGoods]:
        """یافتن کالا بر اساس کد اختصاصی"""
        with session_scope() as session:
            return session.query(CargoGoods).filter_by(goods_code=goods_code).first()

    @staticmethod
    def create(data: dict) -> CargoGoods:
        """ثبت کالای جدید در دیتابیس"""
        with session_scope() as session:
            record = CargoGoods(**data)
            session.add(record)
            session.flush()
            session.refresh(record)
            return record

    @staticmethod
    def update(goods_code: str, data: dict) -> Optional[CargoGoods]:
        """ویرایش مشخصات کالای موجود بر اساس کد کالا"""
        with session_scope() as session:
            record = session.query(CargoGoods).filter_by(goods_code=goods_code).first()
            if record:
                for key, value in data.items():
                    setattr(record, key, value)
                session.flush()
                session.refresh(record)
            return record

    @staticmethod
    def delete(goods_code: str) -> bool:
        """حذف کالا بر اساس کد کالا"""
        with session_scope() as session:
            record = session.query(CargoGoods).filter_by(goods_code=goods_code).first()
            if record:
                session.delete(record)
                return True
            return False
