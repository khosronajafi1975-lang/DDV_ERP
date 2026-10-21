"""سرویس‌های تحلیلی و read-model سامانه.

این پکیج لایهٔ «خواندن» داده را برای داشبوردها و گزارش‌ها فراهم می‌کند. این
لایه هرگز داده‌ای نمی‌سازد و هرگز مقادیر پیش‌فرض ساختگی برنمی‌گرداند.
"""

from __future__ import annotations

from src.infrastructure.analytics.dashboard_query_service import DashboardQueryService

__all__ = ["DashboardQueryService"]
