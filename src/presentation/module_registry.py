# -*- coding: utf-8 -*-
"""رجیستری canonical ماژول‌های DG (Domain Groups).

این ماژول **تنها** منبع حقیقت نگاشت «کد ماژول ← مسیر پایتون ← نام کلاس ویو» است.
پیش از این، سه رجیستری رقیب و متناقض وجود داشت:

* ``src/presentation/main_window.py`` → ``OFFICIAL_MODULES`` (۲۱ از ۲۲ مسیر ناموجود)
* ``src/presentation/navigation_shell.py`` → ``MODULE_REGISTRY`` (متن فارسی خراب‌شده)
* ``src/presentation/sidebar.py`` → ``DEFAULT_MODULES_SPECS`` (تاکسونومی چهارم)

هر سه اکنون حذف شده‌اند و تنها همین رجیستری باقی مانده است؛ بنابراین افزودن،
جابه‌جایی یا حذف یک ماژول DG تنها در همین یک فایل انجام می‌شود.

قرارداد (Contract)
------------------
* ``code``       : شناسهٔ پایدار ماژول (``DG01`` ... ``DG21``) که در signalها استفاده می‌شود.
* ``title``      : عنوان فارسی نمایش‌داده‌شده در سایدبار.
* ``module_path``: مسیر کامل ماژول پایتون (نقطه‌گذاری‌شده).
* ``class_name`` : نام کلاس ویو در آن ماژول.

قاعدهٔ اعتبارسنجی: هر ویو باید ``QWidget`` باشد (نه ``QMainWindow``)، زیرا در
``QStackedWidget`` جاسازی می‌شود. این قاعده در :func:`validate_registry`
بررسی می‌شود.
"""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from typing import Dict, Tuple

from PySide6.QtWidgets import QMainWindow, QWidget

__all__ = [
    "ModuleEntry",
    "MAIN_MODULE",
    "MODULES",
    "MODULE_BY_CODE",
    "load_view_class",
    "validate_registry",
]


@dataclass(frozen=True)
class ModuleEntry:
    """یک ردیف از رجیستری ماژول‌های DG."""

    code: str
    title: str
    module_path: str
    class_name: str


#: ماژول پیش‌فرض که هنگام باز شدن برنامه نمایش داده می‌شود.
MAIN_MODULE = ModuleEntry(
    code="DG-MAIN",
    title="داشبورد اصلی",
    module_path="src.presentation.main_window",
    class_name="ExecutiveDashboardView",
)


