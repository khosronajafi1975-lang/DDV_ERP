"""
Cargo Goods Service Layer
D.D.Vala ERP - DG05 Cargo & Goods Management
Path: src/modules/dg05_cargo_goods/service.py
"""

from __future__ import annotations

import logging
from typing import List, Optional, Dict, Any
from src.modules.dg05_cargo_goods.repository import CargoGoodsRepository
from src.infrastructure.database.models.cargo_goods import CargoGoods

logger = logging.getLogger(__name__)

class CargoGoodsService:
    """Service layer for business logic and validation of cargo goods."""

    def __init__(self) -> None:
        pass

    def get_all_goods(self) -> List[CargoGoods]:
        """Retrieve all registered cargo goods."""
        try:
            return CargoGoodsRepository.get_all()
        except Exception as e:
            logger.error(f"Error fetching all cargo goods: {e}")
            raise

    def get_goods_by_code(self, goods_code: str) -> Optional[CargoGoods]:
        """Retrieve cargo goods by goods code."""
        try:
            return CargoGoodsRepository.get_by_code(goods_code)
        except Exception as e:
            logger.error(f"Error fetching cargo goods with code {goods_code}: {e}")
            raise

    def create_goods(self, data: Dict[str, Any]) -> CargoGoods:
        """Validate and create a new cargo goods record."""
        code = data.get("goods_code")
        if not code:
            raise ValueError("کد کالا (goods_code) الزامی است.")
        
        existing = CargoGoodsRepository.get_by_code(code)
        if existing:
            raise ValueError(f"کالایی با کد '{code}' از پیش ثبت شده است.")

        try:
            return CargoGoodsRepository.create(data)
        except Exception as e:
            logger.error(f"Error creating cargo goods: {e}")
            raise

    def update_goods(self, goods_code: str, data: Dict[str, Any]) -> Optional[CargoGoods]:
        """Validate and update existing cargo goods record."""
        goods = CargoGoodsRepository.get_by_code(goods_code)
        if not goods:
            raise ValueError("کالای مورد نظر جهت ویرایش یافت نشد.")

        try:
            return CargoGoodsRepository.update(goods_code, data)
        except Exception as e:
            logger.error(f"Error updating cargo goods code {goods_code}: {e}")
            raise

    def delete_goods(self, goods_code: str) -> bool:
        """Delete cargo goods record by goods code."""
        goods = CargoGoodsRepository.get_by_code(goods_code)
        if not goods:
            raise ValueError("کالای مورد نظر جهت حذف یافت نشد.")

        try:
            return CargoGoodsRepository.delete(goods_code)
        except Exception as e:
            logger.error(f"Error deleting cargo goods code {goods_code}: {e}")
            raise
