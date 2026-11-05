"""
DDV_ERP Presentation Module Registry
ثبت و پیکربندی مرکزی ماژول‌های ۲۱‌گانه سامانه
"""

from __future__ import annotations

import importlib
import logging
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Type

from PySide6.QtWidgets import QMainWindow, QWidget

logger = logging.getLogger("DDV_ERP.Presentation.ModuleRegistry")

_CODE_CANON_RE = re.compile(r"^DG(?P<num>\d{2})$")


def normalize_module_code(code: str) -> str:
    """کد ماژول را به قالب canonical تست‌ها تبدیل می‌کند: DG01..DG21"""
    raw = (code or "").strip().upper()
    raw = raw.replace("DG-", "DG")
    return raw


@dataclass(frozen=True)
class ModuleDescriptor:
    """توصیف‌گر متادیتای هر ماژول در سامانه DDV_ERP"""

    code: str
    name_fa: str
    category: str
    icon_name: str
    view_module: str
    view_class_name: str
    order: int
    is_core: bool = False
    description: str = ""

    @property
    def title(self) -> str:
        """سازگاری عقب‌رو با سایدبار و المان‌های پنجره اصلی UI"""
        return self.name_fa

    @property
    def name(self) -> str:
        """نام استاندارد ماژول"""
        return self.name_fa


MAIN_MODULE = ModuleDescriptor(
    code="DG-MAIN",
    name_fa="داشبورد اجرایی",
    category="مدیریت",
    icon_name="dashboard",
    view_module="src.presentation.main_window",
    view_class_name="ExecutiveDashboardView",
    order=0,
    is_core=True,
    description="نمای کلی و فرماندهی یکپارچه وضعیت سامانه حمل‌ونقل بین‌المللی",
)

