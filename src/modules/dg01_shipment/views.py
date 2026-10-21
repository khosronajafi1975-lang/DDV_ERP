"""DG-01 — فرم ثبت پروندهٔ حمل.

این ماژول تنها ماژولی است که به‌جای داشبوردِ صرف، یک **فرم ورود داده** دارد.
پیش از این، فرم با رنگ‌های hex هاردکد، اعداد و شمارهٔ پروندهٔ ساختگی
(«SF-1404-00387») و ۱۱ دکمهٔ بی‌اثر در یک نوار کناری ساختگی همراه بود. اکنون:

* همهٔ رنگ‌ها از توکن‌های طراحی :mod:`src.presentation.styles.theme` می‌آیند (R7)،
* همهٔ کارت‌ها/نشان‌ها از کتابخانهٔ مشترک :mod:`src.presentation.widgets`
  گرفته می‌شوند (R9) و هیچ کلاس ویجت محلی در این فایل تعریف نشده است،
* شمارهٔ پرونده از توالی واقعی masterdata تخصیص می‌یابد و خطاهای واقعی
  پایگاه داده به کاربر نمایش داده می‌شوند (R5)،
* ناحیهٔ «شاخص‌های پرونده‌های حمل» از ``DashboardQueryService`` تغذیه
  می‌شود و در نبود داده، ``EmptyState`` نشان می‌دهد.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.contracts.dashboard_metrics import DashboardSnapshot
from src.core.enums import ShipmentOperationType, ShipmentStatus
from src.presentation.dashboard_base import BaseDashboardView
from src.presentation.styles.theme import theme
from src.presentation.widgets import EmptyState, KpiCard, KpiTrend, SectionCard

from .service import ShipmentServiceError
from .viewmodel import ShipmentViewModel

logger = logging.getLogger("DDV_ERP.Modules.DG01.Views")

__all__ = ["ShipmentManagementView"]


#: ستون‌های جدول ابعاد و محاسبات.
_DIMENSION_HEADERS: tuple[str, ...] = (
    "ردیف",
    "نوع بسته‌بندی",
    "طول (cm)",
    "عرض (cm)",
    "ارتفاع (cm)",
    "تعداد",
    "واحد",
    "CBM تک",
    "CBM کل",
    "وزن حجمی زمینی",
    "وزن حجمی هوایی",
)

#: ستون‌های جدول پیوست‌های پرونده.
_DOCUMENT_HEADERS: tuple[str, ...] = (
    "نام سند",
    "نام فایل",
    "تاریخ بارگذاری",
    "حجم",
    "عملیات",
)

#: خدمات لجستیکی قابل انتخاب در فرم.
_SERVICES: tuple[tuple[str, str], ...] = (
    ("پیکاپ از مبدا", "service_pickup"),
    ("تحویل در مقصد", "service_delivery"),
    ("ترخیص واردات", "service_import_clearance"),
    ("ترخیص صادرات", "service_export_clearance"),
    ("بیمه بار", "service_insurance"),
    ("بازرسی کالا", "service_inspection"),
    ("برندینگ", "service_branding"),
    ("لیبل‌گذاری", "service_labeling"),
    ("حمل تحت Carnet", "service_carnet"),
    ("حمل تحت TIR", "service_tir"),
    ("حمل یخچالی", "service_reefer"),
    ("حمل کالای خطرناک", "service_dangerous"),
    ("استکبل (Stackable)", "is_stackable"),
)

#: اسناد متعارف یک پروندهٔ حمل (فهرست مرجع، نه ادعای بارگذاری).
_REFERENCE_DOCUMENTS: tuple[str, ...] = (
    "سفارش خرید",
    "پروفرما اینوس",
    "پکینگ لیست",
    "فاکتور تجاری",
    "بارنامه (B/L)",
    "گواهی مبدأ",
    "برگهٔ بیمهٔ بار",
)


def _default_metrics_provider():
    """ارائه‌دهندهٔ پیش‌فرض دادهٔ داشبورد را به‌صورت lazy می‌سازد."""
    try:
        from src.infrastructure.analytics.dashboard_query_service import (
            DashboardQueryService,
        )
        from src.infrastructure.database.engine import get_engine
    except Exception:  # noqa: BLE001 - نبود پایگاه داده نباید UI را بشکند
        logger.exception("ساخت ارائه‌دهندهٔ دادهٔ داشبورد DG01 ناموفق بود.")
        return None
    return DashboardQueryService(get_engine)


def _form_stylesheet() -> str:
    """استایل فرم با توکن‌های طراحی (بدون هیچ hex literal)."""
    palette = theme.palette
    return f"""
    QLineEdit, QComboBox {{
        background-color: {palette.surface};
        color: {palette.text_primary};
        border: 1px solid {palette.border};
        border-radius: {theme.radius.sm}px;
        padding: {theme.spacing.xs}px {theme.spacing.sm}px;
        font-size: {theme.typography.body}px;
        min-height: {theme.spacing.xl}px;
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {palette.sky_500};
    }}
    QComboBox QAbstractItemView {{
        background-color: {palette.surface};
        color: {palette.text_primary};
        selection-background-color: {palette.slate_200};
        selection-color: {palette.text_primary};
    }}
    QTableWidget {{
        background-color: {palette.surface};
        border: 1px solid {palette.border};
        border-radius: {theme.radius.md}px;
        gridline-color: {palette.slate_200};
        color: {palette.text_primary};
        font-size: {theme.typography.body}px;
    }}
    QHeaderView::section {{
        background-color: {palette.slate_100};
        color: {palette.slate_700};
        font-weight: bold;
        border: none;
        padding: {theme.spacing.sm}px;
        font-size: {theme.typography.caption}px;
    }}
    QCheckBox {{
        color: {palette.slate_800};
        font-size: {theme.typography.body}px;
        spacing: {theme.spacing.xs}px;
    }}
    """


def _primary_button_style() -> str:
    """استایل دکمهٔ اصلی (ذخیره)."""
    palette = theme.palette
    return (
        f"QPushButton {{"
        f"background-color: {palette.sky_600};"
        f"color: {palette.text_inverse};"
        f"border: 1px solid {palette.sky_600};"
        f"border-radius: {theme.radius.md}px;"
        f"padding: {theme.spacing.sm}px {theme.spacing.lg}px;"
        f"font-size: {theme.typography.body}px;"
        f"font-weight: 700;"
        f"}}"
        f"QPushButton:hover {{ background-color: {palette.sky_700}; }}"
    )


def _secondary_button_style() -> str:
    """استایل دکمهٔ ثانویه (بازخوانی، انصراف)."""
    palette = theme.palette
    return (
        f"QPushButton {{"
        f"background-color: {palette.surface};"
        f"color: {palette.text_primary};"
        f"border: 1px solid {palette.border};"
        f"border-radius: {theme.radius.md}px;"
        f"padding: {theme.spacing.sm}px {theme.spacing.lg}px;"
        f"font-size: {theme.typography.body}px;"
        f"}}"
        f"QPushButton:hover {{"
        f"border-color: {palette.sky_500};"
        f"color: {palette.sky_700};"
        f"}}"
    )


def _danger_button_style() -> str:
    """استایل دکمهٔ حذف ردیف."""
    palette = theme.palette
    return (
        f"QPushButton {{"
        f"background-color: {palette.red_50};"
        f"color: {palette.red_700};"
        f"border: 1px solid {palette.red_200};"
        f"border-radius: {theme.radius.sm}px;"
        f"padding: {theme.spacing.xs}px {theme.spacing.sm}px;"
        f"font-size: {theme.typography.caption}px;"
        f"}}"
        f"QPushButton:hover {{ border-color: {palette.red_600}; }}"
    )


def _field_label(text: str) -> QLabel:
    """برچسب فیلد فرم."""
    label = QLabel(text)
    label.setStyleSheet(f"color: {theme.palette.text_secondary};font-size: {theme.typography.caption}px;")
    return label


def _form_block(title: str, description: str, icon: str) -> tuple[QWidget, QFrame]:
    """یک بلوک فرم: سربرگ کارتِ مشترک + بدنهٔ فرم.

    Returns
    -------
    tuple[QWidget, QFrame]
        نگه‌دارنده و بدنهٔ فرم (روی آن layout مورد نظر ساخته می‌شود).
    """
    palette = theme.palette
    container = QWidget()
    container_layout = QVBoxLayout(container)
    container_layout.setContentsMargins(0, 0, 0, 0)
    container_layout.setSpacing(0)
    container_layout.addWidget(SectionCard(title=title, description=description, icon=icon))

    body = QFrame()
    body.setObjectName("formBlock")
    body.setStyleSheet(
        f"QFrame#formBlock {{"
        f"background-color: {palette.surface};"
        f"border: 1px solid {palette.border};"
        f"border-top: none;"
        f"border-radius: {theme.radius.xl}px;"
        f"border-top-left-radius: 0px;"
        f"border-top-right-radius: 0px;"
        f"}}"
    )
    container_layout.addWidget(body)
    return container, body


class ShipmentManagementView(BaseDashboardView):
    """فرم ثبت پروندهٔ حمل — DG01."""

    module_code = "DG01"

    def __init__(
        self,
        viewmodel: ShipmentViewModel | None = None,
        metrics_provider=None,
        parent=None,
    ) -> None:
        super().__init__(metrics_provider=metrics_provider, parent=parent)
        self.viewmodel = viewmodel or ShipmentViewModel()
        if self._metrics_provider is None:
            self._metrics_provider = _default_metrics_provider()

        self._service_checkboxes: dict[str, QCheckBox] = {}
        self._summary_labels: dict[str, QLabel] = {}
        self._file_number = ""

        self._build_ui()
        self._update_summary()
        self.refresh_metrics()

    # ------------------------------------------------------------------
    # چیدمان
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        self.setObjectName("shipmentForm")
        self.setStyleSheet(
            _form_stylesheet() + f"QWidget#shipmentForm {{background-color: {theme.palette.app_background};}}"
        )

        summary_panel = self._build_summary_panel()

        outer = self.layout()
        outer.removeWidget(self._scroll)
        body_row = QHBoxLayout()
        body_row.setContentsMargins(0, 0, 0, 0)
        body_row.setSpacing(theme.spacing.md)
        body_row.addWidget(self._scroll, stretch=8)
        body_row.addWidget(summary_panel, stretch=2)
        outer.addLayout(body_row)

        self._content_layout.addWidget(self._build_toolbar())
        self._content_layout.addWidget(self._build_base_block())
        self._content_layout.addWidget(self._build_cargo_block())
        self._content_layout.addWidget(self._build_dimensions_block())
        self._content_layout.addWidget(self._build_bottom_blocks())

    def _build_toolbar(self) -> QWidget:
        """سربرگ و نوار عملیات با دکمه‌های واقعاً کنشی."""
        panel = QFrame()
        panel.setObjectName("toolbar")
        palette = theme.palette
        panel.setStyleSheet(
            f"QFrame#toolbar {{"
            f"background-color: {palette.surface};"
            f"border: 1px solid {palette.border};"
            f"border-radius: {theme.radius.xl}px;"
            f"}}"
        )
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.md)
        layout.setSpacing(theme.spacing.md)

        header_row = QHBoxLayout()
        header_row.setSpacing(theme.spacing.md)
        header_row.addWidget(
            self.build_header(
                "ثبت پرونده حمل جدید",
                "DG01 — مدیریت پرونده‌های حمل",
            ),
            stretch=1,
        )
        self.lbl_file_number = QLabel("—")
        self.lbl_file_number.setStyleSheet(
            f"background-color: {palette.slate_100};"
            f"border: 1px solid {palette.border};"
            f"border-radius: {theme.radius.sm}px;"
            f"padding: {theme.spacing.xs}px {theme.spacing.md}px;"
            f"font-weight: 700;"
            f"color: {palette.text_primary};"
        )
        header_row.addWidget(self.lbl_file_number)
        layout.addLayout(header_row)

        action_row = QHBoxLayout()
        action_row.setSpacing(theme.spacing.sm)

        save_button = QPushButton("ذخیره")
        save_button.setStyleSheet(_primary_button_style())
        save_button.clicked.connect(self.save_case)
        action_row.addWidget(save_button)

        save_next_button = QPushButton("ذخیره و ادامه")
        save_next_button.setStyleSheet(_secondary_button_style())
        save_next_button.clicked.connect(self.save_and_continue)
        action_row.addWidget(save_next_button)

        cancel_button = QPushButton("انصراف")
        cancel_button.setStyleSheet(_secondary_button_style())
        cancel_button.clicked.connect(self.cancel_case)
        action_row.addWidget(cancel_button)

        action_row.addStretch(1)

        refresh_button = QPushButton("بازخوانی شاخص‌ها")
        refresh_button.setStyleSheet(_secondary_button_style())
        refresh_button.clicked.connect(self.refresh_metrics)
        action_row.addWidget(refresh_button)

        layout.addLayout(action_row)
        return panel

    def _build_base_block(self) -> QWidget:
        """بلوک «اطلاعات پایه پرونده»."""
        container, body = _form_block(
            "اطلاعات پایه پرونده",
            "مسئول پرونده، مشتری، نوع عملیات و شرایط حمل",
            "📁",
        )
        grid = QGridLayout(body)
        grid.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        grid.setSpacing(theme.spacing.sm)

        grid.addWidget(_field_label("مسئول پرونده *"), 0, 0)
        self.txt_user = QLineEdit()
        self.txt_user.setPlaceholderText("نام مسئول پرونده")
        grid.addWidget(self.txt_user, 1, 0)

        grid.addWidget(_field_label("شماره استعلام"), 0, 1)
        self.txt_inquiry = QLineEdit()
        self.txt_inquiry.setPlaceholderText("در صورت وجود")
        grid.addWidget(self.txt_inquiry, 1, 1)

        grid.addWidget(_field_label("تاریخ ایجاد"), 0, 2)
        self.txt_created = QLineEdit(datetime.now().strftime("%Y/%m/%d"))
        grid.addWidget(self.txt_created, 1, 2)

        grid.addWidget(_field_label("کد مشتری *"), 0, 3)
        code_row = QHBoxLayout()
        code_row.setSpacing(theme.spacing.xs)
        self.txt_cust_code = QLineEdit()
        self.txt_cust_code.setPlaceholderText("کد مشتری")
        find_button = QPushButton("🔍")
        find_button.setFixedSize(28, 28)
        find_button.setStyleSheet(_secondary_button_style())
        find_button.clicked.connect(self.search_customer)
        code_row.addWidget(self.txt_cust_code, stretch=1)
        code_row.addWidget(find_button)
        grid.addLayout(code_row, 1, 3)

        grid.addWidget(_field_label("نام مشتری *"), 0, 4)
        self.txt_cust_name = QLineEdit()
        grid.addWidget(self.txt_cust_name, 1, 4)

        grid.addWidget(_field_label("نام صاحب کالا"), 0, 5)
        self.txt_owner = QLineEdit()
        grid.addWidget(self.txt_owner, 1, 5)

        grid.addWidget(_field_label("نوع عملیات *"), 2, 0)
        self.combo_op_type = QComboBox()
        self.combo_op_type.addItem("صادرات", ShipmentOperationType.EXPORT)
        self.combo_op_type.addItem("واردات", ShipmentOperationType.IMPORT)
        self.combo_op_type.addItem("ترانزیت", ShipmentOperationType.TRANSIT)
        grid.addWidget(self.combo_op_type, 3, 0)

        grid.addWidget(_field_label("نوع حمل *"), 2, 1)
        self.combo_trans_mode = QComboBox()
        self.combo_trans_mode.addItems(["دریایی", "زمینی", "هوایی", "ریلی", "ترکیبی"])
        grid.addWidget(self.combo_trans_mode, 3, 1)

        grid.addWidget(_field_label("رویه حمل *"), 2, 2)
        self.combo_shipping_term = QComboBox()
        self.combo_shipping_term.addItems(["FCL", "LCL", "Break Bulk"])
        grid.addWidget(self.combo_shipping_term, 3, 2)

        grid.addWidget(_field_label("وسیله حمل *"), 2, 3)
        self.combo_vehicle = QComboBox()
        self.combo_vehicle.addItems(["کشتی کانتینری", "کامیون چادری", "هواپیمای باری", "قطار باری"])
        grid.addWidget(self.combo_vehicle, 3, 3)

        grid.addWidget(_field_label("اینکوترمز *"), 2, 4)
        self.combo_inco = QComboBox()
        self.combo_inco.addItems(["CIF", "FOB", "CFR", "EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP"])
        grid.addWidget(self.combo_inco, 3, 4)

        grid.addWidget(_field_label("وضعیت پرونده"), 2, 5)
        self.combo_status = QComboBox()
        self.combo_status.addItem("در حال ثبت", ShipmentStatus.DRAFT)
        self.combo_status.addItem("در حال انجام", ShipmentStatus.IN_PROGRESS)
        self.combo_status.addItem("تکمیل شده", ShipmentStatus.COMPLETED)
        self.combo_status.addItem("ابطال شده", ShipmentStatus.CANCELLED)
        grid.addWidget(self.combo_status, 3, 5)

        return container

    def _build_cargo_block(self) -> QWidget:
        """بلوک «اطلاعات کالا»."""
        container, body = _form_block(
            "اطلاعات کالا",
            "شرح تجاری، کد تعرفه، بسته‌بندی و ارزش فاکتور",
            "📦",
        )
        grid = QGridLayout(body)
        grid.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        grid.setSpacing(theme.spacing.sm)

        grid.addWidget(_field_label("شرح تجاری"), 0, 0)
        self.txt_commercial_name = QLineEdit()
        grid.addWidget(self.txt_commercial_name, 1, 0)

        grid.addWidget(_field_label("شرح کالا (فارسی) *"), 0, 1)
        self.txt_cargo_fa = QLineEdit()
        grid.addWidget(self.txt_cargo_fa, 1, 1)

        grid.addWidget(_field_label("نام انگلیسی"), 0, 2)
        self.txt_cargo_en = QLineEdit()
        grid.addWidget(self.txt_cargo_en, 1, 2)

        grid.addWidget(_field_label("کد تعرفه (HS Code) *"), 0, 3)
        self.txt_hs = QLineEdit()
        grid.addWidget(self.txt_hs, 1, 3)

        grid.addWidget(_field_label("حجم تقریبی (CBM)"), 0, 4)
        self.txt_cbm_approx = QLineEdit()
        self.txt_cbm_approx.setPlaceholderText("0.000")
        grid.addWidget(self.txt_cbm_approx, 1, 4)

        grid.addWidget(_field_label("ارزش / ارز فاکتور"), 0, 5)
        value_row = QHBoxLayout()
        value_row.setSpacing(theme.spacing.xs)
        self.combo_curr = QComboBox()
        self.combo_curr.addItems(["USD", "EUR", "AED", "CNY", "IRR"])
        self.txt_invoice_value = QLineEdit()
        self.txt_invoice_value.setPlaceholderText("0")
        value_row.addWidget(self.combo_curr)
        value_row.addWidget(self.txt_invoice_value, stretch=1)
        grid.addLayout(value_row, 1, 5)

        grid.addWidget(_field_label("نوع بسته‌بندی *"), 2, 0)
        self.combo_pack = QComboBox()
        self.combo_pack.addItems(["کانتینر", "کارتن", "پالت", "بشکه", "کیسه"])
        grid.addWidget(self.combo_pack, 3, 0)

        grid.addWidget(_field_label("کد IMO Class *"), 2, 1)
        self.combo_imo = QComboBox()
        self.combo_imo.addItems(["3", "1", "2", "4", "5", "6", "8", "9"])
        grid.addWidget(self.combo_imo, 3, 1)

        grid.addWidget(_field_label("وزن تقریبی (Net) *"), 2, 2)
        self.txt_net_weight = QLineEdit()
        self.txt_net_weight.setPlaceholderText("0")
        grid.addWidget(self.txt_net_weight, 3, 2)

        grid.addWidget(_field_label("تعداد کالا"), 2, 3)
        self.txt_quantity = QLineEdit()
        self.txt_quantity.setPlaceholderText("0")
        grid.addWidget(self.txt_quantity, 3, 3)

        grid.addWidget(_field_label("نیاز به مجوز"), 2, 4)
        self.chk_license = QCheckBox("نیاز به مجوز حمل")
        grid.addWidget(self.chk_license, 3, 4)

        calc_row = QHBoxLayout()
        calc_row.setSpacing(theme.spacing.sm)
        calc_button = QPushButton("محاسبهٔ CBM و اوزان حجمی")
        calc_button.setStyleSheet(_secondary_button_style())
        calc_button.clicked.connect(self.calculate_dimensions)
        calc_row.addWidget(calc_button)
        calc_row.addStretch(1)
        grid.addLayout(calc_row, 4, 0, 1, 6)

        return container

    def _build_dimensions_block(self) -> QWidget:
        """بلوک «ابعاد و محاسبات» به‌همراه خدمات لجستیکی."""
        container, body = _form_block(
            "ابعاد و محاسبات",
            "اقلام ابعادی کالا و خدمات لجستیکی درخواستی",
            "📐",
        )
        layout = QVBoxLayout(body)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        layout.setSpacing(theme.spacing.md)

        tools_row = QHBoxLayout()
        tools_row.setSpacing(theme.spacing.sm)
        add_button = QPushButton("➕ افزودن ردیف")
        add_button.setStyleSheet(_secondary_button_style())
        add_button.clicked.connect(self.add_table_row)
        delete_button = QPushButton("🗑️ حذف ردیف انتخاب‌شده")
        delete_button.setStyleSheet(_danger_button_style())
        delete_button.clicked.connect(self.delete_table_row)
        tools_row.addWidget(add_button)
        tools_row.addWidget(delete_button)
        tools_row.addStretch(1)
        layout.addLayout(tools_row)

        content_row = QHBoxLayout()
        content_row.setSpacing(theme.spacing.md)

        self.table_dims = QTableWidget(1, len(_DIMENSION_HEADERS))
        self.table_dims.setHorizontalHeaderLabels(list(_DIMENSION_HEADERS))
        self.table_dims.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_dims.setMinimumHeight(150)
        self._fill_dimension_row(0, 1)
        content_row.addWidget(self.table_dims, stretch=7)

        services_frame = QFrame()
        services_frame.setObjectName("servicesPanel")
        palette = theme.palette
        services_frame.setStyleSheet(
            f"QFrame#servicesPanel {{"
            f"background-color: {palette.slate_50};"
            f"border: 1px solid {palette.border};"
            f"border-radius: {theme.radius.md}px;"
            f"}}"
        )
        services_layout = QGridLayout(services_frame)
        services_layout.setContentsMargins(theme.spacing.md, theme.spacing.md, theme.spacing.md, theme.spacing.md)
        services_layout.setSpacing(theme.spacing.xs)
        for index, (label, key) in enumerate(_SERVICES):
            checkbox = QCheckBox(label)
            if key:
                self._service_checkboxes[key] = checkbox
            services_layout.addWidget(checkbox, index // 2, index % 2)
        content_row.addWidget(services_frame, stretch=3)
        layout.addLayout(content_row)

        totals_row = QHBoxLayout()
        totals_row.setSpacing(theme.spacing.sm)
        self.lbl_sum_cbm = QLabel("CBM کلی کالا: —")
        self.lbl_sum_air = QLabel("وزن حجمی هوایی: —")
        for label in (self.lbl_sum_cbm, self.lbl_sum_air):
            label.setStyleSheet(
                f"color: {palette.text_primary};"
                f"background-color: {palette.sky_50};"
                f"border: 1px solid {palette.sky_100};"
                f"border-radius: {theme.radius.sm}px;"
                f"padding: {theme.spacing.sm}px {theme.spacing.md}px;"
                f"font-size: {theme.typography.body}px;"
                f"font-weight: 700;"
            )
            totals_row.addWidget(label)
        totals_row.addStretch(1)
        layout.addLayout(totals_row)

        return container

    def _build_bottom_blocks(self) -> QWidget:
        """سه بلوک پایینی: کالای خطرناک، قیمت هدف و پیوست اسناد."""
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(theme.spacing.md)

        row_layout.addWidget(self._build_adr_block(), stretch=3)
        row_layout.addWidget(self._build_price_block(), stretch=3)
        row_layout.addWidget(self._build_documents_block(), stretch=4)
        return row

    def _build_adr_block(self) -> QWidget:
        """بلوک مجوزهای کالای خطرناک (ADR)."""
        container, body = _form_block(
            "مجوزهای کالای خطرناک (ADR)",
            "کلاس IMO، گروه بسته‌بندی و مشخصات UN",
            "⚠️",
        )
        grid = QGridLayout(body)
        grid.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        grid.setSpacing(theme.spacing.sm)

        grid.addWidget(_field_label("کلاس IMO"), 0, 0)
        self.combo_imo_adr = QComboBox()
        self.combo_imo_adr.addItems(["3", "1", "2", "4", "5"])
        grid.addWidget(self.combo_imo_adr, 1, 0)

        grid.addWidget(_field_label("گروه بسته‌بندی"), 0, 1)
        self.combo_pkg_adr = QComboBox()
        self.combo_pkg_adr.addItems(["II", "I", "III"])
        grid.addWidget(self.combo_pkg_adr, 1, 1)

        grid.addWidget(_field_label("شماره UN"), 2, 0)
        self.txt_un_number = QLineEdit()
        grid.addWidget(self.txt_un_number, 3, 0)

        grid.addWidget(_field_label("نام حمل صحیح"), 2, 1)
        self.txt_proper_name = QLineEdit()
        grid.addWidget(self.txt_proper_name, 3, 1)

        grid.addWidget(_field_label("شرح فنی"), 4, 0)
        self.txt_technical_name = QLineEdit()
        grid.addWidget(self.txt_technical_name, 5, 0)

        grid.addWidget(_field_label("نام فایل MSDS"), 4, 1)
        self.txt_msds_file = QLineEdit()
        self.txt_msds_file.setPlaceholderText("نام فایل یا مسیر نسبی")
        grid.addWidget(self.txt_msds_file, 5, 1)

        return container

    def _build_price_block(self) -> QWidget:
        """بلوک قیمت هدف مشتری."""
        container, body = _form_block(
            "قیمت هدف مشتری",
            "مبلغ هدف، ارز و منبع قیمت",
            "🎯",
        )
        grid = QGridLayout(body)
        grid.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        grid.setSpacing(theme.spacing.sm)

        grid.addWidget(_field_label("مبلغ هدف *"), 0, 0)
        self.txt_target_price = QLineEdit()
        self.txt_target_price.setPlaceholderText("0")
        grid.addWidget(self.txt_target_price, 1, 0)

        grid.addWidget(_field_label("ارز *"), 0, 1)
        self.combo_target_currency = QComboBox()
        self.combo_target_currency.addItems(["USD", "EUR", "IRR", "AED", "CNY"])
        grid.addWidget(self.combo_target_currency, 1, 1)

        grid.addWidget(_field_label("شرح / منبع قیمت"), 2, 0)
        self.txt_price_desc = QLineEdit()
        grid.addWidget(self.txt_price_desc, 3, 0)

        return container

    def _build_documents_block(self) -> QWidget:
        """بلوک پیوست اسناد."""
        container, body = _form_block(
            "پیوست اسناد",
            "اسناد مرجع پرونده و پیوست‌های بارگذاری‌شده",
            "📎",
        )
        layout = QVBoxLayout(body)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.md, theme.spacing.lg, theme.spacing.lg)
        layout.setSpacing(theme.spacing.sm)

        reference_grid = QGridLayout()
        reference_grid.setSpacing(theme.spacing.xs)
        for index, document in enumerate(_REFERENCE_DOCUMENTS):
            label = QLabel(document)
            label.setStyleSheet(
                f"color: {theme.palette.text_secondary};"
                f"background-color: {theme.palette.slate_100};"
                f"border: 1px solid {theme.palette.border};"
                f"border-radius: {theme.radius.sm}px;"
                f"padding: {theme.spacing.xs}px {theme.spacing.sm}px;"
                f"font-size: {theme.typography.caption}px;"
            )
            reference_grid.addWidget(label, index // 2, index % 2)
        layout.addLayout(reference_grid)

        self.table_docs = QTableWidget(0, len(_DOCUMENT_HEADERS))
        self.table_docs.setHorizontalHeaderLabels(list(_DOCUMENT_HEADERS))
        self.table_docs.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_docs.setMinimumHeight(100)
        layout.addWidget(self.table_docs)

        return container

    def _build_summary_panel(self) -> QWidget:
        """پنل خلاصهٔ زندهٔ پرونده + شاخص‌های واقعی پرونده‌های حمل."""
        palette = theme.palette
        panel = QFrame()
        panel.setObjectName("summaryPanel")
        panel.setFixedWidth(300)
        panel.setStyleSheet(
            f"QFrame#summaryPanel {{"
            f"background-color: {palette.surface};"
            f"border: 1px solid {palette.border};"
            f"border-radius: {theme.radius.xl}px;"
            f"}}"
        )
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(theme.spacing.lg, theme.spacing.lg, theme.spacing.lg, theme.spacing.lg)
        layout.setSpacing(theme.spacing.sm)

        title = QLabel("خلاصه پرونده")
        title.setStyleSheet(f"color: {palette.text_primary};font-size: {theme.typography.subtitle}px;font-weight: 700;")
        layout.addWidget(title)

        for key, caption in (
            ("file", "شماره پرونده"),
            ("inquiry", "شماره استعلام"),
            ("customer", "مشتری"),
            ("operation", "نوع عملیات"),
            ("transport", "نوع حمل"),
            ("owner", "مسئول پرونده"),
            ("created", "تاریخ ایجاد"),
            ("status", "وضعیت"),
        ):
            label = QLabel(f"{caption}: —")
            label.setWordWrap(True)
            label.setStyleSheet(f"color: {palette.text_secondary};font-size: {theme.typography.body}px;")
            self._summary_labels[key] = label
            layout.addWidget(label)

        layout.addStretch(1)

        metrics_title = QLabel("شاخص‌های پرونده‌های حمل")
        metrics_title.setStyleSheet(
            f"color: {palette.text_primary};font-size: {theme.typography.subtitle}px;font-weight: 700;"
        )
        layout.addWidget(metrics_title)

        self._metrics_host = QWidget()
        self._metrics_layout = QVBoxLayout(self._metrics_host)
        self._metrics_layout.setContentsMargins(0, 0, 0, 0)
        self._metrics_layout.setSpacing(theme.spacing.sm)
        layout.addWidget(self._metrics_host)

        return panel

    # ------------------------------------------------------------------
    # جدول ابعاد
    # ------------------------------------------------------------------
    def _fill_dimension_row(self, row: int, row_number: int) -> None:
        """پر کردن یک ردیف خالی از جدول ابعاد (بدون دادهٔ ساختگی)."""
        for column in range(len(_DIMENSION_HEADERS)):
            item = QTableWidgetItem(str(row_number) if column == 0 else "")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_dims.setItem(row, column, item)

    def add_table_row(self) -> None:
        """افزودن ردیف جدید به جدول ابعاد."""
        row = self.table_dims.rowCount()
        self.table_dims.insertRow(row)
        self._fill_dimension_row(row, row + 1)

    def delete_table_row(self) -> None:
        """حذف ردیف انتخاب‌شده از جدول ابعاد."""
        current = self.table_dims.currentRow()
        if current >= 0:
            self.table_dims.removeRow(current)
            for row in range(self.table_dims.rowCount()):
                item = self.table_dims.item(row, 0)
                if item is not None:
                    item.setText(str(row + 1))
        self.calculate_dimensions()

    def calculate_dimensions(self) -> None:
        """محاسبهٔ CBM و اوزان حجمی از روی ابعاد واقعی جدول."""
        total_cbm = 0.0
        total_air = 0.0
        for row in range(self.table_dims.rowCount()):
            length = self._to_float(self._cell_text(row, 2))
            width = self._to_float(self._cell_text(row, 3))
            height = self._to_float(self._cell_text(row, 4))
            quantity = int(self._to_float(self._cell_text(row, 5)))
            unit_cbm, row_cbm, air_weight, road_weight = self.viewmodel.calculate_row_metrics(
                length, width, height, quantity
            )
            total_cbm += row_cbm
            total_air += air_weight
            self._set_cell_text(row, 7, f"{unit_cbm:.4f}")
            self._set_cell_text(row, 8, f"{row_cbm:.3f}")
            self._set_cell_text(row, 9, f"{road_weight:.2f}")
            self._set_cell_text(row, 10, f"{air_weight:.2f}")
        self.lbl_sum_cbm.setText(f"CBM کلی کالا: {total_cbm:.3f} m³")
        self.lbl_sum_air.setText(f"وزن حجمی هوایی: {total_air:,.2f} kg")

    # ------------------------------------------------------------------
    # جستجوی مشتری
    # ------------------------------------------------------------------
    def search_customer(self) -> None:
        """جستجوی مشتری در پایگاه دادهٔ واقعی و پر کردن فیلدهای فرم."""
        code = self.txt_cust_code.text().strip()
        if not code:
            QMessageBox.warning(self, "خطا", "ابتدا کد مشتری را وارد کنید.")
            return
        try:
            customer = self.viewmodel.find_customer(code)
        except ShipmentServiceError as exc:
            QMessageBox.warning(self, "خطا", str(exc))
            return
        if not customer:
            QMessageBox.warning(self, "خطا", "مشتری با این کد در پایگاه داده یافت نشد.")
            return
        self.txt_cust_name.setText(customer.get("name", ""))
        self.txt_owner.setText(customer.get("owner", ""))
        self._update_summary()

    # ------------------------------------------------------------------
    # ثبت پرونده
    # ------------------------------------------------------------------
    def save_case(self) -> bool:
        """ذخیرهٔ پرونده در پایگاه داده.

        Returns
        -------
        bool
            ``True`` اگر ثبت موفق بوده باشد.
        """
        success, message, file_number = self.viewmodel.submit_record(self._build_payload())
        if not success:
            QMessageBox.warning(self, "خطا در ثبت پرونده", message)
            return False
        self._set_file_number(file_number)
        QMessageBox.information(self, "ثبت پرونده", message)
        return True

    def save_and_continue(self) -> None:
        """ثبت پرونده و سپس آماده‌سازی فرم برای پروندهٔ بعدی."""
        if not self.save_case():
            return
        self._reset_form()

    def cancel_case(self) -> None:
        """انصراف از ثبت و پاک‌سازی فرم."""
        answer = QMessageBox.question(
            self,
            "انصراف",
            "اطلاعات وارد‌شدهٔ فرم پاک شود؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._reset_form()

    def _build_payload(self) -> dict[str, Any]:
        """ساخت payload فرم برای سرویس (بدون هیچ مقدار ساختگی)."""
        dimensions = []
        for row in range(self.table_dims.rowCount()):
            length = self._to_float(self._cell_text(row, 2))
            width = self._to_float(self._cell_text(row, 3))
            height = self._to_float(self._cell_text(row, 4))
            quantity = int(self._to_float(self._cell_text(row, 5)))
            unit_cbm, total_cbm, air_weight, road_weight = self.viewmodel.calculate_row_metrics(
                length, width, height, quantity
            )
            dimensions.append(
                {
                    "row_no": row + 1,
                    "package_type": self._cell_text(row, 1),
                    "length_cm": length,
                    "width_cm": width,
                    "height_cm": height,
                    "quantity": quantity,
                    "unit_name": self._cell_text(row, 6),
                    "unit_cbm": unit_cbm,
                    "total_cbm": total_cbm,
                    "volumetric_weight_air": air_weight,
                    "volumetric_weight_road": road_weight,
                }
            )

        payload: dict[str, Any] = {
            "inquiry_number": self.txt_inquiry.text().strip() or None,
            "assigned_user": self.txt_user.text().strip() or None,
            "creation_date": self.txt_created.text().strip() or None,
            "customer_name": self.txt_cust_name.text().strip(),
            "cargo_owner": self.txt_owner.text().strip() or None,
            "operation_type": self.combo_op_type.currentData(),
            "transport_mode": self.combo_trans_mode.currentText(),
            "shipping_term": self.combo_shipping_term.currentText(),
            "vehicle_type": self.combo_vehicle.currentText(),
            "incoterm": self.combo_inco.currentText(),
            "status": self.combo_status.currentData(),
            "commercial_name": self.txt_commercial_name.text().strip() or None,
            "goods_description_fa": self.txt_cargo_fa.text().strip() or None,
            "goods_description_en": self.txt_cargo_en.text().strip() or None,
            "hs_code": self.txt_hs.text().strip() or None,
            "approx_cbm": self._to_float(self.txt_cbm_approx.text()),
            "package_type": self.combo_pack.currentText(),
            "imo_class": self.combo_imo.currentText(),
            "net_weight": self._to_float(self.txt_net_weight.text()),
            "unit_measure": self._to_float(self.txt_quantity.text()),
            "currency": self.combo_curr.currentText(),
            "invoice_value": self._to_float(self.txt_invoice_value.text()),
            "requires_license": self.chk_license.isChecked(),
            "adr_imo_class": self.combo_imo_adr.currentText(),
            "adr_packing_group": self.combo_pkg_adr.currentText(),
            "adr_technical_name": self.txt_technical_name.text().strip() or None,
            "adr_un_number": self.txt_un_number.text().strip() or None,
            "adr_proper_shipping_name": self.txt_proper_name.text().strip() or None,
            "adr_msds_file": self.txt_msds_file.text().strip() or None,
            "target_price": self._to_float(self.txt_target_price.text()),
            "target_currency": self.combo_target_currency.currentText(),
            "price_source_desc": self.txt_price_desc.text().strip() or None,
            "dimensions": dimensions,
        }
        for key, checkbox in self._service_checkboxes.items():
            payload[key] = checkbox.isChecked()
        return payload

    def _reset_form(self) -> None:
        """پاک‌سازی فرم برای ثبت پروندهٔ بعدی."""
        for widget in (
            self.txt_user,
            self.txt_inquiry,
            self.txt_owner,
            self.txt_cust_name,
            self.txt_cust_code,
            self.txt_commercial_name,
            self.txt_cargo_fa,
            self.txt_cargo_en,
            self.txt_hs,
            self.txt_cbm_approx,
            self.txt_net_weight,
            self.txt_quantity,
            self.txt_invoice_value,
            self.txt_un_number,
            self.txt_proper_name,
            self.txt_technical_name,
            self.txt_msds_file,
            self.txt_target_price,
            self.txt_price_desc,
        ):
            widget.clear()
        self.txt_created.setText(datetime.now().strftime("%Y/%m/%d"))
        self.chk_license.setChecked(False)
        for checkbox in self._service_checkboxes.values():
            checkbox.setChecked(False)
        self.table_dims.setRowCount(1)
        self._fill_dimension_row(0, 1)
        self.calculate_dimensions()
        self._set_file_number("")
        self._update_summary()

    # ------------------------------------------------------------------
    # خلاصه و شاخص‌ها
    # ------------------------------------------------------------------
    def _update_summary(self) -> None:
        """به‌روزرسانی خلاصهٔ زندهٔ پرونده از روی مقدار واقعی فیلدها."""
        self._summary_labels["file"].setText(f"شماره پرونده: {self._file_number or '—'}")
        self._summary_labels["inquiry"].setText(f"شماره استعلام: {self.txt_inquiry.text().strip() or '—'}")
        self._summary_labels["customer"].setText(f"مشتری: {self.txt_cust_name.text().strip() or '—'}")
        self._summary_labels["operation"].setText(f"نوع عملیات: {self.combo_op_type.currentText()}")
        self._summary_labels["transport"].setText(
            f"نوع حمل: {self.combo_trans_mode.currentText()} ({self.combo_shipping_term.currentText()})"
        )
        self._summary_labels["owner"].setText(f"مسئول پرونده: {self.txt_user.text().strip() or '—'}")
        self._summary_labels["created"].setText(f"تاریخ ایجاد: {self.txt_created.text().strip() or '—'}")
        self._summary_labels["status"].setText(f"وضعیت: {self.combo_status.currentText()}")

    def _set_file_number(self, file_number: str) -> None:
        """ثبت شمارهٔ واقعی پرونده (پس از ذخیرهٔ موفق)."""
        self._file_number = file_number or ""
        self.lbl_file_number.setText(self._file_number or "—")
        self._update_summary()

    def refresh_metrics(self) -> None:
        """بازخوانی شاخص‌های واقعی پرونده‌های حمل از ``DashboardQueryService``."""
        snapshot: DashboardSnapshot | None = self.load_snapshot()
        while self._metrics_layout.count():
            item = self._metrics_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

        if snapshot is None or not snapshot.has_data:
            reason = (
                snapshot.unavailable_reason
                if snapshot is not None and snapshot.unavailable_reason
                else "ارائه‌دهندهٔ دادهٔ داشبورد در دسترس نیست."
            )
            self._metrics_layout.addWidget(
                EmptyState(
                    title="داده‌ای برای نمایش وجود ندارد",
                    description=reason,
                )
            )
            return

        for metric in snapshot.metrics:
            try:
                trend = KpiTrend(metric.trend.value)
            except (AttributeError, ValueError):
                trend = KpiTrend.NEUTRAL
            self._metrics_layout.addWidget(
                KpiCard(
                    title=metric.label,
                    value=metric.value,
                    trend_text=metric.trend_text,
                    trend=trend,
                )
            )

    # ------------------------------------------------------------------
    # کمکی‌ها
    # ------------------------------------------------------------------
    @staticmethod
    def _to_float(text: str) -> float:
        """تبدیل امن متن به عدد (بدون استثنا)."""
        cleaned = (text or "").replace(",", "").replace("٬", "").strip()
        if not cleaned:
            return 0.0
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    def _cell_text(self, row: int, column: int) -> str:
        """متن یک سلول جدول (رشتهٔ خالی اگر خالی باشد)."""
        item = self.table_dims.item(row, column)
        return item.text().strip() if item is not None else ""

    def _set_cell_text(self, row: int, column: int, text: str) -> None:
        """نوشتن در یک سلول جدول."""
        item = self.table_dims.item(row, column)
        if item is None:
            item = QTableWidgetItem()
            self.table_dims.setItem(row, column, item)
        item.setText(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
