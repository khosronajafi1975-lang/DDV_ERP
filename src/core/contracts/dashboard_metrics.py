"""قرارداد داده‌های داشبورد — منبع واحد حقیقت برای لایهٔ Presentation.

پیش از این، هر داشبورد اعداد خودش را به‌صورت literal نگه می‌داشت. نتیجه،
سه کتاب مالی متناقض در سه داشبورد مختلف بود (درآمد ۵۸.۴۹ میلیارد در dg21،
۲۴۵.۷۸ میلیارد در dg14 و ۱,۲۴۵.۸ میلیارد در داشبورد اصلی) و چهار «امروز»
متفاوت. این ماژول قرارداد مشترکی تعریف می‌کند که همهٔ داشبوردها از آن
پیروی می‌کنند.

قانون R5: سامانه هرگز عدد ساختگی نمایش نمی‌دهد. اگر داده‌ای در پایگاه داده
نباشد، ``DashboardSnapshot.has_data`` برابر ``False`` می‌شود و داشبورد باید
حالت خالی (``EmptyState``) نشان دهد.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Protocol, runtime_checkable

__all__ = [
    "MetricTrend",
    "MetricPoint",
    "DashboardSnapshot",
    "DashboardMetricsProvider",
    "NO_DATA_AVAILABLE",
]


class MetricTrend(StrEnum):
    """جهت روند یک شاخص."""

    NEUTRAL = "neutral"
    UP = "up"
    DOWN = "down"


@dataclass(frozen=True)
class MetricPoint:
    """یک شاخص قابل‌نمایش در داشبورد."""

    key: str
    label: str
    value: str
    unit: str = ""
    trend_text: str = ""
    trend: MetricTrend = MetricTrend.NEUTRAL


@dataclass(frozen=True)
class DashboardSnapshot:
    """وضعیت داده‌های یک داشبورد در یک لحظه."""

    module_code: str
    metrics: tuple[MetricPoint, ...] = ()
    has_data: bool = False
    generated_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    unavailable_reason: str = ""

    def metric(self, key: str) -> MetricPoint | None:
        """یک شاخص را با کلیدش برمی‌گرداند (در صورت وجود)."""
        for item in self.metrics:
            if item.key == key:
                return item
        return None


#: پیام استاندارد برای داشبوردی که داده‌ای برای نمایش ندارد.
NO_DATA_AVAILABLE = "داده‌ای برای نمایش وجود ندارد"


@runtime_checkable
class DashboardMetricsProvider(Protocol):
    """قرارداد ارائه‌دهندهٔ دادهٔ داشبورد."""

    def snapshot(self, module_code: str) -> DashboardSnapshot:
        """وضعیت داده‌های داشبورد ماژول مشخص‌شده را برمی‌گرداند."""
        ...
