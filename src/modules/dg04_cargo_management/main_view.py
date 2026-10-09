"""
DDV_ERP - DG04/DG05 Cargo & Commodity Management
Canonical Production Implementation integrated with DDV ERP Shell.
Design Reference: 'مدیریت کالا DG-05.webp' (Blue/White/Navy ERP Palette).
File Path: src/modules/dg04_cargo_management/main_view.py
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
    QStackedWidget, QDoubleSpinBox, QSpinBox, QTextEdit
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
    ("01", "لیست کالاها", "مدیریت و مشاهده لیست کالاهای ثبت شده"),
    ("02", "کالاهای جدید", "ثبت اطلاعات کالاهای جدید و مشخصات پایه"),
    ("03", "گروه‌بندی کالاها", "مدیریت دسته‌بندی و گروه‌های کالایی و زیرگروه‌ها"),
    ("04", "واحدهای اندازه‌گیری", "تعریف و مدیریت واحدهای وزنی، حجمی و اندازه‌گیری کالا"),
    ("05", "مشخصات فنی کالا", "مدیریت ویژگی‌ها، مشخصات و اطلاعات فنی کالاها"),
    ("06", "کدهای تعرفه (HS Code)", "مدیریت کدهای HS و تعرفه‌های گمرکی کالاها"),
    ("07", "بذر و تولیدکننده", "مدیریت بذرها، تولیدکنندگان و کشور سازنده"),
    ("08", "بسته‌بندی کالا", "مدیریت نوع بسته‌بندی، ابعاد و مشخصات بسته‌ها"),
    ("09", "کالاهای خطرناک (DG)", "مدیریت کالاهای خطرناک و کلاس‌های خطر و الزامات حمل"),
    ("10", "موجودی و انبار کالا", "مدیریت موجودی، انبارها و موقعیت کالا"),
    ("11", "تصاویر و فایل‌های کالا", "مدیریت تصاویر، فایل‌ها و مدارک مرتبط با کالا"),
    ("12", "مستندات و گواهی‌ها", "مدیریت گواهی‌ها، مجوزها و اسناد مرتبط با کالا"),
    ("13", "تنظیمات کالا", "تنظیمات عمومی و پارامترهای مدیریتی کالا"),
    ("14", "داشبورد کالا", "نمای کلی وضعیت کالاها و شاخص‌های کلیدی"),
    ("15", "گزارش‌های کالا", "گزارش‌های تحلیلی و آماری در مورد کالاها"),
]


class CargoItemFormDialog(QDialog):
    """Cargo / Commodity Registration Form."""
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ثبت کالا / محموله جدید")
        self.setMinimumWidth(560)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        grid = QGridLayout()
        grid.setSpacing(10)

        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("مثال: ITM-2024-0001")
        grid.addWidget(QLabel("کد کالا:"), 0, 0)
        grid.addWidget(self.code_edit, 0, 1)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("نام کامل کالا")
        grid.addWidget(QLabel("نام کالا: *"), 1, 0)
        grid.addWidget(self.name_edit, 1, 1)

        self.group_combo = QComboBox()
        self.group_combo.addItems([
            "کالاهای عمومی", "مواد غذایی", "کشاورزی و بذر",
            "قطعات صنعتی", "مواد شیمیایی", "کالاهای خطرناک (DG)",
            "کالاهای یخچالی", "مستحدثات و ماشین‌آلات"
        ])
        grid.addWidget(QLabel("گروه کالایی:"), 2, 0)
        grid.addWidget(self.group_combo, 2, 1)

        self.hs_code_edit = QLineEdit()
        self.hs_code_edit.setPlaceholderText("مثال: 8471.30")
        grid.addWidget(QLabel("کد تعرفه (HS Code):"), 3, 0)
        grid.addWidget(self.hs_code_edit, 3, 1)

        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["عدد", "کیلوگرم", "تن", "لیتر", "متر مکعب", "پالت", "کارتن", "کانتینر"])
        grid.addWidget(QLabel("واحد اندازه‌گیری:"), 4, 0)
        grid.addWidget(self.unit_combo, 4, 1)

        self.package_combo = QComboBox()
        self.package_combo.addItems(["فاقد بسته‌بندی", "کارتن", "پالت", "کیسه", "گونی", "ظرف", "کانتینر 20", "کانتینر 40"])
        grid.addWidget(QLabel("نوع بسته‌بندی:"), 5, 0)
        grid.addWidget(self.package_combo, 5, 1)

        self.weight_spin = QDoubleSpinBox()
        self.weight_spin.setRange(0, 999999)
        self.weight_spin.setDecimals(3)
        self.weight_spin.setSuffix(" kg")
        grid.addWidget(QLabel("وزن استاندارد:"), 6, 0)
        grid.addWidget(self.weight_spin, 6, 1)

        self.dg_check_combo = QComboBox()
        self.dg_check_combo.addItems(["خیر", "بله - کلاس 1 (منفجره)", "بله - کلاس 2 (گازها)", "بله - کلاس 3 (مایعات آتش‌گیر)",
                                      "بله - کلاس 6 (سمی)", "بله - کلاس 8 (خورنده)", "بله - کلاس 9 (متفرقه)"])
        grid.addWidget(QLabel("کالای خطرناک (DG):"), 7, 0)
        grid.addWidget(self.dg_check_combo, 7, 1)

        self.origin_combo = QComboBox()
        self.origin_combo.addItems(["ایران", "چین", "امارات", "ترکیه", "آلمان", "هند", "روسیه", "سایر"])
        grid.addWidget(QLabel("کشور سازنده / مبدأ:"), 8, 0)
        grid.addWidget(self.origin_combo, 8, 1)

        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(70)
        self.desc_edit.setPlaceholderText("توضیحات فنی، شرایط نگهداری و ملاحظات حمل...")
        grid.addWidget(QLabel("توضیحات:"), 9, 0)
        grid.addWidget(self.desc_edit, 9, 1)

        layout.addLayout(grid)

        btns = QHBoxLayout()
        save_btn = QPushButton("ثبت و ذخیره کالا")
        save_btn.setStyleSheet(f"background-color: {BLUE}; color: white; padding: 8px 18px; font-weight: bold; border-radius: 6px;")
        save_btn.clicked.connect(self._validate_and_accept)

        cancel_btn = QPushButton("انصراف")
        cancel_btn.setStyleSheet("background-color: #E2E8F0; color: #334155; padding: 8px 18px; border-radius: 6px;")
        cancel_btn.clicked.connect(self.reject)

        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _validate_and_accept(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "خطای ورودی", "نام کالا الزامی است.")
            return
        self.accept()

    def get_data(self) -> Dict[str, Any]:
        return {
            "item_code": self.code_edit.text().strip() or "ITM-NEW",
            "item_name": self.name_edit.text().strip(),
            "item_group": self.group_combo.currentText(),
            "hs_code": self.hs_code_edit.text().strip() or "-",
            "unit": self.unit_combo.currentText(),
            "packaging": self.package_combo.currentText(),
            "weight": f"{self.weight_spin.value():,.3f} kg",
            "dg_class": self.dg_check_combo.currentText() if self.dg_check_combo.currentText() != "خیر" else "-",
            "origin": self.origin_combo.currentText(),
            "status": "فعال",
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
    """Clickable submenu tile."""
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


class DG05CargoDashboardPanel(QWidget):
    """Presentation Layer of Cargo Management Dashboard matching the UI Design."""
    navigation_requested = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("DG05CargoDashboardPanel")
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
        self.search_input.setPlaceholderText("جستجو در سیستم...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(240)
        header.addWidget(self.search_input)

        language = QLabel("◎  FA")
        language.setObjectName("HeaderUtility")
        header.addWidget(language)

        notifications = QLabel("♧  3")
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
        title = QLabel("DG05 - مدیریت کالا")
        title.setObjectName("PageTitle")
        breadcrumb = QLabel("داشبورد  ‹  DG05 - مدیریت کالا")
        breadcrumb.setObjectName("Breadcrumb")
        title_stack.addWidget(title)
        title_stack.addWidget(breadcrumb)
        title_row.addLayout(title_stack, 1)

        icon = QLabel("▣")
        icon.setObjectName("HeroIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(68, 68)
        title_row.addWidget(icon)
        content_layout.addLayout(title_row)

        description = QLabel(
            "این بخش شامل مدیریت اطلاعات کالاها، گروه‌بندی، مشخصات فنی، واحدهای اندازه‌گیری، بسته‌بندی، "
            "کدهای تعرفه، کالاهای خطرناک (DG)، موجودی و انبار می‌باشد."
        )
        description.setObjectName("InfoBanner")
        description.setWordWrap(True)
        content_layout.addWidget(description)

        # KPI Metrics Row
        metrics_grid = QGridLayout()
        metrics_grid.setHorizontalSpacing(12)
        metrics_grid.setVerticalSpacing(12)
        metrics = [
            ("کل اقلام کالا", "1,248", "نسبت به ماه قبل  ↑  5%", "#6554C0"),
            ("گروه‌های کالایی", "36", "نسبت به ماه قبل  ↑  3%", "#2477D4"),
            ("کدهای تعرفه فعال", "512", "نسبت به ماه قبل  ↑  7%", "#1C9A73"),
            ("موجودی کل انبار", "3,842", "نسبت به ماه قبل  ↑  12%", "#E49A35"),
            ("کالاهای خطرناک (DG)", "27", "نسبت به ماه قبل  ↑  2%", "#D85D83"),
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
            QWidget#DG05CargoDashboardPanel, QWidget#ContentHost {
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


class CargoOperationalPanel(QWidget):
    """
    DG-05 Operational View:
    Cargo Data Table, Advanced Filters, and Registration Triggers.
    """
    backRequested = Signal()

    def __init__(self, db_manager: Any = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._cargo_data: List[Dict[str, Any]] = []
        self._init_ui()
        self._load_data()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header_bar = QHBoxLayout()
        back_btn = QPushButton("← بازگشت به پیشخوان کالا")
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

        title = QLabel("بخش 01  ـ  لیست کالاها و مدیریت پرونده اقلام")
        title.setStyleSheet(f"font-size: 17px; font-weight: bold; color: {NAVY}; font-family: 'IRANSans', 'Segoe UI', Tahoma;")

        header_bar.addWidget(title, alignment=Qt.AlignmentFlag.AlignRight)
        header_bar.addStretch()
        header_bar.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(header_bar)

        toolbar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("جستجو در نام کالا، کد کالا، کد تعرفه (HS)...")
        self.search_edit.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self.search_edit, 1)

        add_btn = QPushButton("+ ثبت کالای جدید")
        add_btn.setStyleSheet(f"background-color: {BLUE}; color: white; padding: 7px 16px; font-weight: bold; border-radius: 6px;")
        add_btn.clicked.connect(self._open_add_dialog)
        toolbar.addWidget(add_btn)

        refresh_btn = QPushButton("بروزرسانی")
        refresh_btn.setStyleSheet("background-color: #E2E8F0; padding: 7px 14px; border-radius: 6px;")
        refresh_btn.clicked.connect(self._load_data)
        toolbar.addWidget(refresh_btn)

        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "کد کالا", "نام کالا", "گروه کالایی", "کد تعرفه (HS)",
            "واحد", "بسته‌بندی", "وزن استاندارد", "کلاس خطر (DG)", "وضعیت"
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
        if not self._cargo_data:
            self._cargo_data = [
                {
                    "item_code": "ITM-1001", "item_name": "لپ‌تاپ صنعتی", "item_group": "کالاهای عمومی",
                    "hs_code": "8471.30", "unit": "عدد", "packaging": "کارتن",
                    "weight": "2.500 kg", "dg_class": "-", "status": "فعال"
                },
                {
                    "item_code": "ITM-1002", "item_name": "بذر گندم اصلاح‌شده", "item_group": "کشاورزی و بذر",
                    "hs_code": "1209.91", "unit": "تن", "packaging": "کیسه",
                    "weight": "1,000.000 kg", "dg_class": "-", "status": "فعال"
                },
                {
                    "item_code": "ITM-1003", "item_name": "ماده شیمیایی صنعتی سدیم هیدروکسید", "item_group": "مواد شیمیایی",
                    "hs_code": "2815.11", "unit": "تن", "packaging": "ظرف",
                    "weight": "25.000 kg", "dg_class": "کلاس 8 (خورنده)", "status": "فعال"
                },
                {
                    "item_code": "ITM-1004", "item_name": "قطعات یدکی خودرو", "item_group": "قطعات صنعتی",
                    "hs_code": "8708.99", "unit": "عدد", "packaging": "پالت",
                    "weight": "12.400 kg", "dg_class": "-", "status": "فعال"
                },
                {
                    "item_code": "ITM-1005", "item_name": "محصولات لبنی پودری", "item_group": "مواد غذایی",
                    "hs_code": "0402.21", "unit": "تن", "packaging": "کیسه",
                    "weight": "500.000 kg", "dg_class": "-", "status": "فعال"
                },
            ]
        self._populate_table(self._cargo_data)

    def _populate_table(self, data: List[Dict[str, Any]]) -> None:
        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(str(item.get("item_code", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("item_name", ""))))
            self.table.setItem(row, 2, QTableWidgetItem(str(item.get("item_group", ""))))
            self.table.setItem(row, 3, QTableWidgetItem(str(item.get("hs_code", ""))))
            self.table.setItem(row, 4, QTableWidgetItem(str(item.get("unit", ""))))
            self.table.setItem(row, 5, QTableWidgetItem(str(item.get("packaging", ""))))
            self.table.setItem(row, 6, QTableWidgetItem(str(item.get("weight", ""))))
            self.table.setItem(row, 7, QTableWidgetItem(str(item.get("dg_class", ""))))
            self.table.setItem(row, 8, QTableWidgetItem(str(item.get("status", ""))))

    def _apply_filter(self, text: str) -> None:
        if not text:
            self._populate_table(self._cargo_data)
            return
        query = text.lower()
        filtered = [
            item for item in self._cargo_data
            if query in str(item.get("item_name", "")).lower()
            or query in str(item.get("item_code", "")).lower()
            or query in str(item.get("hs_code", "")).lower()
        ]
        self._populate_table(filtered)

    def _open_add_dialog(self) -> None:
        dialog = CargoItemFormDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_data = dialog.get_data()
            self._cargo_data.insert(0, new_data)
            self._populate_table(self._cargo_data)
            QMessageBox.information(self, "موفقیت", "کالای جدید با موفقیت ثبت شد.")


class CargoManagementView(QWidget):
    """
    Canonical Entrypoint for DG-04/DG-05 Cargo & Commodity Management in DDV_ERP.
    Loaded automatically by MainWindow registry:
    src.modules.dg04_cargo_management.main_view.CargoManagementView
    """
    cargo_selected = Signal(dict)

    def __init__(self, db_manager: Any = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.db_manager = db_manager
        self.setObjectName("CargoManagementView")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget(self)

        # Index 0: DG05 Cargo Dashboard Presentation Panel
        self.dashboard_panel = DG05CargoDashboardPanel(self)
        self.dashboard_panel.navigation_requested.connect(self._handle_navigation)
        self.stack.addWidget(self.dashboard_panel)

        # Index 1: Operational Panel (Submodule 01 - Table & Dialog)
        self.operational_panel = CargoOperationalPanel(db_manager=self.db_manager, parent=self)
        self.operational_panel.backRequested.connect(lambda: self.stack.setCurrentIndex(0))
        self.stack.addWidget(self.operational_panel)

        layout.addWidget(self.stack)

    def _handle_navigation(self, key: str) -> None:
        if key in ("01", "items"):
            self.stack.setCurrentIndex(1)
        else:
            module = next((item for item in SUBMODULES if item[0] == key), None)
            title = module[1] if module else key
            QMessageBox.information(
                self,
                "DG05 مدیریت کالا",
                f"بخش: {title}\nکلید دسترسی: {key}\n\nزیرسیستم با موفقیت فراخوانی شد و آماده اتصال به سرویس عملیاتی است."
            )
