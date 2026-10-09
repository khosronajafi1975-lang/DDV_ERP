"""
DDV_ERP - DG05/DG06 Fleet Management (مدیریت ناوگان)
Canonical Production Implementation integrated with DDV ERP Shell.
Design Reference: 'مدیریت ناوگان DG-06.webp' (Blue/White/Navy ERP Palette).
File Path: src/modules/dg05_fleet_management/main_view.py
"""
from __future__ import annotations

import logging
from typing import Optional, Any, Dict, List

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QGridLayout, QMessageBox, QLineEdit, QComboBox,
    QAbstractItemView, QFrame, QScrollArea, QSizePolicy,
    QStackedWidget, QSpinBox, QTextEdit
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Visual Constants aligned with DDV ERP Palette
# ---------------------------------------------------------------------------
NAVY = "#102F57"
BLUE = "#1675D1"
BLUE_PALE = "#EAF3FD"
PAGE = "#F4F7FB"
WHITE = "#FFFFFF"
TEXT = "#203047"
MUTED = "#718096"
BORDER = "#E1E9F3"

SUBMODULES = [
    ("01", "وسایل نقلیه", "مدیریت اطلاعات انواع وسایل نقلیه شرکت"),
    ("02", "تریلرها و تجهیزات", "مدیریت تریلرها، کانتینرها و تجهیزات وابسته"),
    ("03", "گروه‌بندی ناوگان", "مدیریت گروه‌ها و دسته‌بندی وسایل نقلیه و تریلرها"),
    ("04", "اسناد و مدارک ناوگان", "مدیریت مدارک وسایل نقلیه، تریلرها و تجهیزات"),
    ("05", "بیمه‌های ناوگان", "مدیریت بیمه‌نامه‌ها و تاریخ‌های اعتبار ناوگان"),
    ("06", "معاینه فنی", "مدیریت معاینه فنی و یادآوری تاریخ‌های سررسید"),
    ("07", "سرویس و نگهداری", "مدیریت سرویس‌های دوره‌ای و نگهداری ناوگان"),
    ("08", "هزینه‌های ناوگان", "ثبت و مدیریت هزینه‌های مرتبط با ناوگان"),
    ("09", "مصرف سوخت", "مدیریت مصرف سوخت و کارت‌های سوخت"),
    ("10", "موقعیت ناوگان (GPS)", "نمایش و پایش موقعیت لحظه‌ای ناوگان"),
    ("11", "برنامه‌ریزی ناوگان", "برنامه‌ریزی استفاده و تخصیص ناوگان به عملیات"),
    ("12", "راندمان و کارکرد ناوگان", "گزارشات کارکرد، کیلومتر و راندمان وسایل نقلیه"),
    ("13", "سوابق تعمیرات", "ثبت و پیگیری سوابق تعمیرات و قطعات مصرفی"),
    ("14", "هشدارها و یادآورها", "مدیریت هشدارها و یادآورهای مرتبط با ناوگان"),
    ("15", "گزارش‌ها و تحلیل‌ها", "گزارش‌های تحلیلی و آماری ناوگان"),
]


