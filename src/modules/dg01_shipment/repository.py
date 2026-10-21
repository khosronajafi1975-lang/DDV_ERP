class ShipmentRepository:
    def __init__(self, db_session=None):
        self.session = db_session

    def save_case(self, case_data: dict):
        # ذخیره‌سازی در پایگاه داده (یا شبیه‌سازی تراکنش)
        # در نسخه تولیدی متصل به Session اصلی دیتابیس خواهد بود
        return {"status": "success", "message": "پرونده با موفقیت در پایگاه داده ثبت شد.", "tracking_code": "SH-1403-0828"}
