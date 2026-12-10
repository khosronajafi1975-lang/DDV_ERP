"""کتابخانهٔ مشترک ویجت‌های Presentation.

این پکیج **تنها** محل تعریف ویجت‌های قابل‌استفادهٔ مجدد است. پیش از این، ۱۳
پیاده‌سازی جداگانه و تقریباً یکسان از «کارت KPI»، ۵ پیاده‌سازی از «نمودار دونات»
و ۴ پیاده‌سازی از «نمودار خطی» در فایل‌های مختلف پخش شده بود (قانون R9).

هر ویجت این پکیج باید:
  * بدون وابستگی مستقیم به ORM/DB باشد (قانون R4)،
  * از توکن‌های طراحی در :mod:`src.presentation.styles.theme` استفاده کند (قانون R7)،
  * رفتار درست در حالت‌های مرزی (اندازهٔ صفر، دادهٔ ناقص) را تضمین کند.
"""

from __future__ import annotations

from src.presentation.widgets.charts import (
    ChartSeries,
    DonutChart,
    HorizontalBarChart,
    LineChart,
)
from src.presentation.widgets.date_picker import DateField
from src.presentation.widgets.empty_state import EmptyState
from src.presentation.widgets.error_view import ErrorView, ModuleLoadErrorView
from src.presentation.widgets.icons import ChevronIcon
from src.presentation.widgets.kpi_card import KpiCard, KpiTrend
from src.presentation.widgets.module_placeholder import ModulePlaceholderView
from src.presentation.widgets.section_card import SectionCard

__all__ = [
    "ChartSeries",
    "ChevronIcon",
    "DateField",
    "DonutChart",
    "EmptyState",
    "ErrorView",
    "HorizontalBarChart",
    "KpiCard",
    "KpiTrend",
    "LineChart",
    "ModuleLoadErrorView",
    "ModulePlaceholderView",
    "SectionCard",
]
