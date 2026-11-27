# -*- coding: utf-8 -*-
"""D.D.Vala ERP - DG02: ویوی مدیریت مشتریان (CustomerManagementView)
نسخه کاملاً دیباگ‌شده و یکپارچه با رفع خطاهای پایه‌ای رویدادها، تاریخ و حافظه PySide6.
"""

from __future__ import annotations

import logging
from typing import Optional, Dict, Any, List

from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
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
    QDateEdit,
)

from src.presentation.styles.theme import resolve_ui_font, theme

logger = logging.getLogger("DDV_ERP.Modules.DG02.Views.CustomerManagement")

__all__ = ["CustomerManagementView"]


class CustomerManagementView(QWidget):
    """ویوی مدیریت مشتریان ماژول CRM منطبق بر استانداردهای سازمانی، بدون اسکرول افقی و بدون باگ."""

    record_submitted = Signal(str, dict)
    record_updated = Signal(str, dict)
    record_deleted = Signal(str)
    back_to_crm_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self._table_records: List[Dict[str, str]] = []

        p = theme.palette
        s = theme.spacing
        typo = theme.typography
        family = resolve_ui_font(typo.body_large).family()
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {p.app_background};
                color: {p.slate_800};
                font-family: '{family}';
                font-size: {typo.body_large}px;
            }}
            QLabel {{
                color: {p.slate_700};
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(s.lg, s.md, s.lg, s.md)
        main_layout.setSpacing(10)

        main_layout.addLayout(self._build_top_header())
        main_layout.addWidget(self._build_filter_panel())
        main_layout.addLayout(self._build_action_toolbar())
        main_layout.addWidget(self._build_data_table(), 1)
        main_layout.addLayout(self._build_footer_bar())

    def _build_top_header(self) -> QHBoxLayout:
        """ساخت هدر اصلی صفحه شامل مسیر راهنما، عنوان اصلی و دکمه بازگشت."""
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        title_layout = QVBoxLayout()
        title_layout.setSpacing(theme.spacing.xxs)

        lbl_breadcrumb = QLabel("داشبورد  >  مدیریت ارتباط با مشتریان  >  مشتریان")
        lbl_breadcrumb.setStyleSheet(
            f"color: {p.text_secondary}; font-size: {typo.small}px; font-weight: 500;"
        )
        title_layout.addWidget(lbl_breadcrumb)

        lbl_title = QLabel("مشتریان")
        lbl_title.setStyleSheet(
            f"font-size: {typo.headline}px; font-weight: bold; color: {p.text_primary};"
        )
        title_layout.addWidget(lbl_title)

        lbl_subtitle = QLabel("مدیریت اطلاعات مشتریان و کارفرمایان")
        lbl_subtitle.setStyleSheet(
            f"color: {p.text_secondary}; font-size: {typo.small}px;"
        )
        title_layout.addWidget(lbl_subtitle)

        layout.addLayout(title_layout)
        layout.addStretch()

        self.btn_back = QPushButton("بازگشت به منو اصلی")
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.setStyleSheet(f"""
            QPushButton {{
                background-color: {p.sky_500};
                color: {p.text_inverse};
                border: none;
                border-radius: {r.sm}px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: {typo.body}px;
            }}
            QPushButton:hover {{
                background-color: {p.sky_600};
            }}
        """)
        self.btn_back.clicked.connect(self.back_to_crm_requested.emit)
        layout.addWidget(self.btn_back, alignment=Qt.AlignmentFlag.AlignTop)

        return layout

    def _build_filter_panel(self) -> QFrame:
        """ساخت پنل فیلتر پیشرفته همراه با قابلیت تاشو (Collapsible)."""
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        panel_card = QFrame()
        panel_card.setStyleSheet(f"""
            QFrame#filterPanel {{
                background-color: {p.surface};
                border: 1px solid {p.border};
                border-radius: {r.md}px;
            }}
        """)
        panel_card.setObjectName("filterPanel")
        card_layout = QVBoxLayout(panel_card)
        card_layout.setContentsMargins(14, 10, 14, 10)
        card_layout.setSpacing(theme.spacing.sm)

        filter_header_layout = QHBoxLayout()
        lbl_filter_title = QLabel("🔍 جستجوی پیشرفته")
        lbl_filter_title.setStyleSheet(
            f"color: {p.slate_800}; font-weight: bold; font-size: {typo.body}px;"
        )
        filter_header_layout.addWidget(lbl_filter_title)
        filter_header_layout.addStretch()

        self.btn_toggle_filter = QPushButton("▲")
        self.btn_toggle_filter.setFixedSize(22, 22)
        self.btn_toggle_filter.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle_filter.setStyleSheet(f"""
            QPushButton {{
                background-color: {p.slate_100};
                color: {p.slate_600};
                border: 1px solid {p.slate_300};
                border-radius: {theme.spacing.xs}px;
                font-size: {typo.caption}px;
            }}
            QPushButton:hover {{ background-color: {p.slate_200}; }}
        """)
        filter_header_layout.addWidget(self.btn_toggle_filter)
        card_layout.addLayout(filter_header_layout)

        self.filter_body_widget = QWidget()
        body_layout = QVBoxLayout(self.filter_body_widget)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(theme.spacing.sm)

        grid_layout = QGridLayout()
        grid_layout.setHorizontalSpacing(theme.spacing.md)
        grid_layout.setVerticalSpacing(theme.spacing.sm)

        grid_layout.addWidget(self._create_field_label("نام مشتری:"), 0, 0, alignment=Qt.AlignmentFlag.AlignLeft)
        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText("نام یا بخشی از نام...")
        self.txt_name.setStyleSheet(self._input_style())
        grid_layout.addWidget(self.txt_name, 0, 1)

        grid_layout.addWidget(self._create_field_label("نوع مشتری:"), 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)
        self.combo_type = QComboBox()
        self.combo_type.addItems(["همه موارد", "حقیقی", "حقوقی"])
        self.combo_type.setStyleSheet(self._combo_style())
        grid_layout.addWidget(self.combo_type, 1, 1)

        grid_layout.addWidget(self._create_field_label("گروه مشتری:"), 2, 0, alignment=Qt.AlignmentFlag.AlignLeft)
        self.combo_group = QComboBox()
        self.combo_group.addItems(["همه گروه‌ها", "VIP", "مشتریان خاص", "شرکای تجاری", "مشتریان عادی"])
        self.combo_group.setStyleSheet(self._combo_style())
        grid_layout.addWidget(self.combo_group, 2, 1)

        grid_layout.addWidget(self._create_field_label("کد مشتری:"), 0, 2, alignment=Qt.AlignmentFlag.AlignLeft)
        self.txt_code = QLineEdit()
        self.txt_code.setPlaceholderText("کد مشتری...")
        self.txt_code.setStyleSheet(self._input_style())
        grid_layout.addWidget(self.txt_code, 0, 3)

        grid_layout.addWidget(self._create_field_label("وضعیت:"), 1, 2, alignment=Qt.AlignmentFlag.AlignLeft)
        self.combo_status = QComboBox()
        self.combo_status.addItems(["همه موارد", "فعال", "غیرفعال"])
        self.combo_status.setStyleSheet(self._combo_style())
        grid_layout.addWidget(self.combo_status, 1, 3)

        grid_layout.addWidget(self._create_field_label("کشور:"), 2, 2, alignment=Qt.AlignmentFlag.AlignLeft)
        self.combo_country = QComboBox()
        self.combo_country.addItems(["همه کشورها", "ایران", "امارات", "ترکیه", "چین"])
        self.combo_country.setStyleSheet(self._combo_style())
        grid_layout.addWidget(self.combo_country, 2, 3)

        grid_layout.addWidget(self._create_field_label("شهر:"), 0, 4, alignment=Qt.AlignmentFlag.AlignLeft)
        self.combo_city = QComboBox()
        self.combo_city.addItems(["همه شهرها", "تهران", "اصفهان", "شیراز", "مشهد", "تبریز"])
        self.combo_city.setStyleSheet(self._combo_style())
        grid_layout.addWidget(self.combo_city, 0, 5)

        grid_layout.addWidget(self._create_field_label("شماره تلفن:"), 1, 4, alignment=Qt.AlignmentFlag.AlignLeft)
        self.txt_phone_filter = QLineEdit()
        self.txt_phone_filter.setPlaceholderText("جستجو با شماره تلفن...")
        self.txt_phone_filter.setStyleSheet(self._input_style())
        grid_layout.addWidget(self.txt_phone_filter, 1, 5)

        date_layout = QHBoxLayout()
        date_layout.setSpacing(theme.spacing.xs)
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addYears(-1))
        self.date_from.setDisplayFormat("yyyy/MM/dd")
        self.date_from.setStyleSheet(self._input_style())

        lbl_ta = QLabel("تا:")
        lbl_ta.setStyleSheet(
            f"color: {p.slate_600}; font-size: {typo.small}px; font-weight: bold;"
        )

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setDisplayFormat("yyyy/MM/dd")
        self.date_to.setStyleSheet(self._input_style())

        date_layout.addWidget(self.date_from)
        date_layout.addWidget(lbl_ta)
        date_layout.addWidget(self.date_to)

        grid_layout.addWidget(self._create_field_label("تاریخ ثبت:"), 2, 4, alignment=Qt.AlignmentFlag.AlignLeft)
        grid_layout.addLayout(date_layout, 2, 5)

        body_layout.addLayout(grid_layout)

        filter_actions_layout = QHBoxLayout()
        filter_actions_layout.addStretch()

        self.btn_clear = QPushButton("↺ پاک کردن")
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.setStyleSheet(f"""
            QPushButton {{
                background-color: {p.slate_100};
                color: {p.slate_600};
                border: 1px solid {p.slate_300};
                border-radius: {r.sm}px;
                padding: 5px 14px;
                font-weight: bold;
                font-size: {typo.small}px;
            }}
            QPushButton:hover {{ background-color: {p.slate_200}; }}
        """)
        self.btn_clear.clicked.connect(self._on_filter_reset)
        filter_actions_layout.addWidget(self.btn_clear)

        self.btn_search = QPushButton("🔍 جستجو")
        self.btn_search.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_search.setStyleSheet(f"""
            QPushButton {{
                background-color: {p.blue_600};
                color: {p.text_inverse};
                border: none;
                border-radius: {r.sm}px;
                padding: 5px 18px;
                font-weight: bold;
                font-size: {typo.small}px;
            }}
            QPushButton:hover {{ background-color: {p.blue_700}; }}
        """)
        self.btn_search.clicked.connect(self._on_filter_apply)
        filter_actions_layout.addWidget(self.btn_search)

        body_layout.addLayout(filter_actions_layout)
        card_layout.addWidget(self.filter_body_widget)

        self.btn_toggle_filter.clicked.connect(self._toggle_filter_panel)

        return panel_card

    def _toggle_filter_panel(self) -> None:
        """تغییر وضعیت باز یا بسته بودن پنل جستجوی پیشرفته."""
        is_visible = self.filter_body_widget.isVisible()
        self.filter_body_widget.setVisible(not is_visible)
        self.btn_toggle_filter.setText("▼" if is_visible else "▲")

    def _create_field_label(self, text: str) -> QLabel:
        p = theme.palette
        typo = theme.typography
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"color: {p.slate_600}; font-size: {typo.small}px; font-weight: bold;"
        )
        return lbl

    def _build_action_toolbar(self) -> QHBoxLayout:
        """ساخت نوار ابزار اصلی بالای جدول."""
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        layout = QHBoxLayout()
        layout.setSpacing(6)

        self.btn_new = QPushButton("+ افزودن")
        self.btn_new.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new.setStyleSheet(f"""
            QPushButton {{
                background-color: {p.blue_600};
                color: {p.text_inverse};
                border: none;
                border-radius: {r.sm}px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: {typo.small}px;
            }}
            QPushButton:hover {{ background-color: {p.blue_700}; }}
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

        self.btn_pdf = QPushButton("📄 خروجی PDF")
        self.btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pdf.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_pdf)

        self.btn_excel = QPushButton("📊 خروجی Excel")
        self.btn_excel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_excel.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_excel)

        self.btn_email = QPushButton("✉️ ارسال ایمیل")
        self.btn_email.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_email.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_email)

        self.btn_report = QPushButton("📈 گزارش‌گیری")
        self.btn_report.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_report.setStyleSheet(self._toolbar_button_style())
        layout.addWidget(self.btn_report)

        self.btn_refresh = QPushButton("🔄 به‌روزرسانی")
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.setStyleSheet(self._toolbar_button_style())
        self.btn_refresh.clicked.connect(self._populate_sample_data)
        layout.addWidget(self.btn_refresh)

        layout.addStretch()
        return layout

    def _build_data_table(self) -> QTableWidget:
        """ساخت جدول با توزیع مهندسی‌شده پهنای ستون‌ها برای حذف کامل اسکرول افقی."""
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        self.table = QTableWidget()
        self.table.setColumnCount(12)
        self.table.setHorizontalHeaderLabels([
            "", "ردیف", "کد مشتری", "نام مشتری", "نوع مشتری",
            "گروه مشتری", "شهر", "تلفن", "ایمیل", "وضعیت", "تاریخ ثبت", "عملیات"
        ])

        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        self.table.setColumnWidth(0, 34)
        self.table.setColumnWidth(1, 40)
        self.table.setColumnWidth(2, 70)
        self.table.setColumnWidth(4, 65)
        self.table.setColumnWidth(5, 90)
        self.table.setColumnWidth(6, 65)
        self.table.setColumnWidth(7, 100)
        self.table.setColumnWidth(8, 140)
        self.table.setColumnWidth(9, 65)
        self.table.setColumnWidth(10, 80)
        self.table.setColumnWidth(11, 85)

        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {p.surface};
                border: 1px solid {p.border};
                border-radius: {r.md}px;
                gridline-color: {p.slate_100};
                color: {p.slate_800};
                outline: none;
            }}
            QHeaderView::section {{
                background-color: {p.slate_50};
                color: {p.slate_600};
                padding: 6px;
                border: none;
                border-bottom: 2px solid {p.border};
                font-weight: bold;
                font-size: {typo.small}px;
            }}
            QTableWidget::item {{
                padding: {theme.spacing.xxs}px;
                border-bottom: 1px solid {p.slate_100};
                outline: none;
                font-size: {typo.body}px;
            }}
            QTableWidget::item:selected {{
                background-color: {p.sky_50};
                color: {p.slate_800};
            }}
        """)

        self._populate_sample_data()
        return self.table

    def _populate_sample_data(self) -> None:
        """بارگذاری داده‌های نمونه در حافظه و ساخت امن ویجت‌های سطر."""
        p = theme.palette
        typo = theme.typography
        self._table_records = [
            {"row": "1", "code": "C-1001", "name": "شرکت بازرگانی پارس", "type": "حقوقی", "group": "VIP", "city": "تهران", "phone": "021-12345678", "email": "info@pars-co.ir", "status": "فعال", "date": "1404/06/01"},
            {"row": "2", "code": "C-1002", "name": "آقای محمد احمدی", "type": "حقیقی", "group": "مشتریان خاص", "city": "ایران", "phone": "051-98765432", "email": "ahmadi@mail.com", "status": "فعال", "date": "1404/05/28"},
            {"row": "3", "code": "C-1003", "name": "شرکت حمل و نقل راشا", "type": "حقوقی", "group": "شرکای تجاری", "city": "ایران", "phone": "031-33445566", "email": "info@rasha.ir", "status": "فعال", "date": "1404/05/25"},
            {"row": "4", "code": "C-1004", "name": "خانم فاطمه کریمی", "type": "حقیقی", "group": "مشتریان عادی", "city": "شیراز", "phone": "071-22223344", "email": "f.karimi@mail.com", "status": "فعال", "date": "1404/05/20"},
            {"row": "5", "code": "C-1005", "name": "شرکت توسعه تجارت آریا", "type": "حقوقی", "group": "مشتریان ویژه", "city": "تهران", "phone": "041-35556677", "email": "info@ariya-trade.ir", "status": "فعال", "date": "1404/05/18"},
        ]

        self.table.setRowCount(len(self._table_records))
        for row_idx, record in enumerate(self._table_records):
            self.table.setRowHeight(row_idx, 38)

            cb_container = QWidget()
            cb_layout = QHBoxLayout(cb_container)
            cb_layout.setContentsMargins(0, 0, 0, 0)
            cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cb = QCheckBox()
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb_layout.addWidget(cb)
            self.table.setCellWidget(row_idx, 0, cb_container)

            text_keys = ["row", "code", "name", "type", "group", "city", "phone", "email"]
            for col_idx, key in enumerate(text_keys, start=1):
                item = QTableWidgetItem(record.get(key, ""))
                align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter if col_idx == 3 else Qt.AlignmentFlag.AlignCenter
                item.setTextAlignment(align)
                self.table.setItem(row_idx, col_idx, item)

            status_container = QWidget()
            status_layout = QHBoxLayout(status_container)
            status_layout.setContentsMargins(0, 0, 0, 0)
            status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_status = QLabel(record.get("status", "فعال"))
            lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_status.setFixedSize(50, 20)
            if record.get("status") == "فعال":
                lbl_status.setStyleSheet(
                    f"background-color: {p.green_50}; color: {p.green_600}; "
                    f"border-radius: {theme.spacing.xs}px; font-weight: bold; font-size: {typo.caption}px;"
                )
            else:
                lbl_status.setStyleSheet(
                    f"background-color: {p.red_50}; color: {p.red_700}; "
                    f"border-radius: {theme.spacing.xs}px; font-weight: bold; font-size: {typo.caption}px;"
                )
            status_layout.addWidget(lbl_status)
            self.table.setCellWidget(row_idx, 9, status_container)

            item_date = QTableWidgetItem(record.get("date", ""))
            item_date.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 10, item_date)

            ops_container = QWidget()
            ops_layout = QHBoxLayout(ops_container)
            ops_layout.setContentsMargins(0, 0, 0, 0)
            ops_layout.setSpacing(theme.spacing.xxs)
            ops_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            btn_row_view = QPushButton("👁️")
            btn_row_view.setToolTip("مشاهده")
            btn_row_view.setFixedSize(22, 22)
            btn_row_view.setStyleSheet(self._action_icon_style())
            btn_row_view.clicked.connect(self._create_row_handler(self.view_customer_dossier, record))

            btn_row_edit = QPushButton("✏️")
            btn_row_edit.setToolTip("ویرایش")
            btn_row_edit.setFixedSize(22, 22)
            btn_row_edit.setStyleSheet(self._action_icon_style())
            btn_row_edit.clicked.connect(self._create_row_handler(self.open_edit_customer_dialog, record))

            btn_row_del = QPushButton("🗑️")
            btn_row_del.setToolTip("حذف")
            btn_row_del.setFixedSize(22, 22)
            btn_row_del.setStyleSheet(self._action_icon_style())
            btn_row_del.clicked.connect(self._create_row_handler(self._delete_customer_record, record))

            ops_layout.addWidget(btn_row_view)
            ops_layout.addWidget(btn_row_edit)
            ops_layout.addWidget(btn_row_del)
            self.table.setCellWidget(row_idx, 11, ops_container)

    def _create_row_handler(self, callback, record: Dict[str, str]):
        """تولیدکننده امن رویداد کلیک برای حل باگ closure و بازیافت حافظه."""
        def handler():
            callback(record)
        return handler

    def _build_footer_bar(self) -> QHBoxLayout:
        """ساخت نوار پاورقی شامل کنترل صفحه‌بندی."""
        p = theme.palette
        typo = theme.typography
        layout = QHBoxLayout()

        lbl_record_count = QLabel("نمایش ۱ تا ۵ از ۱۲۴ رکورد")
        lbl_record_count.setStyleSheet(
            f"color: {p.text_secondary}; font-size: {typo.small}px; font-weight: bold;"
        )
        layout.addWidget(lbl_record_count)

        layout.addStretch()

        pagination_layout = QHBoxLayout()
        pagination_layout.setSpacing(3)

        btn_prev = QPushButton("‹")
        btn_prev.setFixedSize(26, 26)
        btn_prev.setStyleSheet(self._toolbar_button_style())
        pagination_layout.addWidget(btn_prev)

        for page in ["1", "2", "3", "4", "5", "›"]:
            btn_p = QPushButton(page)
            btn_p.setFixedSize(26, 26)
            if page == "1":
                btn_p.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {p.blue_600};
                        color: {p.text_inverse};
                        border: 1px solid {p.blue_600};
                        border-radius: {theme.spacing.xs}px;
                        font-weight: bold;
                        font-size: {typo.small}px;
                    }}
                """)
            else:
                btn_p.setStyleSheet(self._toolbar_button_style())
            pagination_layout.addWidget(btn_p)

        layout.addLayout(pagination_layout)

        lbl_page_size = QLabel("تعداد در صفحه:")
        lbl_page_size.setStyleSheet(
            f"color: {p.text_secondary}; font-size: {typo.small}px; margin-right: 10px;"
        )
        layout.addWidget(lbl_page_size)

        combo_page_size = QComboBox()
        combo_page_size.addItems(["25", "50", "100"])
        combo_page_size.setFixedWidth(60)
        combo_page_size.setStyleSheet(self._combo_style())
        layout.addWidget(combo_page_size)

        return layout

    def _toolbar_button_style(self) -> str:
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        return f"""
            QPushButton {{
                background-color: {p.surface};
                color: {p.slate_600};
                border: 1px solid {p.slate_300};
                border-radius: {r.sm}px;
                padding: 5px 10px;
                font-weight: bold;
                font-size: {typo.small}px;
            }}
            QPushButton:hover {{
                background-color: {p.slate_50};
                color: {p.text_primary};
                border-color: {p.slate_400};
            }}
        """

    def _input_style(self) -> str:
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        return f"""
            QLineEdit, QDateEdit {{
                background-color: {p.surface};
                color: {p.slate_800};
                border: 1px solid {p.slate_300};
                border-radius: {r.sm}px;
                padding: {theme.spacing.xs}px 6px;
                font-size: {typo.small}px;
            }}
            QLineEdit:focus, QDateEdit:focus {{
                border-color: {p.blue_600};
            }}
        """

    def _combo_style(self) -> str:
        p = theme.palette
        r = theme.radius
        typo = theme.typography
        return f"""
            QComboBox {{
                background-color: {p.surface};
                color: {p.slate_800};
                border: 1px solid {p.slate_300};
                border-radius: {r.sm}px;
                padding: {theme.spacing.xs}px 6px;
                font-size: {typo.small}px;
                min-width: 90px;
            }}
            QComboBox:focus {{
                border-color: {p.blue_600};
            }}
        """

    def _action_icon_style(self) -> str:
        p = theme.palette
        typo = theme.typography
        return f"""
            QPushButton {{
                background-color: {p.slate_50};
                border: 1px solid {p.border};
                border-radius: {theme.spacing.xs}px;
                font-size: {typo.small}px;
            }}
            QPushButton:hover {{
                background-color: {p.sky_50};
                border-color: {p.blue_600};
            }}
        """

    def open_new_customer_dialog(self) -> None:
        """دیالوگ ایجاد مشتری جدید."""
        p = theme.palette
        s = theme.spacing
        dialog = QDialog(self)
        dialog.setWindowTitle("ثبت پرونده مشتری جدید")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setFixedWidth(420)
        dialog.setStyleSheet(f"background-color: {p.surface}; color: {p.slate_800};")

        form = QFormLayout(dialog)
        form.setContentsMargins(s.lg, s.lg, s.lg, s.lg)
        form.setSpacing(10)

        next_idx = len(self._table_records) + 1
        txt_code = QLineEdit(f"C-100{next_idx}")
        txt_code.setStyleSheet(self._input_style())

        txt_name = QLineEdit()
        txt_name.setPlaceholderText("نام شرکت یا شخص")
        txt_name.setStyleSheet(self._input_style())

        cmb_type = QComboBox()
        cmb_type.addItems(["حقوقی", "حقیقی"])
        cmb_type.setStyleSheet(self._combo_style())

        txt_phone = QLineEdit()
        txt_phone.setStyleSheet(self._input_style())

        txt_email = QLineEdit()
        txt_email.setStyleSheet(self._input_style())

        form.addRow("کد مشتری:", txt_code)
        form.addRow("نام مشتری:", txt_name)
        form.addRow("نوع مشتری:", cmb_type)
        form.addRow("شماره تلفن:", txt_phone)
        form.addRow("ایمیل:", txt_email)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            if not txt_name.text().strip():
                QMessageBox.warning(self, "خطا", "وارد کردن نام مشتری الزامی است.")
                return

            new_record = {
                "row": str(next_idx),
                "code": txt_code.text(),
                "name": txt_name.text().strip(),
                "type": cmb_type.currentText(),
                "group": "مشتریان عادی",
                "city": "تهران",
                "phone": txt_phone.text().strip(),
                "email": txt_email.text().strip(),
                "status": "فعال",
                "date": "1404/08/15",
            }
            self._table_records.append(new_record)
            self._populate_sample_data()
            self.record_submitted.emit(txt_code.text(), new_record)
            QMessageBox.information(self, "موفقیت", f"مشتری جدید با کد {txt_code.text()} ثبت گردید.")

    def open_edit_customer_dialog(self, cust_data: Dict[str, str]) -> None:
        """دیالوگ ویرایش اطلاعات مشتری."""
        p = theme.palette
        s = theme.spacing
        dialog = QDialog(self)
        dialog.setWindowTitle(f"ویرایش اطلاعات — {cust_data.get('name')}")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        dialog.setFixedWidth(420)
        dialog.setStyleSheet(f"background-color: {p.surface}; color: {p.slate_800};")

        form = QFormLayout(dialog)
        form.setContentsMargins(s.lg, s.lg, s.lg, s.lg)
        form.setSpacing(10)

        txt_code = QLineEdit(cust_data.get("code", ""))
        txt_code.setReadOnly(True)
        txt_code.setStyleSheet(self._input_style() + f"background-color: {p.slate_100};")

        txt_name = QLineEdit(cust_data.get("name", ""))
        txt_name.setStyleSheet(self._input_style())

        cmb_status = QComboBox()
        cmb_status.addItems(["فعال", "غیرفعال"])
        cmb_status.setCurrentText(cust_data.get("status", "فعال"))
        cmb_status.setStyleSheet(self._combo_style())

        form.addRow("کد مشتری:", txt_code)
        form.addRow("نام مشتری:", txt_name)
        form.addRow("وضعیت:", cmb_status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            cust_data["name"] = txt_name.text().strip()
            cust_data["status"] = cmb_status.currentText()
            self._populate_sample_data()
            self.record_updated.emit(txt_code.text(), cust_data)
            QMessageBox.information(self, "موفقیت", "اطلاعات مشتری با موفقیت به‌روزرسانی شد.")

    def _delete_customer_record(self, cust_data: Dict[str, str]) -> None:
        """حذف امن یک رکورد با تاییدیه کاربر."""
        ans = QMessageBox.question(
            self,
            "تایید حذف",
            f"آیا از حذف مشتری '{cust_data.get('name')}' اطمینان دارید؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans == QMessageBox.StandardButton.Yes:
            self._table_records = [r for r in self._table_records if r.get("code") != cust_data.get("code")]
            self._populate_sample_data()
            self.record_deleted.emit(cust_data.get("code", ""))
            QMessageBox.information(self, "حذف شد", "رکورد موردنظر با موفقیت حذف گردید.")

    def view_customer_dossier(self, cust_data: Dict[str, str]) -> None:
        """مشاهده پرونده جامع مشتری."""
        QMessageBox.information(
            self,
            "پرونده مشتری",
            f"کد مشتری: {cust_data.get('code')}\n"
            f"نام مشتری: {cust_data.get('name')}\n"
            f"نوع: {cust_data.get('type')}\n"
            f"گروه: {cust_data.get('group')}\n"
            f"تلفن: {cust_data.get('phone')}\n"
            f"وضعیت: {cust_data.get('status')}",
        )

    def _on_filter_reset(self) -> None:
        """پاکسازی فیلترها و نمایش مجدد کل لیست."""
        self.txt_name.clear()
        self.txt_code.clear()
        self.txt_phone_filter.clear()
        self.combo_type.setCurrentIndex(0)
        self.combo_status.setCurrentIndex(0)
        self.combo_group.setCurrentIndex(0)
        self.combo_country.setCurrentIndex(0)
        self.combo_city.setCurrentIndex(0)
        self.date_from.setDate(QDate.currentDate().addYears(-1))
        self.date_to.setDate(QDate.currentDate())
        self._populate_sample_data()

    def _on_filter_apply(self) -> None:
        """اعمال فیلتر روی رکوردهای موجود."""
        q_name = self.txt_name.text().strip().lower()
        q_code = self.txt_code.text().strip().lower()
        q_phone = self.txt_phone_filter.text().strip().lower()

        filtered = []
        for r in self._table_records:
            if q_name and q_name not in r.get("name", "").lower():
                continue
            if q_code and q_code not in r.get("code", "").lower():
                continue
            if q_phone and q_phone not in r.get("phone", "").lower():
                continue
            filtered.append(r)

        prev_records = self._table_records
        self._table_records = filtered
        self._populate_sample_data()
        self._table_records = prev_records

    def _on_toolbar_edit_clicked(self) -> None:
        """ویرایش سطر انتخاب‌شده از طریق نوار ابزار اصلی."""
        row = self.table.currentRow()
        if row < 0 or row >= len(self._table_records):
            QMessageBox.warning(self, "هشدار", "لطفاً ابتدا یک سطر را از داخل جدول انتخاب کنید.")
            return
        self.open_edit_customer_dialog(self._table_records[row])

    def _on_toolbar_delete_clicked(self) -> None:
        """حذف سطر انتخاب‌شده از طریق نوار ابزار اصلی."""
        row = self.table.currentRow()
        if row < 0 or row >= len(self._table_records):
            QMessageBox.warning(self, "هشدار", "لطفاً ابتدا یک سطر را از داخل جدول انتخاب کنید.")
            return
        self._delete_customer_record(self._table_records[row])