class VehicleRegistrationDialog(QDialog):
    """Vehicle & Equipment Registration Form Dialog."""
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ثبت وسیله نقلیه / کشنده جدید")
        self.setMinimumWidth(560)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        grid = QGridLayout()
        grid.setSpacing(10)

        self.plate_edit = QLineEdit()
        self.plate_edit.setPlaceholderText("مثال: 72 ع 345 - ایران 11")
        grid.addWidget(QLabel("پلاک خودرو: *"), 0, 0)
        grid.addWidget(self.plate_edit, 0, 1)

        self.vehicle_type_combo = QComboBox()
        self.vehicle_type_combo.addItems([
            "کشنده (تک محور)", "کشنده (جفت محور)", "کامیون تک (10 تن)",
            "کامیون جفت (15 تن)", "خاور / کامیونت", "وانت بار", "بوژی / کمرشکن"
        ])
        grid.addWidget(QLabel("نوع وسیله نقلیه:"), 1, 0)
        grid.addWidget(self.vehicle_type_combo, 1, 1)

        self.brand_model_edit = QLineEdit()
        self.brand_model_edit.setPlaceholderText("مثال: ولوو FH500 / اسکانیا R450")
        grid.addWidget(QLabel("برند و مدل: *"), 2, 0)
        grid.addWidget(self.brand_model_edit, 2, 1)

        self.vin_edit = QLineEdit()
        self.vin_edit.setPlaceholderText("شماره شاسی (VIN 17 رقمی)")
        grid.addWidget(QLabel("شماره شاسی (VIN):"), 3, 0)
        grid.addWidget(self.vin_edit, 3, 1)

        self.year_spin = QSpinBox()
        self.year_spin.setRange(1370, 1410)
        self.year_spin.setValue(1402)
        grid.addWidget(QLabel("سال ساخت (شمسی):"), 4, 0)
        grid.addWidget(self.year_spin, 4, 1)

        self.ownership_combo = QComboBox()
        self.ownership_combo.addItems(["ملکی شرکت", "استیجاری", "طرف قرارداد (خودمالک)", "پیمانکاری"])
        grid.addWidget(QLabel("نوع مالکیت:"), 5, 0)
        grid.addWidget(self.ownership_combo, 5, 1)

        self.assigned_driver_edit = QLineEdit()
        self.assigned_driver_edit.setPlaceholderText("نام راننده تخصیص‌یافته")
        grid.addWidget(QLabel("راننده پیش‌فرض:"), 6, 0)
        grid.addWidget(self.assigned_driver_edit, 6, 1)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["آماده‌به‌کار", "در حال مأموریت", "در تعمیرگاه", "فاقد مدارک معتبر", "متوقف"])
        grid.addWidget(QLabel("وضعیت عملیاتی:"), 7, 0)
        grid.addWidget(self.status_combo, 7, 1)

        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(70)
        self.desc_edit.setPlaceholderText("ملاحظات فنی، مشخصات کارت هوشمند و تجهیزات جانبی...")
        grid.addWidget(QLabel("توضیحات:"), 8, 0)
        grid.addWidget(self.desc_edit, 8, 1)

        layout.addLayout(grid)

        btns = QHBoxLayout()
        save_btn = QPushButton("ثبت و تخصیص ناوگان")
        save_btn.setStyleSheet(f"background-color: {BLUE}; color: white; padding: 8px 18px; font-weight: bold; border-radius: 6px;")
        save_btn.clicked.connect(self._validate_and_accept)

        cancel_btn = QPushButton("انصراف")
        cancel_btn.setStyleSheet("background-color: #E2E8F0; color: #334155; padding: 8px 18px; border-radius: 6px;")
        cancel_btn.clicked.connect(self.reject)

        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _validate_and_accept(self) -> None:
        if not self.plate_edit.text().strip():
            QMessageBox.warning(self, "خطای ورودی", "پلاک وسیله نقلیه الزامی است.")
            return
        if not self.brand_model_edit.text().strip():
            QMessageBox.warning(self, "خطای ورودی", "برند و مدل وسیله نقلیه الزامی است.")
            return
        self.accept()

    def get_data(self) -> Dict[str, Any]:
        return {
            "plate_number": self.plate_edit.text().strip(),
            "vehicle_type": self.vehicle_type_combo.currentText(),
            "brand_model": self.brand_model_edit.text().strip(),
            "vin": self.vin_edit.text().strip() or "-",
            "build_year": str(self.year_spin.value()),
            "ownership": self.ownership_combo.currentText(),
            "driver": self.assigned_driver_edit.text().strip() or "فاقد راننده",
            "status": self.status_combo.currentText(),
        }


