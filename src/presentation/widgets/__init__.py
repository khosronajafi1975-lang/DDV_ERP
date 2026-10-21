# -*- coding: utf-8 -*-
"""کتابخانهٔ مشترک ویجت‌های Presentation.

این پکیج **تنها** محل تعریف ویجت‌های قابل‌استفادهٔ مجدد است. پیش از این، ۱۳
پیاده‌سازی جداگانه و تقریباً یکسان از «کارت KPI»، ۵ پیاده‌سازی از «نمودار دونات»
و ۴ پیاده‌سازی از «نمودار خطی» در فایل‌های مختلف پخش شده بود (قانون R9).

هر ویجت این پکیج باید:
  * بدون وابستگی مستقیم به ORM/DB باشد (قانون R4)،
  * از توکن‌های طراحی در :mod:`src.presentation.styles.theme` استفاده کند (قانون R7)،
  * تمام متن‌های قابل‌مشاهده را از لایهٔ ترجمه بگیرد (قانون R8).
"""

from __future__ import annotations

from src.presentation.widgets.error_view import ErrorView, ModuleLoadErrorView
from src.presentation.widgets.module_placeholder import ModulePlaceholderView

__all__ = [
    "ErrorView",
    "ModuleLoadErrorView",
    "ModulePlaceholderView",
]
