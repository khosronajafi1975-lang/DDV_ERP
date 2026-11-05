# -*- coding: utf-8 -*-
"""D.D.Vala ERP - DG02: ویوی مدیریت مشتریان (Customer Management View).
طراحی نهایی بر اساس مرجع سازمانی با تم روشن، فیلترهای پشته‌ای (Stacked Labels)، 
جدول سیزده ستونی استاندارد دارای چک‌باکس، دکمه‌های عملیاتی ردیف و حذف فوکوس سلول.
"""

from __future__ import annotations

import logging
from typing import Optional, Dict, Any, List

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
    QMessageBox,
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QFormLayout,
    QDialogButtonBox,
)

logger = logging.getLogger("DDV_ERP.Modules.DG02.Views.CustomerManagement")

__all__ = ["CustomerManagementView"]


class CustomerManagementView(QWidget):
    """ویوی مدیریت مشتریان ماژول CRM منطبق بر استانداردهای بصری و صنعتی DDV_ERP."""

    record_submitted = Signal(str, dict)
    record_updated = Signal(str, dict)
    record_deleted = Signal(str)
    back_to_crm_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("background-color: #F8FAFC; color: #1E293B; font-family: 'Segoe UI', Tahoma, sans-serif;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(14)

        # ۱. هدر اصلی (سرفصل سمت راست، کلید بازگشت سمت چپ)
        main_layout.addLayout(self._build_top_header())

        # ۲. نوار ابزار عملیات اصلی (Action Toolbar)
        main_layout.addLayout(self._build_action_toolbar())

        # ۳. پنل فیلترهای جستجو و تاریخ (کادر محصور با لیبل بالای ورودی‌ها)
        main_layout.addWidget(self._build_filter_panel())

        # ۴. جدول استاندارد داده‌ها (۱۳ ستون با چک‌باکس و عملیات)
        main_layout.addWidget(self._build_data_table(), 1)

        # ۵. نوار پایین (آمار و صفحه‌بندی)
        main_layout.addLayout(self._build_footer_bar())

    def _build_top_header(self) -> QHBoxLayout:
        """ساخت هدر اصلی: سرفصل در راست و دکمه بازگشت در چپ."""
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # سرفصل مدیریت مشتریان در بالا سمت راست
        lbl_title = QLabel("👥 مدیریت مشتریان")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0F172A;")
        layout.addWidget(lbl_title)

        layout.addStretch()

        # کلید بازگشت به داشبورد CRM در سمت چپ کادر
        self.btn_back = QPushButton("← بازگشت به داشبورد CRM")
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #2563EB;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 7px 16px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #EFF6FF;
                border-color: #2563EB;
            }
        """)
        self.btn_back.clicked.connect(self.back_to_crm_requested.emit)
        layout.addWidget(self.btn_back)

        return layout

    def _build_action_toolbar(self) -> QHBoxLayout:
        """ساخت نوار ابزار دکمه‌های عملیاتی مطابق تصویر نمونه."""
        layout = QHBoxLayout()
        layout.setSpacing(8)

        self.btn_new = QPushButton("+ مشتری جدید")
        self.btn_new.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        self.btn_new.clicked.connect(self.open_new_customer_dialog)
        layout.addWidget(self.btn_new)

        self.btn_edit = QPushButton("✏️ ویرایش")
        self.btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_edit.setStyleSheet(self._toolbar_button_style())
        self.btn_edit.clicked.connect(self._on_toolbar_edit_clicked)
        layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("🗑️ حذف")
        self.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_delete.setStyleSheet(self._toolbar_button_style())
        self.btn_delete.clicked.connect(self._on_toolbar_delete_clicked)
        layout.addWidget(self.btn_delete)

        self.btn_print = QPushButton("🖨️ چاپ")
        self.btn_print.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_print.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_print)

        self.btn_excel = QPushButton("📊 خروجی Excel ˅")
        self.btn_excel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_excel.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #059669;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 7px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #F0FDF4;
                border-color: #059669;
            }
        """)
        layout.addWidget(self.btn_excel)

        self.btn_email = QPushButton("✉️ ارسال ایمیل ˅")
        self.btn_email.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_email.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_email)

        self.btn_report = QPushButton("📈 گزارش ˅")
        self.btn_report.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_report.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_report)

        self.btn_more = QPushButton("⋮ بیشتر")
        self.btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_more.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_more)

        layout.addStretch()
        return layout

    def _build_filter_panel(self) -> QFrame:
        """ساخت پنل فیلترها با برچسب بالای هر ویجت و تراز دقیق بر اساس تصویر ۱."""
        panel_card = QFrame()
        panel_card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }
        """)
        card_layout = QVBoxLayout(panel_card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(10)

        # ردیف اول فیلتر: جستجوی متنی در راست، فیلتر پیشرفته در چپ
        row_top = QHBoxLayout()
        row_top.setSpacing(10)

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("🔍 جستجوی نام مشتری، کد مشتری، کد اقتصادی...")
        self.txt_search.setStyleSheet(self._input_style())
        self.txt_search.setFixedHeight(36)
        row_top.addWidget(self.txt_search, 1)

        btn_adv_filter = QPushButton("فیلتر پیشرفته ✕")
        btn_adv_filter.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_adv_filter.setStyleSheet("""
            QPushButton {
                background-color: #F8FAFC;
                color: #2563EB;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #EFF6FF;
            }
        """)
        row_top.addWidget(btn_adv_filter)
        card_layout.addLayout(row_top)

        # ردیف دوم فیلتر: پارامترها با عنوان در بالا و کادر بازشو در پایین
        row_bottom = QHBoxLayout()
        row_bottom.setSpacing(8)

        # ۱. نوع مشتری
        self.combo_type = QComboBox()
        self.combo_type.addItems(["همه", "شرکت", "حقیقی", "دولتی"])
        self.combo_type.setStyleSheet(self._combo_style())
        row_bottom.addWidget(self._wrap_filter_field("نوع مشتری", self.combo_type))

        # ۲. نوع شروع
        self.combo_category = QComboBox()
        self.combo_category.addItems(["همه", "صادراتی", "وارداتی", "ترانزیت"])
        self.combo_category.setStyleSheet(self._combo_style())
        row_bottom.addWidget(self._wrap_filter_field("نوع شروع", self.combo_category))

        # ۳. کشور
        self.combo_country = QComboBox()
        self.combo_country.addItems(["همه", "ایران", "چین", "امارات", "ترکیه", "آلمان", "روسیه"])
        self.combo_country.setStyleSheet(self._combo_style())
        row_bottom.addWidget(self._wrap_filter_field("کشور", self.combo_country))

        # ۴. وضعیت
        self.combo_status = QComboBox()
        self.combo_status.addItems(["همه", "فعال", "غیرفعال"])
        self.combo_status.setStyleSheet(self._combo_style())
        row_bottom.addWidget(self._wrap_filter_field("وضعیت", self.combo_status))

        # ۵. گروه مشتری
        self.combo_group = QComboBox()
        self.combo_group.addItems(["همه", "صادراتی", "وارداتی", "شرکتی", "دولتی", "مدیران"])
        self.combo_group.setStyleSheet(self._combo_style())
        row_bottom.addWidget(self._wrap_filter_field("گروه مشتری", self.combo_group))

        # ۶. از تاریخ ثبت
        self.txt_date_from = QLineEdit("1404/01/01")
        self.txt_date_from.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_date_from.setStyleSheet(self._input_style())
        row_bottom.addWidget(self._wrap_filter_field("از تاریخ ثبت", self.txt_date_from))

        # ۷. تا تاریخ ثبت
        self.txt_date_to = QLineEdit("1404/06/28")
        self.txt_date_to.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_date_to.setStyleSheet(self._input_style())
        row_bottom.addWidget(self._wrap_filter_field("تا تاریخ ثبت", self.txt_date_to))

        # دکمه‌های کنترل فیلتر در سمت چپ
        btn_container = QWidget()
        btn_container_layout = QVBoxLayout(btn_container)
        btn_container_layout.setContentsMargins(0, 0, 0, 0)
        btn_container_layout.setSpacing(4)
        
        lbl_spacer = QLabel("")
        lbl_spacer.setFixedHeight(14)
        btn_container_layout.addWidget(lbl_spacer)
        
        actions_inner = QHBoxLayout()
        actions_inner.setSpacing(6)

        btn_reset = QPushButton("↺ پاک کردن")
        btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset.setStyleSheet(self._toolbar_button_style())
        btn_reset.clicked.connect(self._on_filter_reset)

        btn_apply = QPushButton("اعمال فیلتر")
        btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_apply.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        btn_apply.clicked.connect(self._on_filter_apply)

        actions_inner.addWidget(btn_reset)
        actions_inner.addWidget(btn_apply)
        btn_container_layout.addLayout(actions_inner)

        row_bottom.addWidget(btn_container)
        card_layout.addLayout(row_bottom)

        return panel_card

    def _wrap_filter_field(self, label_text: str, widget: QWidget) -> QWidget:
        """بسته‌بندی عمودی: برچسب در بالا و ورودی در پایین."""
        box = QWidget()
        box_layout = QVBoxLayout(box)
        box_layout.setContentsMargins(0, 0, 0, 0)
        box_layout.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setStyleSheet("color: #475569; font-size: 11px; font-weight: bold;")
        box_layout.addWidget(lbl)
        box_layout.addWidget(widget)

        return box

    def _build_data_table(self) -> QTableWidget:
        """ساخت جدول استاندارد داده‌ها با ۱۳ ستون و حذف کامل فوکوس کادری."""
        self.table = QTableWidget()
        self.table.setColumnCount(13)
        self.table.setHorizontalHeaderLabels([
            "", "ردیف", "کد مشتری", "نام مشتری", "نوع مشتری", "کشور",
            "شهر", "تلفن", "ایمیل", "نماینده", "گروه مشتری", "وضعیت", "عملیات"
        ])

        # حذف کامل رندر فوکوس روی سلول‌ها جهت جلوگیری از ایجاد حاشیه کادر سیاه/نقطه‌چین
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # نام مشتری کشیده شود

        # عرض ستون‌ها
        self.table.setColumnWidth(0, 42)   # چک‌باکس
        self.table.setColumnWidth(1, 48)   # ردیف
        self.table.setColumnWidth(2, 85)   # کد مشتری
        self.table.setColumnWidth(4, 85)   # نوع مشتری
        self.table.setColumnWidth(5, 95)   # کشور
        self.table.setColumnWidth(6, 85)   # شهر
        self.table.setColumnWidth(7, 115)  # تلفن
        self.table.setColumnWidth(8, 160)  # ایمیل
        self.table.setColumnWidth(9, 110)  # نماینده
        self.table.setColumnWidth(10, 95)  # گروه مشتری
        self.table.setColumnWidth(11, 90)  # وضعیت
        self.table.setColumnWidth(12, 105) # عملیات

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                gridline-color: #F1F5F9;
                color: #1E293B;
                outline: none;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #475569;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #E2E8F0;
                font-weight: bold;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 6px;
                border-bottom: 1px solid #F1F5F9;
                outline: none;
            }
            QTableWidget::item:focus {
                border: none;
                outline: none;
            }
            QTableWidget::item:selected {
                background-color: #EFF6FF;
                color: #1E293B;
                border: none;
                outline: none;
            }
        """)

        self._populate_sample_data()
        return self.table

    def _populate_sample_data(self) -> None:
        """بارگذاری داده‌های واقعی نمونه مطابق تصویر دوم و سوم."""
        sample_records: List[Dict[str, str]] = [
            {"row": "1", "code": "C-0001", "name": "آریا تجارت پارس", "type": "شرکت", "country": "ایران 🇮🇷", "city": "تهران", "phone": "021-88556677", "email": "info@ariatrade.com", "agent": "آژانس ایران", "group": "صادراتی", "status": "فعال"},
            {"row": "2", "code": "C-0002", "name": "رویان لجستیک", "type": "حقیقی", "country": "چین 🇨🇳", "city": "مشهد", "phone": "021-44228811", "email": "sales@royan-co.com", "agent": "شرکت سامان", "group": "وارداتی", "status": "غیرفعال"},
            {"row": "3", "code": "C-0003", "name": "پرشین لجستیک", "type": "شرکت", "country": "ایران 🇮🇷", "city": "مشهد", "phone": "021-33559900", "email": "info@persianlog.com", "agent": "آژانس پارس", "group": "شرکتی", "status": "فعال"},
            {"row": "4", "code": "C-0004", "name": "سپهر نین تجارت", "type": "شرکت", "country": "چین 🇩🇪", "city": "اصفهان", "phone": "021-77889900", "email": "marketing@sepanir.com", "agent": "-", "group": "دولتی", "status": "فعال"},
            {"row": "5", "code": "C-0005", "name": "فولاد تهران", "type": "شرکت", "country": "ایران 🇦🇪", "city": "تبریز", "phone": "021-66778855", "email": "export@tehransteel.ir", "agent": "شرکت بین‌المللی", "group": "صادراتی", "status": "غیرفعال"},
            {"row": "6", "code": "C-0006", "name": "بهار تجارت", "type": "شرکت", "country": "آلمان 🇩🇪", "city": "تهران", "phone": "021-44663322", "email": "info@bahar-trade.com", "agent": "آژانس ایران", "group": "صادراتی", "status": "فعال"},
            {"row": "7", "code": "C-0007", "name": "آسیا فود", "type": "دولتی", "country": "ایران 🇮🇷", "city": "تهران", "phone": "021-55887766", "email": "sales@asiafood.ir", "agent": "آژانس پارس", "group": "وارداتی", "status": "فعال"},
            {"row": "8", "code": "C-0008", "name": "کیمیا صنعت", "type": "شرکت", "country": "امارات 🇹🇷", "city": "اصفهان", "phone": "021-88224411", "email": "info@kimia-co.com", "agent": "-", "group": "وارداتی", "status": "فعال"},
            {"row": "9", "code": "C-0009", "name": "سایپا صادرات", "type": "دولتی", "country": "ترکیه 🇦🇪", "city": "شیراز", "phone": "021-99001122", "email": "contact@saipaexport.com", "agent": "شرکت سامان", "group": "دولتی", "status": "فعال"},
            {"row": "10", "code": "C-0010", "name": "الوند تجارت", "type": "دولتی", "country": "روسیه 🇷🇺", "city": "شیراز", "phone": "021-77334455", "email": "info@alvandtrade.com", "agent": "آژانس ایران", "group": "مدیران", "status": "فعال"},
        ]

        self.table.setRowCount(len(sample_records))
        for row_idx, record in enumerate(sample_records):
            self.table.setRowHeight(row_idx, 42)

            # ستون ۰: چک‌باکس انتخاب
            cb_container = QWidget()
            cb_layout = QHBoxLayout(cb_container)
            cb_layout.setContentsMargins(0, 0, 0, 0)
            cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cb = QCheckBox()
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb.setStyleSheet("""
                QCheckBox::indicator {
                    width: 16px;
                    height: 16px;
                    border: 1px solid #CBD5E1;
                    border-radius: 4px;
                    background-color: #FFFFFF;
                }
                QCheckBox::indicator:checked {
                    background-color: #2563EB;
                    border-color: #2563EB;
                }
            """)
            cb_layout.addWidget(cb)
            self.table.setCellWidget(row_idx, 0, cb_container)

            # ستون‌های متنی ۱ تا ۱۰
            text_keys = ["row", "code", "name", "type", "country", "city", "phone", "email", "agent", "group"]
            for col_idx, key in enumerate(text_keys, start=1):
                item = QTableWidgetItem(record[key])
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

            # ستون ۱۱: برچسب وضعیت (Badge تگی فعال / غیرفعال)
            status_container = QWidget()
            status_layout = QHBoxLayout(status_container)
            status_layout.setContentsMargins(0, 0, 0, 0)
            status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            lbl_status = QLabel(record["status"])
            lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_status.setFixedSize(62, 24)
            if record["status"] == "فعال":
                lbl_status.setStyleSheet("background-color: #DCFCE7; color: #166534; border-radius: 4px; font-weight: bold; font-size: 11px;")
            else:
                lbl_status.setStyleSheet("background-color: #FEE2E2; color: #991B1B; border-radius: 4px; font-weight: bold; font-size: 11px;")
            status_layout.addWidget(lbl_status)
            self.table.setCellWidget(row_idx, 11, status_container)

            # ستون ۱۲: عملیات (مشاهده، ویرایش مستقیم، منو)
            ops_container = QWidget()
            ops_layout = QHBoxLayout(ops_container)
            ops_layout.setContentsMargins(4, 2, 4, 2)
            ops_layout.setSpacing(4)
            ops_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            btn_row_view = QPushButton("👁️")
            btn_row_view.setToolTip("مشاهده پرونده مشتری")
            btn_row_view.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_row_view.setFixedSize(26, 26)
            btn_row_view.setStyleSheet(self._action_icon_style())
            btn_row_view.clicked.connect(lambda checked=False, d=record: self.view_customer_dossier(d))

            btn_row_edit = QPushButton("✏️")
            btn_row_edit.setToolTip("ویرایش اطلاعات مشتری")
            btn_row_edit.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_row_edit.setFixedSize(26, 26)
            btn_row_edit.setStyleSheet(self._action_icon_style())
            btn_row_edit.clicked.connect(lambda checked=False, d=record: self.open_edit_customer_dialog(d))

            btn_row_menu = QPushButton("⋮")
            btn_row_menu.setToolTip("عملیات بیشتر")
            btn_row_menu.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_row_menu.setFixedSize(26, 26)
            btn_row_menu.setStyleSheet(self._action_icon_style())

            ops_layout.addWidget(btn_row_view)
            ops_layout.addWidget(btn_row_edit)
            ops_layout.addWidget(btn_row_menu)
            self.table.setCellWidget(row_idx, 12, ops_container)

    def _build_footer_bar(self) -> QHBoxLayout:
        """ساخت نوار پاورقی شامل آمار رکوردها، کنترل صفحه‌بندی و دکمه خروجی."""
        layout = QHBoxLayout()

        combo_page_size = QComboBox()
        combo_page_size.addItems(["نمایش ۱۰ رکورد", "نمایش ۲۵ رکورد", "نمایش ۵۰ رکورد"])
        combo_page_size.setStyleSheet(self._combo_style())
        layout.addWidget(combo_page_size)

        lbl_count = QLabel("تعداد کل رکوردها: ۱۲۵")
        lbl_count.setStyleSheet("color: #64748B; font-size: 12px; font-weight: bold; margin-right: 8px;")
        layout.addWidget(lbl_count)

        layout.addStretch()

        pagination_layout = QHBoxLayout()
        pagination_layout.setSpacing(4)

        btn_prev = QPushButton("‹")
        btn_prev.setFixedSize(28, 28)
        btn_prev.setStyleSheet(self._toolbar_button_style())
        pagination_layout.addWidget(btn_prev)

        for p in ["1", "2", "3", "4", "5", "...", "13"]:
            btn_page = QPushButton(p)
            btn_page.setFixedSize(28, 28)
            if p == "1":
                btn_page.setStyleSheet("""
                    QPushButton {
                        background-color: #2563EB;
                        color: #FFFFFF;
                        border: 1px solid #2563EB;
                        border-radius: 4px;
                        font-weight: bold;
                        font-size: 12px;
                    }
                """)
            else:
                btn_page.setStyleSheet(self._toolbar_button_style())
            pagination_layout.addWidget(btn_page)

        btn_next = QPushButton("›")
        btn_next.setFixedSize(28, 28)
        btn_next.setStyleSheet(self._toolbar_button_style())
        pagination_layout.addWidget(btn_next)

        layout.addLayout(pagination_layout)

        lbl_showing = QLabel("نمایش ۱ - ۱۰ از ۱۲۵ مورد")
        lbl_showing.setStyleSheet("color: #64748B; font-size: 12px; margin-right: 12px;")
        layout.addWidget(lbl_showing)

        return layout

    # =========================================================================
    # استایل‌های کمکی و متدهای کمکی (Helper Styles)
    # =========================================================================

    def _toolbar_button_style(self) -> str:
        return """
            QPushButton {
                background-color: #FFFFFF;
                color: #475569;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 7px 12px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #F8FAFC;
                color: #0F172A;
                border-color: #94A3B8;
            }
        """

    def _input_style(self) -> str:
        return """
            QLineEdit {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border-color: #2563EB;
            }
        """

    def _combo_style(self) -> str:
        return """
            QComboBox {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 12px;
                min-width: 100px;
            }
            QComboBox:focus {
                border-color: #2563EB;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top left;
                width: 20px;
                border-left: none;
            }
        """

    def _action_icon_style(self) -> str:
        return """
            QPushButton {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #EFF6FF;
                border-color: #2563EB;
            }
        """

    def _dialog_btn_style(self) -> str:
        return """
            QPushButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """

    # =========================================================================
    # اکشن‌ها و هندلرهای دیالوگ (ویرایش، ایجاد، فیلتر)
    # =========================================================================

    def open_new_customer_dialog(self) -> None:
        """باز کردن فرم ورود اطلاعات ثبت مشتری جدید."""
        dialog = QDialog(self)
        dialog.setWindowTitle("ثبت پرونده مشتری جدید")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setFixedWidth(460)
        dialog.setStyleSheet("background-color: #FFFFFF; color: #1E293B;")

        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(12)

        txt_code = QLineEdit("C-0011")
        txt_code.setStyleSheet(self._input_style())
        txt_name = QLineEdit()
        txt_name.setPlaceholderText("نام کامل شخص یا شرکت")
        txt_name.setStyleSheet(self._input_style())

        cmb_type = QComboBox()
        cmb_type.addItems(["شرکت", "حقیقی", "دولتی"])
        cmb_type.setStyleSheet(self._combo_style())

        txt_phone = QLineEdit()
        txt_phone.setStyleSheet(self._input_style())
        txt_email = QLineEdit()
        txt_email.setStyleSheet(self._input_style())

        form.addRow("کد مشتری:", txt_code)
        form.addRow("نام مشتری:", txt_name)
        form.addRow("نوع مشتری:", cmb_type)
        form.addRow("شماره تلفن:", txt_phone)
        form.addRow("پست الکترونیکی:", txt_email)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.setStyleSheet(self._dialog_btn_style())
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = {
                "code": txt_code.text(),
                "name": txt_name.text(),
                "type": cmb_type.currentText(),
                "phone": txt_phone.text(),
                "email": txt_email.text(),
            }
            self.record_submitted.emit(txt_code.text(), payload)
            QMessageBox.information(self, "موفقیت", f"مشتری جدید با کد {txt_code.text()} در سامانه ثبت گردید.")

    def open_edit_customer_dialog(self, cust_data: Dict[str, str]) -> None:
        """باز کردن مستقیم محتویات اطلاعات همان مشتری جهت ویرایش."""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"ویرایش اطلاعات مشتری — {cust_data.get('name')}")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setFixedWidth(500)
        dialog.setStyleSheet("background-color: #FFFFFF; color: #1E293B;")

        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(12)

        txt_code = QLineEdit(cust_data.get("code", ""))
        txt_code.setReadOnly(True)
        txt_code.setStyleSheet(self._input_style() + "background-color: #F1F5F9;")

        txt_name = QLineEdit(cust_data.get("name", ""))
        txt_name.setStyleSheet(self._input_style())

        cmb_type = QComboBox()
        cmb_type.addItems(["شرکت", "حقیقی", "دولتی"])
        cmb_type.setCurrentText(cust_data.get("type", "شرکت"))
        cmb_type.setStyleSheet(self._combo_style())

        txt_phone = QLineEdit(cust_data.get("phone", ""))
        txt_phone.setStyleSheet(self._input_style())

        txt_email = QLineEdit(cust_data.get("email", ""))
        txt_email.setStyleSheet(self._input_style())

        cmb_status = QComboBox()
        cmb_status.addItems(["فعال", "غیرفعال"])
        cmb_status.setCurrentText(cust_data.get("status", "فعال"))
        cmb_status.setStyleSheet(self._combo_style())

        form.addRow("کد پرونده:", txt_code)
        form.addRow("نام کامل مشتری:", txt_name)
        form.addRow("نوع شخصیت:", cmb_type)
        form.addRow("تلفن تماس:", txt_phone)
        form.addRow("ایمیل سازمانی:", txt_email)
        form.addRow("وضعیت پرونده:", cmb_status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.setStyleSheet(self._dialog_btn_style())
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_payload = {
                "code": txt_code.text(),
                "name": txt_name.text(),
                "type": cmb_type.currentText(),
                "phone": txt_phone.text(),
                "email": txt_email.text(),
                "status": cmb_status.currentText(),
            }
            self.record_updated.emit(txt_code.text(), updated_payload)
            QMessageBox.information(self, "به‌روزرسانی", f"تغییرات پرونده «{txt_name.text()}» با موفقیت ثبت گردید.")

    def view_customer_dossier(self, cust_data: Dict[str, str]) -> None:
        """مشاهده جزئیات پرونده مشتری."""
        QMessageBox.information(
            self,
            "پرونده مشتری",
            f"مشخصات کامل مشتری:\n\n"
            f"• نام: {cust_data.get('name')}\n"
            f"• کد: {cust_data.get('code')}\n"
            f"• تلفن: {cust_data.get('phone')}\n"
            f"• ایمیل: {cust_data.get('email')}"
        )

    def _on_toolbar_edit_clicked(self) -> None:
        """ویرایش رکورد انتخاب‌شده از نوار ابزار بالا."""
        QMessageBox.information(self, "ویرایش", "لطفاً از ستون عملیات در انتهای هر ردیف، روی دکمه ویرایش ✏️ کلیک کنید.")

    def _on_toolbar_delete_clicked(self) -> None:
        """حذف رکوردهای انتخاب‌شده."""
        QMessageBox.warning(self, "حذف", "لطفاً موارد مورد نظر را با چک‌باکس انتخاب و سپس حذف کنید.")

    def _on_filter_apply(self) -> None:
        """اعمال فیلترهای جستجو."""
        logger.info("Applying customer filters...")

    def _on_filter_reset(self) -> None:
        """پاکسازی فیلترها."""
        self.txt_search.clear()
        self.combo_type.setCurrentIndex(0)
        self.combo_category.setCurrentIndex(0)
        self.combo_country.setCurrentIndex(0)
        self.combo_status.setCurrentIndex(0)
        self.combo_group.setCurrentIndex(0)
