# DG TMS — استعلام حمل و ثبت پرونده

- `src/domains/shipment/inquiry_service.py`: محاسبات مستقل UI، مدل رکورد و اعتبارسنجی.
- `src/presentation/views/shipping_inquiry_view.py`: فرم فارسی RTL قابل‌جاسازی در PySide6؛ سیگنال‌های `inquiry_saved` و `proforma_requested` برای اتصال به لایهٔ کاربرد.
- اجرای آزمون‌ها: `python -m unittest discover -s tests -v` از پوشهٔ پروژه.
- اجرای مستقل رابط (پس از نصب PySide6): `PYTHONPATH=src python -m presentation.views.shipping_inquiry_view`.

محاسبهٔ CBM برابر حاصل‌ضرب ابعاد سانتی‌متری، تعداد و تقسیم بر ۱٬۰۰۰٬۰۰۰ است. وزن حجمی هوایی ابعاد سانتی‌متری × تعداد ÷ ۶۰۰۰ است؛ سایر شیوه‌ها از قاعدهٔ درخواستی CBM × ۱۰۰۰ استفاده می‌کنند. وزن قابل شارژ بزرگ‌ترِ وزن ناخالص و حجمی است. این فرم رویداد ثبت/پیش‌فاکتور را منتشر می‌کند؛ ذخیره‌سازی پایگاه داده و تولید واقعی پیش‌فاکتور باید در لایهٔ کاربرد متصل شود.