OFFICIAL_MODULES: List[ModuleDescriptor] = [
    ModuleDescriptor(
        code="DG-01",
        name_fa="مدیریت بار و محموله",
        category="عملیات",
        icon_name="cargo",
        view_module="src.modules.dg01_shipment.views",
        view_class_name="ShipmentManagementView",
        order=1,
        is_core=True,
        description="ردیابی، مانیفست و بارنامه‌های ترانزیتی و صادرات/واردات",
    ),
    ModuleDescriptor(
        code="DG-02",
        name_fa="مدیریت ارتباط با مشتریان (CRM)",
        category="بازرگانی",
        icon_name="customers",
        view_module="src.modules.dg02_customer_management.presentation.views.dg02_dashboard_view",
        view_class_name="DG02CustomerManagementView",
        order=2,
        is_core=True,
        description="پرونده‌های مشتریان، اشخاص حقیقی و حقوقی و ارتباطات",
    ),
    ModuleDescriptor(
        code="DG-03",
        name_fa="مدیریت شرکا و نمایندگان",
        category="بازرگانی",
        icon_name="partners",
        view_module="src.modules.dg03_partners_agents.presentation.views.dg03_dashboard_view",
        view_class_name="DG03PartnersAgentsView",
        order=3,
        description="شرکای خارجی، نمایندگی‌های مرزی و خطوط فورواردری همکار",
    ),
    ModuleDescriptor(
        code="DG-04",
        name_fa="حمل‌ونقل و لجستیک",
        category="عملیات",
        icon_name="transport",
        view_module="src.modules.dg04_transport_logistics.presentation.views.dg04_dashboard_view",
        view_class_name="DG04TransportLogisticsView",
        order=4,
        description="برنامه‌ریزی خطوط سیر، کریرها و مدیریت لجستیک زمینی، ریلی و دریایی",
    ),
    ModuleDescriptor(
        code="DG-05",
        name_fa="مدیریت کالا و انبارداری",
        category="عملیات",
        icon_name="inventory",
        view_module="src.modules.dg05_cargo_goods.presentation.views.dg05_dashboard_view",
        view_class_name="DG05CargoGoodsView",
        order=5,
        description="طبقه‌بندی HS Code، کنترل کالاهای خطرناک (ADR) و مدیریت انبارها",
    ),
    ModuleDescriptor(
        code="DG-06",
        name_fa="مدیریت ناوگان",
        category="لجستیک",
        icon_name="fleet",
        view_module="src.modules.dg06_fleet_management.presentation.views.dg06_dashboard_view",
        view_class_name="DG06FleetManagementView",
        order=6,
        description="کامیون‌ها، کشنده‌ها، کانتینرها، معاینه فنی و نگهداری ناوگان",
    ),
    ModuleDescriptor(
        code="DG-07",
        name_fa="مدیریت رانندگان",
        category="لجستیک",
        icon_name="drivers",
        view_module="src.modules.dg07_driver_management.presentation.views.dg07_dashboard_view",
        view_class_name="DG07DriverManagementView",
        order=7,
        description="سوابق رانندگان ترانزیت، گذرنامه‌ها، ویزاها و تخصیص ماموریت",
    ),
    ModuleDescriptor(
        code="DG-08",
        name_fa="گمرک و ترخیص",
        category="گمرک",
        icon_name="customs",
        view_module="src.modules.dg08_customs_clearance.presentation.views.dg08_dashboard_view",
        view_class_name="DG08CustomsClearanceView",
        order=8,
        description="اظهارنامه‌های گمرکی، کوتاژ، پروانه‌های سبز و عملیات پایانه مرزی",
    ),
    ModuleDescriptor(
        code="DG-09",
        name_fa="اسناد و مکاتبات",
        category="اداری",
        icon_name="documents",
        view_module="src.modules.dg09_documents_correspondence.presentation.views.dg09_dashboard_view",
        view_class_name="DG09DocumentsCorrespondenceView",
        order=9,
        description="آرشیو الکترونیک اسناد حمل، بارنامه‌های CMR و نامه‌نگاری‌های رسمی",
    ),
    ModuleDescriptor(
        code="DG-10",
        name_fa="مالی و حسابداری",
        category="مالی",
        icon_name="accounting",
        view_module="src.modules.dg10_financial_accounting.presentation.views.dg10_dashboard_view",
        view_class_name="DG10FinancialAccountingView",
        order=10,
        is_core=True,
        description="دفاتر کل، معین، اسناد حسابداری، فاکتورهای حمل و صورت‌های مالی",
    ),
    ModuleDescriptor(
        code="DG-11",
        name_fa="مدیریت خزانه‌داری",
        category="مالی",
        icon_name="treasury",
        view_module="src.modules.dg11_treasury_management.presentation.views.dg11_dashboard_view",
        view_class_name="DG11TreasuryView",
        order=11,
        description="دریافت و پرداخت، چک‌ها، اسناد تضمینی و ضمانت‌نامه‌های بانکی",
    ),
    ModuleDescriptor(
        code="DG-12",
        name_fa="ارز و بانک",
        category="مالی",
        icon_name="banking",
        view_module="src.modules.dg12_bank_and_currency.presentation.views.dg12_dashboard_view",
        view_class_name="DG12BankCurrencyView",
        order=12,
        description="حساب‌های ارزی/ریالی، تسعیر ارز، حواله‌جات صرافی و پیگیری سنا/نیما",
    ),
    ModuleDescriptor(
        code="DG-13",
        name_fa="گزارشات و صورت‌حساب‌ها",
        category="گزارشات",
        icon_name="reports",
        view_module="src.modules.dg13_reports_management.presentation.views.dg13_dashboard_view",
        view_class_name="DG13ReportsView",
        order=13,
        description="صورت‌وضعیت‌های مالی دوره‌ای، گزارشات تراز و بیلان عملیاتی",
    ),
    ModuleDescriptor(
        code="DG-14",
        name_fa="هوش تجاری و تحلیل (BI)",
        category="تحلیل",
        icon_name="analytics",
        view_module="src.modules.dg14_bi_management.presentation.views.dg14_dashboard_view",
        view_class_name="DG14BIView",
        order=14,
        description="داشبوردهای هوش تجاری، شاخص‌های کلیدی عملکرد (KPI) و تحلیل‌های سودآوری",
    ),
    ModuleDescriptor(
        code="DG-15",
        name_fa="ردیابی و مانیتورینگ",
        category="عملیات",
        icon_name="tracking",
        view_module="src.modules.dg15_tracking_management.presentation.views.dg15_dashboard_view",
        view_class_name="DG15DashboardView",
        order=15,
        description="ردیابی ماهواره‌ای آنلاین GPS، مانیتورینگ سنسورهای دمای بار و مسیرها",
    ),
    ModuleDescriptor(
        code="DG-16",
        name_fa="اعلان‌ها و وظایف",
        category="اداری",
        icon_name="tasks",
        view_module="src.modules.dg16_notifications_tasks.presentation.views.dg16_dashboard_view",
        view_class_name="DG16NotificationsTasksDashboardView",
        order=16,
        description="سیستم گردش وظایف کارتابلی، هشدارهای سررسید بیمه و مجوزها",
    ),
    ModuleDescriptor(
        code="DG-17",
        name_fa="جست‌وجوی پیشرفته",
        category="سیستمی",
        icon_name="search",
        view_module="src.modules.dg17_search_management.presentation.views.dg17_dashboard_view",
        view_class_name="DG17SearchManagementDashboardView",
        order=17,
        description="جست‌وجوی سرتاسری و پیشرفته در تمامی اسناد، پرونده‌ها و اشخاص سامانه",
    ),
    ModuleDescriptor(
        code="DG-18",
        name_fa="مدیریت دسترسی و امنیت",
        category="سیستمی",
        icon_name="security",
        view_module="src.modules.dg18_access_management.presentation.views.dg18_dashboard_view",
        view_class_name="DG18AccessManagementDashboardView",
        order=18,
        description="نقش‌های کاربری (RBAC)، ماتریس دسترسی‌ها، لاگین و وقایع امنیتی",
    ),
    ModuleDescriptor(
        code="DG-19",
        name_fa="تنظیمات سامانه",
        category="سیستمی",
        icon_name="settings",
        view_module="src.modules.dg19_system_settings.presentation.views.dg19_dashboard_view",
        view_class_name="DG19SystemSettingsDashboardView",
        order=19,
        description="پارامترهای پایه، پیکربندی پایگاه‌داده، سرویس‌ها و تنظیمات ظاهر",
    ),
    ModuleDescriptor(
        code="DG-20",
        name_fa="روابط بین‌الملل",
        category="بازرگانی",
        icon_name="international",
        view_module="src.modules.dg20_foreign_relations.presentation.views.dg20_dashboard_view",
        view_class_name="DG20ForeignRelationsDashboardView",
        order=20,
        description="مکاتبات سفارتخانه‌ها، توافق‌نامه‌های حمل‌ونقل چندوجهی و امور کنسولی",
    ),
    ModuleDescriptor(
        code="DG-21",
        name_fa="داشبورد راهبردی مدیریت",
        category="مدیریت",
        icon_name="management",
        view_module="src.modules.dg21_management_dashboard.presentation.views.dg21_dashboard_view",
        view_class_name="DashboardManagementView",
        order=21,
        is_core=True,
        description="داشبورد پایش وضعیت کلان مدیران ارشد و هیئت‌مدیره",
    ),
]