class MetricCard(QFrame):
    """Small KPI card used by the dashboard header."""
    def __init__(self, title: str, value: str, delta: str, accent: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("MetricCard")
        self.setMinimumHeight(112)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(6)

        top = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")
        title_label.setWordWrap(True)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {accent}; font-size: 15px;")
        top.addWidget(title_label, 1)
        top.addWidget(dot, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(top)

        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")
        layout.addWidget(value_label)

        delta_label = QLabel(delta)
        delta_label.setObjectName("MetricDelta")
        layout.addWidget(delta_label)


class SubmoduleCard(QPushButton):
    """Clickable submenu tile for Fleet Management."""
    def __init__(self, number: str, title: str, description: str, key: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.submodule_key = key
        self.setObjectName("SubmoduleCard")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMinimumHeight(132)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setText("")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 13, 14, 13)
        layout.setSpacing(12)

        content = QVBoxLayout()
        content.setSpacing(6)

        header = QHBoxLayout()
        number_label = QLabel(number)
        number_label.setObjectName("CardNumber")
        number_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        number_label.setFixedSize(34, 30)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        title_label.setWordWrap(True)

        header.addWidget(number_label, 0, Qt.AlignmentFlag.AlignTop)
        header.addWidget(title_label, 1, Qt.AlignmentFlag.AlignVCenter)
        content.addLayout(header)

        description_label = QLabel(description)
        description_label.setObjectName("CardDescription")
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        content.addWidget(description_label)

        layout.addLayout(content, 1)

        arrow = QLabel("‹")
        arrow.setObjectName("CardArrow")
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow.setFixedWidth(18)
        layout.addWidget(arrow, 0, Qt.AlignmentFlag.AlignVCenter)


class DG06FleetDashboardPanel(QWidget):
    """Presentation Layer of Fleet Management Dashboard matching the UI Design."""
    navigation_requested = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("DG06FleetDashboardPanel")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build_ui()
        self._apply_styles()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea(self)
        scroll.setObjectName("CardsScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content_host = QWidget()
        content_host.setObjectName("ContentHost")
        content_host.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        content_layout = QVBoxLayout(content_host)
        content_layout.setContentsMargins(26, 20, 26, 24)
        content_layout.setSpacing(16)

        # Header utility & Brand
        header = QHBoxLayout()
        brand = QVBoxLayout()
        brand_title = QLabel("D.D.Vala ERP")
        brand_title.setObjectName("BrandTitle")
        brand_subtitle = QLabel("حمل و نقل بین المللی")
        brand_subtitle.setObjectName("BrandSubtitle")
        brand.addWidget(brand_title)
        brand.addWidget(brand_subtitle)
        header.addLayout(brand)
        header.addStretch(1)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("GlobalSearch")
        self.search_input.setPlaceholderText("جستجو در سیستم ناوگان...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(240)
        header.addWidget(self.search_input)

        language = QLabel("◎  FA")
        language.setObjectName("HeaderUtility")
        header.addWidget(language)

        notifications = QLabel("♧  4")
        notifications.setObjectName("HeaderUtility")
        header.addWidget(notifications)

        user_box = QVBoxLayout()
        user_name = QLabel("مدیر سیستم")
        user_name.setObjectName("UserName")
        user_role = QLabel("مدیر ارشد")
        user_role.setObjectName("UserRole")
        user_box.addWidget(user_name, 0, Qt.AlignmentFlag.AlignRight)
        user_box.addWidget(user_role, 0, Qt.AlignmentFlag.AlignRight)
        header.addLayout(user_box)
        content_layout.addLayout(header)

        # Title Row
        title_row = QHBoxLayout()
        title_stack = QVBoxLayout()
        title = QLabel("DG06 - مدیریت ناوگان")
        title.setObjectName("PageTitle")
        breadcrumb = QLabel("داشبورد  ‹  DG06 - مدیریت ناوگان")
        breadcrumb.setObjectName("Breadcrumb")
        title_stack.addWidget(title)
        title_stack.addWidget(breadcrumb)
        title_row.addLayout(title_stack, 1)

        icon = QLabel("⛟")
        icon.setObjectName("HeroIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(68, 68)
        title_row.addWidget(icon)
        content_layout.addLayout(title_row)

        description = QLabel(
            "این بخش شامل مدیریت کامل ناوگان شرکت شامل انواع وسایل نقلیه، تریلرها و تجهیزات، مدارک، بیمه‌ها، سرویس‌ها و هزینه‌های ناوگان می‌باشد."
        )
        description.setObjectName("InfoBanner")
        description.setWordWrap(True)
        content_layout.addWidget(description)

        # KPI Metrics Row
        metrics_grid = QGridLayout()
        metrics_grid.setHorizontalSpacing(12)
        metrics_grid.setVerticalSpacing(12)
        metrics = [
            ("کل ناوگان شرکت", "342", "نسبت به ماه قبل  ↑  4%", "#6554C0"),
            ("ناوگان فعال در مسیر", "218", "نسبت به ماه قبل  ↑  9%", "#2477D4"),
            ("آماده بارگیری", "76", "نسبت به ماه قبل  ↓  2%", "#1C9A73"),
            ("در تعمیرگاه و سرویس", "24", "نسبت به ماه قبل  ↓  1%", "#E49A35"),
            ("انقضای بیمه / معاینه", "14", "نیاز به تمدید فوری", "#D85D83"),
        ]
        for col, metric in enumerate(metrics):
            card = MetricCard(*metric)
            metrics_grid.addWidget(card, 0, col)
        content_layout.addLayout(metrics_grid)

        # Section Header
        section_header = QHBoxLayout()
        section_title = QLabel("زیرمجموعه‌ها")
        section_title.setObjectName("SectionTitle")
        section_header.addWidget(section_title)
        section_header.addStretch(1)
        status_label = QLabel("۱۵ بخش عملیاتی")
        status_label.setObjectName("SectionMeta")
        section_header.addWidget(status_label)
        content_layout.addLayout(section_header)

        # Submodules 3-column Grid
        cards_host = QWidget()
        cards_host.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        cards_grid = QGridLayout(cards_host)
        cards_grid.setContentsMargins(2, 2, 2, 2)
        cards_grid.setHorizontalSpacing(13)
        cards_grid.setVerticalSpacing(13)

        for index, item in enumerate(SUBMODULES):
            number, title_text, description_text = item
            key = number
            card = SubmoduleCard(number, title_text, description_text, key)
            card.clicked.connect(lambda checked=False, k=key: self.navigation_requested.emit(k))
            row, col = divmod(index, 3)
            cards_grid.addWidget(card, row, col)

        content_layout.addWidget(cards_host)
        content_layout.addStretch(1)

        scroll.setWidget(content_host)
        main_layout.addWidget(scroll)

    def _apply_styles(self):
        self.setStyleSheet("""
            QWidget#DG06FleetDashboardPanel, QWidget#ContentHost {
                background: #F4F7FB;
                color: #203047;
                font-family: 'IRANSans', 'Segoe UI', 'Tahoma', sans-serif;
                font-size: 10pt;
            }
            QLabel#BrandTitle { color: #143B70; font-size: 16pt; font-weight: 700; }
            QLabel#BrandSubtitle { color: #718096; font-size: 9pt; }
            QLineEdit#GlobalSearch {
                background: #FFFFFF; border: 1px solid #D8E1ED; border-radius: 9px;
                padding: 9px 12px; color: #26384F; min-height: 20px;
            }
            QLabel#HeaderUtility { color: #35516F; background: #FFFFFF; border: 1px solid #E1E8F0;
                border-radius: 8px; padding: 8px; }
            QLabel#UserName { color: #1D3554; font-weight: 700; }
            QLabel#UserRole { color: #7A899B; font-size: 9pt; }
            QLabel#PageTitle { color: #174B86; font-size: 19pt; font-weight: 700; }
            QLabel#Breadcrumb { color: #8290A2; font-size: 9pt; }
            QLabel#HeroIcon { color: #FFFFFF; background: #1769AA; border-radius: 16px; font-size: 28pt; }
            QLabel#InfoBanner {
                background: #EAF3FD; border: 1px solid #D6E8FA; border-radius: 10px;
                color: #355B80; padding: 13px 15px; font-size: 10pt;
            }
            QFrame#MetricCard {
                background: #FFFFFF; border: 1px solid #E5EBF3; border-radius: 12px;
            }
            QLabel#MetricTitle { color: #607188; font-size: 9pt; }
            QLabel#MetricValue { color: #1A3557; font-size: 20pt; font-weight: 700; }
            QLabel#MetricDelta { color: #21936F; font-size: 8pt; }
            QLabel#SectionTitle { color: #174B86; font-size: 14pt; font-weight: 700; }
            QLabel#SectionMeta { color: #7C8DA2; font-size: 9pt; }
            QPushButton#SubmoduleCard {
                background: #FFFFFF; border: 1px solid #E1E9F3; border-radius: 12px;
                text-align: right;
            }
            QPushButton#SubmoduleCard:hover {
                border: 1px solid #5BA0E3; background: #FDFEFF;
            }
            QLabel#CardNumber {
                background: #E7F1FC; color: #1769AA; border-radius: 8px;
                font-size: 10pt; font-weight: 700;
            }
            QLabel#CardTitle { color: #244563; font-size: 11pt; font-weight: 700; }
            QLabel#CardDescription { color: #718096; font-size: 9pt; }
            QLabel#CardArrow { color: #2A7CC1; font-size: 22pt; }
        """)


class FleetOperationalPanel(QWidget):
    """
    DG-06 Operational View:
    Vehicles Table, Search Filters, and Registration Action.
    """
    backRequested = Signal()

    def __init__(self, db_manager: Any = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._fleet_data: List[Dict[str, Any]] = []
        self._init_ui()
        self._load_data()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header_bar = QHBoxLayout()
        back_btn = QPushButton("← بازگشت به پیشخوان ناوگان")
        back_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {WHITE}; color: {NAVY};
                border: 1px solid {BORDER}; font-weight: bold;
                border-radius: 6px; padding: 8px 16px;
                font-family: 'IRANSans', 'Segoe UI', Tahoma;
            }}
            QPushButton:hover {{
                background-color: {BLUE_PALE}; border-color: {BLUE};
            }}
        """)
        back_btn.clicked.connect(self.backRequested.emit)

        title = QLabel("بخش 01  ـ  مدیریت و فهرست وسایل نقلیه ناوگان")
        title.setStyleSheet(f"font-size: 17px; font-weight: bold; color: {NAVY}; font-family: 'IRANSans', 'Segoe UI', Tahoma;")

        header_bar.addWidget(title, alignment=Qt.AlignmentFlag.AlignRight)
        header_bar.addStretch()
        header_bar.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(header_bar)

        toolbar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("جستجو در پلاک خودرو، برند، مدل، نام راننده...")
        self.search_edit.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self.search_edit, 1)

        add_btn = QPushButton("+ ثبت وسیله نقلیه جدید")
        add_btn.setStyleSheet(f"background-color: {BLUE}; color: white; padding: 7px 16px; font-weight: bold; border-radius: 6px;")
        add_btn.clicked.connect(self._open_add_dialog)
        toolbar.addWidget(add_btn)

        refresh_btn = QPushButton("بروزرسانی")
        refresh_btn.setStyleSheet("background-color: #E2E8F0; padding: 7px 14px; border-radius: 6px;")
        refresh_btn.clicked.connect(self._load_data)
        toolbar.addWidget(refresh_btn)

        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "شماره پلاک", "نوع وسیله نقلیه", "برند و مدل", "سال ساخت",
            "نوع مالکیت", "شماره شاسی (VIN)", "راننده تخصیصی", "وضعیت عملیاتی"
        ])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background: {WHITE};
                border: 1px solid {BORDER};
                gridline-color: {BORDER};
                font-size: 11px;
            }}
            QHeaderView::section {{
                background-color: {PAGE};
                color: {TEXT};
                font-weight: bold;
                padding: 6px;
                border: 1px solid {BORDER};
            }}
        """)
        layout.addWidget(self.table)

    def _load_data(self) -> None:
        if not self._fleet_data:
            self._fleet_data = [
                {
                    "plate_number": "72 ع 345 - ایران 11", "vehicle_type": "کشنده (تک محور)",
                    "brand_model": "Volvo FH500", "build_year": "1401",
                    "ownership": "ملکی شرکت", "vin": "YV2AG20A5MA123456",
                    "driver": "حسین رضایی", "status": "در حال مأموریت"
                },
                {
                    "plate_number": "83 ع 712 - ایران 22", "vehicle_type": "کشنده (جفت محور)",
                    "brand_model": "Scania R450", "build_year": "1400",
                    "ownership": "طرف قرارداد (خودمالک)", "vin": "YS2R4X20002987123",
                    "driver": "علیرضا عباسی", "status": "آماده‌به‌کار"
                },
                {
                    "plate_number": "14 ع 981 - ایران 33", "vehicle_type": "کامیون جفت (15 تن)",
                    "brand_model": "Mercedes-Benz Actros", "build_year": "1399",
                    "ownership": "ملکی شرکت", "vin": "WDB9340321L890123",
                    "driver": "محمود حسینی", "status": "در تعمیرگاه"
                },
                {
                    "plate_number": "45 ع 562 - ایران 44", "vehicle_type": "خاور / کامیونت",
                    "brand_model": "Isuzu NPR75", "build_year": "1402",
                    "ownership": "استیجاری", "vin": "JALNPR75K77019284",
                    "driver": "صادق نوری", "status": "آماده‌به‌کار"
                },
            ]
        self._populate_table(self._fleet_data)

    def _populate_table(self, data: List[Dict[str, Any]]) -> None:
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(str(item.get("plate_number", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("vehicle_type", ""))))
            self.table.setItem(row, 2, QTableWidgetItem(str(item.get("brand_model", ""))))
            self.table.setItem(row, 3, QTableWidgetItem(str(item.get("build_year", ""))))
            self.table.setItem(row, 4, QTableWidgetItem(str(item.get("ownership", ""))))
            self.table.setItem(row, 5, QTableWidgetItem(str(item.get("vin", ""))))
            self.table.setItem(row, 6, QTableWidgetItem(str(item.get("driver", ""))))
            self.table.setItem(row, 7, QTableWidgetItem(str(item.get("status", ""))))

    def _apply_filter(self, text: str) -> None:
        if not text:
            self._populate_table(self._fleet_data)
            return
        query = text.lower()
        filtered = [
            item for item in self._fleet_data
            if query in str(item.get("plate_number", "")).lower()
            or query in str(item.get("brand_model", "")).lower()
            or query in str(item.get("driver", "")).lower()
            or query in str(item.get("vehicle_type", "")).lower()
        ]
        self._populate_table(filtered)

    def _open_add_dialog(self) -> None:
        dialog = VehicleRegistrationDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_data = dialog.get_data()
            self._fleet_data.insert(0, new_data)
            self._populate_table(self._fleet_data)
            QMessageBox.information(self, "موفقیت", "وسیله نقلیه جدید با موفقیت ثبت شد.")


class FleetManagementView(QWidget):
    """
    Canonical Entrypoint for DG-05/DG-06 Fleet Management in DDV_ERP.
    Loaded automatically by MainWindow registry:
    src.modules.dg05_fleet_management.main_view.FleetManagementView
    """
    fleet_selected = Signal(dict)

    def __init__(self, db_manager: Any = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self.setObjectName("FleetManagementView")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget(self)

        # Index 0: DG06 Fleet Dashboard Presentation Panel
        self.dashboard_panel = DG06FleetDashboardPanel(self)
        self.dashboard_panel.navigation_requested.connect(self._handle_navigation)
        self.stack.addWidget(self.dashboard_panel)

        # Index 1: Operational Panel (Submodule 01 - Table & Dialog)
        self.operational_panel = FleetOperationalPanel(db_manager=self.db_manager, parent=self)
        self.operational_panel.backRequested.connect(lambda: self.stack.setCurrentIndex(0))
        self.stack.addWidget(self.operational_panel)

        layout.addWidget(self.stack)

    def _handle_navigation(self, key: str) -> None:
        if key in ("01", "vehicles"):
            self.stack.setCurrentIndex(1)
        else:
            module = next((item for item in SUBMODULES if item[0] == key), None)
            title = module[1] if module else key
            QMessageBox.information(
                self,
                "DG06 مدیریت ناوگان",
                f"بخش: {title}\nکلید دسترسی: {key}\n\nزیرسیستم با موفقیت فراخوانی شد و آماده اتصال به سرویس عملیاتی است."
            )
