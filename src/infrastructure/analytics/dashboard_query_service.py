"""پیاده‌سازی پیکربندی‌شدهٔ لایهٔ تحلیل برای داشبوردهای DG.

این سرویس **تنها** منبع دادهٔ داشبوردهای Presentation است. هیچ داشبوردی
نباید مستقیماً به پایگاه داده یا ORM وابسته باشد (قانون R4) و هیچ داشبوردی
نباید عدد ثابتی نمایش دهد (قانون R5).

رفتار:
* اگر پایگاه داده در دسترس نباشد یا جدول موردنیاز وجود نداشته باشد، یک
  ``DashboardSnapshot`` با ``has_data=False`` و دلیل مشخص برگردانده می‌شود.
* اگر جدول وجود داشته باشد ولی خالی باشد، همان وضعیت با دلیل «رکوردی ثبت
  نشده است» برگردانده می‌شود.
* هیچ استثنایی از این سرویس به UI نشت نمی‌کند.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from src.core.contracts.dashboard_metrics import (
    DashboardSnapshot,
    MetricPoint,
)

logger = logging.getLogger("DDV_ERP.Analytics.DashboardQueryService")

__all__ = ["DashboardQueryService"]


class DashboardQueryService:
    """تولید وضعیت دادهٔ داشبوردها از پایگاه داده واقعی."""

    def __init__(self, engine_factory: Callable[[], Engine]) -> None:
        """
        Parameters
        ----------
        engine_factory:
            تابعی که موتور SQLAlchemy را برمی‌گرداند. (تزریق وابستگی به‌جای
            ساخت مستقیم، تا تست‌ها بتوانند موتور موقت بدهند.)
        """
        self._engine_factory = engine_factory

    # ------------------------------------------------------------------
    # API عمومی
    # ------------------------------------------------------------------
    def snapshot(self, module_code: str) -> DashboardSnapshot:
        """وضعیت داده‌های داشبورد ماژول را برمی‌گرداند."""
        try:
            engine = self._engine_factory()
        except Exception as exc:  # noqa: BLE001 - UI نباید با خطای DB متوقف شود
            logger.warning("دسترسی به پایگاه داده برای داشبورد %s ممکن نشد: %s", module_code, exc)
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason="پایگاه داده در دسترس نیست.",
            )

        try:
            available = self._available_tables(engine)
            builder = self._BUILDERS.get(module_code)
            if builder is None:
                return DashboardSnapshot(
                    module_code=module_code,
                    has_data=False,
                    unavailable_reason=("این ماژول در مرحلهٔ جاری، مدل دادهٔ عملیاتی ندارد."),
                )
            return builder(self, engine, available, module_code)
        except Exception as exc:  # noqa: BLE001 - خطای داده نباید UI را متوقف کند
            logger.error("ساخت snapshot داشبورد %s ناموفق بود: %s", module_code, exc, exc_info=True)
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason="خطا در خواندن داده‌های داشبورد.",
            )

    # ------------------------------------------------------------------
    # کمکی‌ها
    # ------------------------------------------------------------------
    @staticmethod
    def _available_tables(engine: Engine) -> set[str]:
        """نام جدول‌های موجود در پایگاه داده (شامل نام اسکیما)."""
        inspector = inspect(engine)
        names: set[str] = set()
        for schema in inspector.get_schema_names():
            for table in inspector.get_table_names(schema=schema):
                names.add(f"{schema}.{table}")
                names.add(table)
        return names

    @staticmethod
    def _count(engine: Engine, table: str, schema: str = "public") -> int:
        """تعداد رکوردهای یک جدول."""
        qualified = f'"{schema}"."{table}"' if schema else f'"{table}"'
        with engine.connect() as connection:
            result = connection.execute(text(f"SELECT count(*) FROM {qualified}"))
            return int(result.scalar_one())

    @staticmethod
    def _scalar(engine: Engine, statement: str, default: float = 0.0) -> float:
        """اجرای یک پرس‌وجوی تک‌مقداری با مقدار پیش‌فرض در صورت خطا."""
        try:
            with engine.connect() as connection:
                return float(connection.execute(text(statement)).scalar_one())
        except Exception:  # noqa: BLE001 - نبودن ستون نباید داشبورد را بشکند
            return default

    # ------------------------------------------------------------------
    # سازنده‌های snapshot به ازای هر ماژول
    # ------------------------------------------------------------------
    def _snapshot_crm(
        self,
        engine: Engine,
        available: set[str],
        module_code: str,
    ) -> DashboardSnapshot:
        """شاخص‌های ماژول مشتریان (DG02)."""
        if "crm_customers" not in available:
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason="جدول مشتریان در پایگاه داده موجود نیست.",
            )

        total = self._count(engine, "crm_customers")
        if total == 0:
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason="هیچ مشتری‌ای ثبت نشده است.",
            )

        active = self._scalar(
            engine,
            'SELECT count(*) FROM "public"."crm_customers" WHERE "is_active" = true',
        )
        credit = self._scalar(
            engine,
            'SELECT COALESCE(sum("credit_limit"), 0) FROM "public"."crm_customers"',
        )
        month_start = (datetime.now(UTC) - timedelta(days=30)).isoformat()
        recent = self._scalar(
            engine,
            f'SELECT count(*) FROM "public"."crm_customers" WHERE "created_at" >= \'{month_start}\'',
        )

        metrics = (
            MetricPoint("customers_total", "کل مشتریان", f"{total:,}"),
            MetricPoint("customers_active", "مشتریان فعال", f"{int(active):,}"),
            MetricPoint("customers_recent", "مشتریان ۳۰ روز اخیر", f"{int(recent):,}"),
            MetricPoint(
                "customers_credit",
                "مجموع سقف اعتبار",
                f"{credit:,.0f}",
                unit="ریال",
            ),
        )
        return DashboardSnapshot(module_code=module_code, metrics=metrics, has_data=True)

    def _snapshot_shipment(
        self,
        engine: Engine,
        available: set[str],
        module_code: str,
    ) -> DashboardSnapshot:
        """شاخص‌های ماژول پرونده‌های حمل (DG01).

        ماژول DG01 دو جدول عملیاتیِ متفاوت دارد که نباید با هم اشتباه
        شوند:

        * ``dg01_shipment_cases`` — پروندهٔ حمل عملیاتی (همان جدولی که خودِ
          ماژول در آن ثبت می‌کند)؛
        * ``inquiry_cases`` — تجمیع استعلام/پیش‌فاکتور در لایهٔ دامنه.

        هر دو جداگانه گزارش می‌شوند تا شاخص‌ها با هم متناقض نشوند.
        """
        metrics: list[MetricPoint] = []
        has_any_table = False

        if "dg01_shipment_cases" in available:
            has_any_table = True
            total = self._count(engine, "dg01_shipment_cases")
            weight = self._scalar(
                engine,
                'SELECT COALESCE(sum(total_weight_kg), 0) FROM "public"."dg01_shipment_cases"',
            )
            metrics.append(MetricPoint("cases_total", "کل پرونده‌های حمل", f"{total:,}"))
            metrics.append(MetricPoint("cases_weight", "مجموع وزن (کیلوگرم)", f"{weight:,.0f}", unit="کیلوگرم"))

        if "inquiry_cases" in available:
            has_any_table = True
            total = self._count(engine, "inquiry_cases")
            volume = self._scalar(
                engine,
                'SELECT COALESCE(sum(total_volume_cbm), 0) FROM "public"."inquiry_cases"',
            )
            metrics.append(MetricPoint("inquiries_total", "کل استعلام‌ها", f"{total:,}"))
            metrics.append(MetricPoint("inquiries_volume", "مجموع حجم (CBM)", f"{volume:,.3f}", unit="CBM"))

        if not has_any_table:
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason="جدول پرونده‌های حمل در پایگاه داده موجود نیست.",
            )

        return DashboardSnapshot(module_code=module_code, metrics=tuple(metrics), has_data=True)

    def _snapshot_overview(
        self,
        engine: Engine,
        available: set[str],
        module_code: str,
    ) -> DashboardSnapshot:
        """نمای کلی سامانه (داشبورد اجرایی).

        شمارش‌ها مستقیماً از جداول موجود در پایگاه داده خوانده می‌شوند؛ هر
        جدولی که وجود نداشته باشد صرفاً از فهرست شاخص‌ها حذف می‌شود (و عدد
        ساختگی جایگزین نمی‌گردد).
        """
        metrics: list[MetricPoint] = []
        has_any_table = False

        if "crm_customers" in available:
            has_any_table = True
            total = self._count(engine, "crm_customers")
            active = self._scalar(
                engine,
                'SELECT count(*) FROM "public"."crm_customers" WHERE "is_active" = true',
            )
            metrics.append(MetricPoint("customers_total", "کل مشتریان", f"{total:,}"))
            metrics.append(MetricPoint("customers_active", "مشتریان فعال", f"{int(active):,}"))

        if "inquiry_cases" in available:
            has_any_table = True
            total = self._count(engine, "inquiry_cases")
            metrics.append(MetricPoint("cases_total", "کل پرونده‌های حمل", f"{total:,}"))

        if "countries" in available or "public.countries" in available:
            has_any_table = True
            schema = "masterdata" if "masterdata.countries" in available else "public"
            total = self._count(engine, "countries", schema=schema)
            metrics.append(MetricPoint("countries_total", "کشورهای تعریف‌شده", f"{total:,}"))

        if not has_any_table:
            return DashboardSnapshot(
                module_code=module_code,
                has_data=False,
                unavailable_reason=(
                    "هیچ جدول عملیاتی‌ای در پایگاه داده یافت نشد. مهاجرت‌ها را اعمال کنید: alembic upgrade head"
                ),
            )

        return DashboardSnapshot(module_code=module_code, metrics=tuple(metrics), has_data=True)

    _BUILDERS: dict[str, Callable[[DashboardQueryService, Engine, set[str], str], DashboardSnapshot]] = {
        "DG-MAIN": _snapshot_overview,
        "DG01": _snapshot_shipment,
        "DG02": _snapshot_crm,
    }