# متغیر MODULES دقیقاً مطابق انتظار main_window.py
MODULES: List[ModuleDescriptor] = OFFICIAL_MODULES

# نگاشت canonical کد به دیسکریپتور (کلیدها فقط DG01..DG21 مطابق تست)
MODULE_BY_CODE: Dict[str, ModuleDescriptor] = {}
for m in OFFICIAL_MODULES:
    canon = normalize_module_code(m.code)
    MODULE_BY_CODE[canon] = m

# سازگاری عقب‌رو (اگر جای دیگری از این نام استفاده شده باشد)
_MODULES_BY_CODE: Dict[str, ModuleDescriptor] = MODULE_BY_CODE


def get_all_modules() -> List[ModuleDescriptor]:
    """دریافت لیست ماژول‌های فعال به ترتیب اولویت"""
    return sorted(OFFICIAL_MODULES, key=lambda m: m.order)


def get_module_by_code(code: str) -> Optional[ModuleDescriptor]:
    """یافتن دیسکریپتور یک ماژول بر اساس کد یکتا (DG01 یا DG-01)."""
    return MODULE_BY_CODE.get(normalize_module_code(code))


def load_view_class(module_descriptor: ModuleDescriptor) -> Optional[Type[QWidget]]:
    """
    بارگذاری کلاس ویجت متناظر با ماژول به صورت پویا و امن.
    در صورت عدم دسترسی یا بروز خطا، مقدار None را برمی‌گرداند.
    """
    try:
        module = importlib.import_module(module_descriptor.view_module)
        view_cls = getattr(module, module_descriptor.view_class_name, None)
        if view_cls is not None and issubclass(view_cls, QWidget):
            return view_cls
        logger.warning(
            "کلاس %s در ماژول %s یافت نشد یا از نوع QWidget نیست.",
            module_descriptor.view_class_name,
            module_descriptor.view_module,
        )
        return None
    except Exception as exc:
        logger.error(
            "خطا در بارگذاری نمای ماژول %s (%s): %s",
            module_descriptor.code,
            module_descriptor.view_module,
            exc,
            exc_info=True,
        )
        return None


def validate_registry() -> List[str]:
    """اعتبارسنجی رجیستری canonical. خروجی: لیست خطاها؛ در حالت سالم []."""
    errors: List[str] = []

    # 1) تعداد ماژول‌ها
    if len(MODULES) != 21:
        errors.append(f"MODULES must contain exactly 21 modules, got {len(MODULES)}.")

    # 2) کدهای مورد انتظار
    expected_codes = {f"DG{index:02d}" for index in range(1, 22)}
    actual_codes = {normalize_module_code(m.code) for m in MODULES}

    missing = sorted(expected_codes - actual_codes)
    extra = sorted(actual_codes - expected_codes)

    if missing:
        errors.append("Missing DG modules: " + ", ".join(missing))
    if extra:
        errors.append("Unexpected DG module codes: " + ", ".join(extra))

    # 3) یکتایی کدها
    seen: set[str] = set()
    for m in MODULES:
        c = normalize_module_code(m.code)
        if c in seen:
            errors.append(f"Duplicate module code: {c}")
        seen.add(c)

    # 4) سلامت view ها: QWidget باشند و QMainWindow نباشند
    for m in MODULES:
        view_cls = load_view_class(m)
        if view_cls is None:
            errors.append(
                f"{normalize_module_code(m.code)}: view class is not importable or not a QWidget."
            )
            continue
        if issubclass(view_cls, QMainWindow):
            errors.append(f"{normalize_module_code(m.code)}: view must not be a QMainWindow.")

    return errors
