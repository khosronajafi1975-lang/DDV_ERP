# -*- coding: utf-8 -*-
class ShipmentService:
    def __init__(self):
        # شبیه‌سازی کش دیتابیس برای پاسخ‌دهی آنی
        self.master_customers = {
            "CUS-000245": {"name": "شرکت پیشرو تجارت پارس", "owner": "آریو پلیمر ایرانیان"},
            "CUS-000189": {"name": "پتروشیمی خلیج فارس", "owner": "صنایع شیمیایی ایران"},
            "CUS-000312": {"name": "بازرگانی بین‌المللی اروند", "owner": "فولاد آلیاژی یزد"}
        }

    def get_customer_by_code(self, code: str):
        return self.master_customers.get(code.strip().upper(), None)

    @staticmethod
    def calculate_cbm(length: float, width: float, height: float, count: int) -> tuple:
        """
        محاسبه مهندسی CBM و اوزان حجمی استاندارد IATA
        """
        unit_cbm = (length * width * height) / 1_000_000.0
        total_cbm = unit_cbm * count
        
        # وزن حجمی هوایی طبق استاندارد 1 CBM = 166.67 kg (تقسیم بر 6000)
        vol_weight_air = ((length * width * height) / 6000.0) * count
        
        # وزن حجمی زمینی طبق استاندارد 1 CBM = 333.33 kg
        vol_weight_road = total_cbm * 333.33
        
        return round(unit_cbm, 4), round(total_cbm, 4), round(vol_weight_air, 2), round(vol_weight_road, 2)

    def save_shipment(self, data: dict):
        if not data.get("customer_name"):
            raise ValueError("نام مشتری تعیین نشده است.")
        return {
            "success": True,
            "message": "پرونده حمل جدید با شماره SF-1404-00387 با موفقیت در پایگاه داده ثبت شد.",
            "file_no": "SF-1404-00387"
        }
