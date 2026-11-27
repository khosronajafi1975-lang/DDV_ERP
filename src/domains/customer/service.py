import uuid
﻿# -*- coding: utf-8 -*-
"""
DDV_ERP - Industrial Continuous Delivery
CRM Domain: Customer Management Service
Location: src/domains/crm/customer/service.py
Complete Implementation. No summarization.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime


class CustomerService:
    """
    سرویس مدیریت مشتریان و شرکای تجاری
    ارائه‌دهنده عملیات CRUD، فیلترها و اعتبارسنجی‌های تجاری
    """

    # مخزن موقت در حافظه (جهت عملیات آفلاین یا تست پیش از اتصال کامل DB)
    _in_memory_repo: List[Dict[str, Any]] = [
        {
            "id": 1,
            "code": "CUST-1001",
            "name": "شرکت بین‌المللی پترو فراز",
            "type": "حقوقی",
            "national_id": "10103456789",
            "economic_code": "411234567891",
            "registration_number": "45892",
            "phone": "02188776655",
            "mobile": "09121112233",
            "email": "info@petrofaraz.com",
            "city": "تهران",
            "postal_code": "1998765432",
            "address": "تهران، خیابان ولیعصر، بالاتر از ظفر، برج پترو، طبقه ۷",
            "tier": "VIP",
            "industry": "نفت، گاز و پتروشیمی",
            "status": "فعال",
            "notes": "مشتری گرید A با سابقه ترخیص تجهیزات پالایشگاهی",
            "created_at": "2024-01-15T10:30:00",
        },
        {
            "id": 2,
            "code": "CUST-1002",
            "name": "صنایع سنگین فولاد ماهان",
            "type": "حقوقی",
            "national_id": "14005678901",
            "economic_code": "411567890123",
            "registration_number": "12304",
            "phone": "03133221100",
            "mobile": "09132223344",
            "email": "sales@mahansteel.ir",
            "city": "اصفهان",
            "postal_code": "8184512345",
            "address": "اصفهان، شهرک صنعتی رازی، فاز ۲، بلوار فولاد",
            "tier": "A",
            "industry": "صنایع فولاد و معادن",
            "status": "فعال",
            "notes": "تسویه حساب اعتباری ۴۵ روزه",
            "created_at": "2024-02-10T14:20:00",
        },
        {
            "id": 3,
            "code": "CUST-1003",
            "name": "محمدرضا سلطانی (تجهیزات صنعتی)",
            "type": "حقیقی",
            "national_id": "0078945612",
            "economic_code": "411987654321",
            "registration_number": "ص-۹۸۴۵",
            "phone": "02144556677",
            "mobile": "09123334455",
            "email": "m.soltani@gmail.com",
            "city": "تهران",
            "postal_code": "1345678901",
            "address": "تهران، میدان قزوین، خیابان کارگر جنوبی، پلاک ۱۱۸",
            "tier": "B",
            "industry": "تجهیزات و ماشین‌آلات سنگین",
            "status": "فعال",
            "notes": "خرید قطعات هیدرولیک و بلبرینگ به صورت نقد و اقساط",
            "created_at": "2024-03-01T09:15:00",
        },
    ]

    @classmethod
    def get_all(
        cls,
        search: str = "",
        customer_type: str = "ALL",
        tier: str = "ALL",
        status: str = "ALL",
    ) -> List[Dict[str, Any]]:
        """
        دریافت کلیه مشتریان بر اساس فیلترهای ارسالی
        """
        results = cls._in_memory_repo
        search_query = search.strip().lower()

        filtered: List[Dict[str, Any]] = []
        for c in results:
            # بررسی متن جستجو
            if search_query:
                match_name = search_query in str(c.get("name", "")).lower()
                match_code = search_query in str(c.get("code", "")).lower()
                match_nat = search_query in str(c.get("national_id", "")).lower()
                match_phone = search_query in str(c.get("phone", "")) or search_query in str(c.get("mobile", ""))
                if not (match_name or match_code or match_nat or match_phone):
                    continue

            # فیلتر نوع مشتری
            if customer_type != "ALL" and c.get("type") != customer_type:
                continue

            # فیلتر رتبه
            if tier != "ALL" and c.get("tier") != tier:
                continue

            # فیلتر وضعیت
            if status != "ALL" and c.get("status") != status:
                continue

            filtered.append(c)

        return filtered

    @classmethod
    def get_by_id(cls, customer_id: uuid.UUID) -> Optional[Dict[str, Any]]:
        """
        دریافت اطلاعات مشتری با شناسه اختصاصی ID
        """
        for item in cls._in_memory_repo:
            if item.get("id") == customer_id:
                return item
        return None

    @classmethod
    def get_by_national_id(cls, national_id: str) -> Optional[Dict[str, Any]]:
        """
        بررسی یکتا بودن شناسه یا کدملی مشتری
        """
        clean_nid = national_id.strip()
        for item in cls._in_memory_repo:
            if item.get("national_id") == clean_nid:
                return item
        return None

    @classmethod
    def create(cls, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        ثبت پرونده مشتری جدید به همراه اختصاص شناسه و کد سیستمی یکتا
        """
        # اعتبارسنجی اولیه شناسه ملی یکتا
        nat_id = payload.get("national_id", "").strip()
        if cls.get_by_national_id(nat_id):
            raise ValueError(f"مشتری با شناسه/کدملی '{nat_id}' قبلاً در سیستم ثبت شده است.")

        next_id = max([c["id"] for c in cls._in_memory_repo], default=0) + 1
        system_code = f"CUST-{1000 + next_id}"

        record: Dict[str, Any] = {
            "id": next_id,
            "code": system_code,
            "name": payload.get("name", "").strip(),
            "type": payload.get("type", "حقوقی"),
            "national_id": nat_id,
            "economic_code": payload.get("economic_code", "").strip(),
            "registration_number": payload.get("registration_number", "").strip(),
            "phone": payload.get("phone", "").strip(),
            "mobile": payload.get("mobile", "").strip(),
            "email": payload.get("email", "").strip(),
            "city": payload.get("city", "").strip(),
            "postal_code": payload.get("postal_code", "").strip(),
            "address": payload.get("address", "").strip(),
            "tier": payload.get("tier", "B"),
            "industry": payload.get("industry", "عمومی"),
            "status": payload.get("status", "فعال"),
            "notes": payload.get("notes", "").strip(),
            "created_at": datetime.now().isoformat(),
        }

        cls._in_memory_repo.append(record)
        return record

    @classmethod
    def update(cls, customer_id: uuid.UUID, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        به‌روزرسانی مشخصات مشتری موجود
        """
        record = cls.get_by_id(customer_id)
        if not record:
            raise ValueError(f"مشتری با شناسه {customer_id} یافت نشد.")

        # به‌روزرسانی فیلدها
        updatable_fields = [
            "name",
            "type",
            "economic_code",
            "registration_number",
            "phone",
            "mobile",
            "email",
            "city",
            "postal_code",
            "address",
            "tier",
            "industry",
            "status",
            "notes",
        ]

        for field in updatable_fields:
            if field in payload:
                record[field] = payload[field]

        record["updated_at"] = datetime.now().isoformat()
        return record

    @classmethod
    def delete(cls, customer_id: uuid.UUID) -> bool:
        """
        غیرفعال‌سازی نرم (Soft Delete) پرونده مشتری
        """
        record = cls.get_by_id(customer_id)
        if not record:
            return False
        record["status"] = "غیرفعال"
        record["updated_at"] = datetime.now().isoformat()
        return True


# نمونه آماده جهت استفاده ماژولار
customer_service = CustomerService()