#: تمام ماژول‌های DG به ترتیب شماره.
MODULES: Tuple[ModuleEntry, ...] = (
    ModuleEntry("DG01", "مدیریت پرونده‌های حمل", "src.modules.dg01_shipment.views", "ShipmentManagementView"),
    ModuleEntry(
        "DG02",
        "مدیریت مشتریان (CRM)",
        "src.modules.dg02_customer_management.presentation.views.dg02_dashboard_view",
        "DG02CustomerManagementView",
    ),
    ModuleEntry(
        "DG03",
        "مدیریت شرکا و نمایندگان",
        "src.modules.dg03_partners_agents.presentation.views.dg03_dashboard_view",
        "DG03PartnersAgentsView",
    ),
    ModuleEntry(
        "DG04",
        "مدیریت حمل‌ونقل",
        "src.modules.dg04_transport_logistics.presentation.views.dg04_dashboard_view",
        "DG04TransportLogisticsView",
    ),
    ModuleEntry(
        "DG05",
        "مدیریت کالا",
        "src.modules.dg05_cargo_goods.presentation.views.dg05_dashboard_view",
        "DG05CargoGoodsView",
    ),
    ModuleEntry(
        "DG06",
        "مدیریت ناوگان",
        "src.modules.dg06_fleet_management.presentation.views.dg06_dashboard_view",
        "DG06FleetManagementView",
    ),
    ModuleEntry(
        "DG07",
        "مدیریت رانندگان",
        "src.modules.dg07_driver_management.presentation.views.dg07_dashboard_view",
        "DG07DriverManagementView",
    ),
    ModuleEntry(
        "DG08",
        "مدیریت گمرک و ترخیص",
        "src.modules.dg08_customs_clearance.presentation.views.dg08_dashboard_view",
        "DG08CustomsClearanceView",
    ),
    ModuleEntry(
        "DG09",
        "مدیریت اسناد و مکاتبات",
        "src.modules.dg09_documents_correspondence.presentation.views.dg09_dashboard_view",
        "DG09DocumentsCorrespondenceView",
    ),
    ModuleEntry(
        "DG10",
        "مدیریت مالی و حسابداری",
        "src.modules.dg10_financial_accounting.presentation.views.dg10_dashboard_view",
        "DG10FinancialAccountingView",
    ),
    ModuleEntry(
        "DG11",
        "مدیریت خزانه‌داری",
        "src.modules.dg11_treasury_management.presentation.views.dg11_dashboard_view",
        "DG11TreasuryView",
    ),
    ModuleEntry(
        "DG12",
        "مدیریت بانک و ارز",
        "src.modules.dg12_bank_and_currency.presentation.views.dg12_dashboard_view",
        "DG12BankCurrencyView",
    ),
    ModuleEntry(
        "DG13",
        "مدیریت گزارشات",
        "src.modules.dg13_reports_management.presentation.views.dg13_dashboard_view",
        "DG13ReportsView",
    ),
    ModuleEntry(
        "DG14",
        "مدیریت هوش تجاری (BI)",
        "src.modules.dg14_bi_management.presentation.views.dg14_dashboard_view",
        "DG14BIView",
    ),
    ModuleEntry(
        "DG15",
        "مدیریت رهگیری محموله",
        "src.modules.dg15_tracking_management.presentation.views.dg15_dashboard_view",
        "DG15DashboardView",
    ),
    ModuleEntry(
        "DG16",
        "مدیریت اعلان‌ها و وظایف",
        "src.modules.dg16_notifications_tasks.presentation.views.dg16_dashboard_view",
        "DG16NotificationsTasksDashboardView",
    ),
    ModuleEntry(
        "DG17",
        "مدیریت جستجوگرها",
        "src.modules.dg17_search_management.presentation.views.dg17_dashboard_view",
        "DG17SearchManagementDashboardView",
    ),
    ModuleEntry(
        "DG18",
        "مدیریت سطوح دسترسی",
        "src.modules.dg18_access_management.presentation.views.dg18_dashboard_view",
        "DG18AccessManagementDashboardView",
    ),
    ModuleEntry(
        "DG19",
        "مدیریت تنظیمات سیستم",
        "src.modules.dg19_system_settings.presentation.views.dg19_dashboard_view",
        "DG19SystemSettingsDashboardView",
    ),
    ModuleEntry(
        "DG20",
        "مدیریت روابط خارجی",
        "src.modules.dg20_foreign_relations.presentation.views.dg20_dashboard_view",
        "DG20ForeignRelationsDashboardView",
    ),
    ModuleEntry(
        "DG21",
        "داشبورد مدیریتی فرماندهی",
        "src.modules.dg21_management_dashboard.presentation.views.dg21_dashboard_view",
        "DashboardManagementView",
    ),
)


#: نگاشت کد به مدخل، برای دسترسی O(1).
MODULE_BY_CODE: Dict[str, ModuleEntry] = {entry.code: entry for entry in MODULES}


def load_view_class(entry: ModuleEntry) -> type:
    """کلاس ویو متناظر با یک مدخل رجیستری را برمی‌گرداند.

    Raises
    ------
    ImportError
        اگر ماژول یا کلاس وجود نداشته باشد (خطا باید صریح و قابل‌ردیابی باشد).
    """
    module = import_module(entry.module_path)
    try:
        return getattr(module, entry.class_name)
    except AttributeError as exc:  # pragma: no cover - مسیر خطای پیکربندی
        raise ImportError(
            f"کلاس {entry.class_name!r} در ماژول {entry.module_path!r} تعریف نشده است."
        ) from exc


def validate_registry() -> list[str]:
    """صحت رجیستری را بررسی می‌کند.

    Returns
    -------
    list[str]
        فهرست خطاها. فهرست خالی یعنی رجیستری سالم است.
    """
    errors: list[str] = []
    seen_codes: set[str] = set()

    for entry in (MAIN_MODULE, *MODULES):
        if entry.code in seen_codes:
            errors.append(f"کد ماژول تکراری: {entry.code}")
        seen_codes.add(entry.code)

        try:
            view_class = load_view_class(entry)
        except ImportError as exc:
            errors.append(f"{entry.code}: {exc}")
            continue

        if not issubclass(view_class, QWidget):
            errors.append(
                f"{entry.code}: کلاس {view_class.__name__} از QWidget مشتق نیست "
                f"(باید QWidget باشد تا در QStackedWidget جاسازی شود)."
            )
        elif issubclass(view_class, QMainWindow):
            errors.append(
                f"{entry.code}: کلاس {view_class.__name__} از QMainWindow مشتق است؛ "
                f"ویوهای DG باید QWidget باشند تا در QStackedWidget جاسازی شوند."
            )

    return errors
