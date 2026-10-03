# -*- coding: utf-8 -*-
import csv
from typing import Optional, List, Dict, Any
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QMessageBox, QFrame,
    QLineEdit, QComboBox, QTabWidget, QDateEdit, QScrollArea, QGridLayout,
    QCheckBox, QFileDialog
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QBrush, QPainter, QFont

from src.domains.customer.repository import CustomerRepository
from src.domains.customer.service import CustomerApplicationService
from src.presentation.viewmodels.customer_vm import CustomerViewModel

try:
    from src.presentation.views.crm.customer_registration_view import CustomerRegistrationView
except ImportError:
    CustomerRegistrationView = None

try:
    from src.presentation.views.crm.customer_detail_dialog import CustomerDetailDialog
except ImportError:
    CustomerDetailDialog = None


class StatusBadge(QLabel):
    def __init__(self, text: str, is_active: bool = True, parent=None):
        super().__init__(text, parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(26)
        self.setMinimumWidth(75)
        if is_active or text in ["فعال", "Active"]:
            self.setStyleSheet("""
                QLabel {
                    background-color: #ECFDF5;
                    color: #059669;
                    border: 1px solid #A7F3D0;
                    border-radius: 13px;
                    font-weight: bold;
                    font-size: 11px;
                    padding: 2px 10px;
                }
            """)
        else:
            self.setStyleSheet("""
                QLabel {
                    background-color: #FEF2F2;
                    color: #DC2626;
                    border: 1px solid #FECACA;
                    border-radius: 13px;
                    font-weight: bold;
                    font-size: 11px;
                    padding: 2px 10px;
                }
            """)


class SimpleBarChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(140)
        self.data = [
            ("فروردین", 45), ("اردیبهشت", 70), ("خرداد", 60),
            ("تیر", 85), ("مرداد", 95), ("شهریور", 110)
        ]

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        w = rect.width()
        h = rect.height() - 25

        max_val = max(d[1] for d in self.data)
        bar_count = len(self.data)
        bar_width = min(28, int((w - 40) / (bar_count * 1.5)))
        spacing = int((w - 40 - (bar_width * bar_count)) / (bar_count + 1))

        x = 20 + spacing
        painter.setFont(QFont("Segoe UI", 8))

        for label, val in self.data:
            bar_height = int((val / max_val) * (h - 20))
            y = h - bar_height
            painter.setBrush(QBrush(QColor("#0284C7")))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(x, y, bar_width, bar_height, 4, 4)
            painter.setPen(QColor("#64748B"))
            painter.drawText(x - 10, h + 15, bar_width + 20, 15, Qt.AlignmentFlag.AlignCenter, label)
            x += bar_width + spacing


class SimpleDonutChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(140)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        size = min(rect.width() - 20, rect.height() - 20)
        donut_rect = rect.adjusted(
            int((rect.width() - size) / 2),
            int((rect.height() - size) / 2),
            -int((rect.width() - size) / 2),
            -int((rect.height() - size) / 2)
        )
        angles = [(0, 144 * 16, "#0284C7"), (144 * 16, 126 * 16, "#10B981"), (270 * 16, 90 * 16, "#F59E0B")]
        for start_angle, span_angle, color in angles:
            painter.setBrush(QBrush(QColor(color)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPie(donut_rect, start_angle, span_angle)

        inner_size = int(size * 0.55)
        inner_rect = rect.adjusted(
            int((rect.width() - inner_size) / 2),
            int((rect.height() - inner_size) / 2),
            -int((rect.width() - inner_size) / 2),
            -int((rect.height() - inner_size) / 2)
        )
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawEllipse(inner_rect)


class CustomerView(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.repo = CustomerRepository(db_manager=db_manager)
        self.vm = CustomerViewModel(self.repo)
        self.all_customers_cache = []
        self._init_ui()
        self._connect_signals()
        self.vm.load_customers()

    def _init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #F8FAFC; font-family: 'Segoe UI', 'Tahoma', 'Vazirmatn', sans-serif; color: #1E293B; }
            QTableWidget { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; gridline-color: #F1F5F9; font-size: 12px; selection-background-color: #E0F2FE; selection-color: #0369A1; }
            QHeaderView::section { background-color: #F1F5F9; color: #475569; padding: 10px 8px; font-weight: bold; border: none; border-bottom: 2px solid #CBD5E1; font-size: 12px; }
            QTableWidget::item { padding: 8px 6px; border-bottom: 1px solid #F1F5F9; }
            QLineEdit, QComboBox, QDateEdit { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 10px; font-size: 12px; color: #0F172A; }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border-color: #0284C7; background-color: #F0F9FF; }
            QPushButton { font-weight: 600; font-size: 12px; border-radius: 6px; padding: 7px 14px; }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)

        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { border: none; background: transparent; }
            QTabBar::tab { background-color: #E2E8F0; color: #475569; font-weight: bold; font-size: 13px; padding: 9px 24px; margin-left: 4px; border-top-left-radius: 6px; border-top-right-radius: 6px; border: 1px solid #CBD5E1; }
            QTabBar::tab:selected { background-color: #0284C7; color: #FFFFFF; border-color: #0284C7; }
        """)

        tab_list_page = QWidget()
        tab_list_layout = QVBoxLayout(tab_list_page)
        tab_list_layout.setContentsMargins(0, 10, 0, 0)
        tab_list_layout.setSpacing(12)

        toolbar_card = QFrame()
        toolbar_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; }")
        toolbar_layout = QHBoxLayout(toolbar_card)
        toolbar_layout.setContentsMargins(12, 10, 12, 10)
        toolbar_layout.setSpacing(8)

        self.btn_new_customer = QPushButton("+ ثبت مشتری جدید")
        self.btn_new_customer.setStyleSheet("QPushButton { background-color: #0284C7; color: #FFFFFF; border: none; padding: 8px 18px; font-size: 13px; font-weight: bold; } QPushButton:hover { background-color: #0369A1; }")
        self.btn_new_customer.clicked.connect(self._open_new_customer_registration)
        toolbar_layout.addWidget(self.btn_new_customer)

        btn_styles = "QPushButton { background-color: #F8FAFC; color: #334155; border: 1px solid #CBD5E1; } QPushButton:hover { background-color: #E2E8F0; }"
        self.btn_edit = QPushButton("ویرایش")
        self.btn_edit.setStyleSheet(btn_styles)
        self.btn_delete = QPushButton("حذف")
        self.btn_delete.setStyleSheet(btn_styles)
        self.btn_delete.clicked.connect(self._delete_checked_customers)

        self.btn_print = QPushButton("چاپ")
        self.btn_print.setStyleSheet(btn_styles)
        self.btn_excel = QPushButton("خروجی Excel/CSV")
        self.btn_excel.setStyleSheet(btn_styles)
        self.btn_excel.clicked.connect(self._export_to_csv)

        for btn in [self.btn_edit, self.btn_delete, self.btn_print, self.btn_excel]:
            toolbar_layout.addWidget(btn)

        toolbar_layout.addStretch()

        self.txt_global_search = QLineEdit()
        self.txt_global_search.setPlaceholderText("🔍 جستجو در نام، کد، تلفن یا ایمیل...")
        self.txt_global_search.setFixedWidth(240)
        self.txt_global_search.textChanged.connect(self._apply_filters)
        toolbar_layout.addWidget(self.txt_global_search)
        tab_list_layout.addWidget(toolbar_card)

        filter_card = QFrame()
        filter_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; }")
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setContentsMargins(12, 8, 12, 8)
        filter_layout.setSpacing(10)

        filter_layout.addWidget(QLabel("نوع مشتری:"))
        self.cmb_filter_type = QComboBox()
        self.cmb_filter_type.addItems(["همه", "حقوقی", "حقیقی", "بین‌الملل"])
        self.cmb_filter_type.currentTextChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.cmb_filter_type)

        filter_layout.addWidget(QLabel("کشور / استان:"))
        self.cmb_filter_country = QComboBox()
        self.cmb_filter_country.addItems(["همه", "ایران", "تهران", "ترکیه", "امارات", "آلمان"])
        self.cmb_filter_country.currentTextChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.cmb_filter_country)

        filter_layout.addWidget(QLabel("وضعیت:"))
        self.cmb_filter_status = QComboBox()
        self.cmb_filter_status.addItems(["همه", "فعال", "غیرفعال", "در انتظار بررسی", "مسدود", "بالقوه"])
        self.cmb_filter_status.currentTextChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.cmb_filter_status)

        self.btn_reset_filter = QPushButton("پاک کردن فیلترها")
        self.btn_reset_filter.setStyleSheet("QPushButton { background-color: #E2E8F0; color: #475569; border: 1px solid #CBD5E1; }")
        self.btn_reset_filter.clicked.connect(self._reset_filters)
        filter_layout.addWidget(self.btn_reset_filter)

        filter_layout.addStretch()
        tab_list_layout.addWidget(filter_card)

        self.table = QTableWidget()
        headers = ["انتخاب", "ردیف", "کد مشتری", "نام مشتری / شرکت", "نوع مشتری", "گروه مشتری", "کشور / شهر", "تلفن تماس", "ایمیل", "نماینده", "وضعیت", "تاریخ ثبت", "عملیات"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        tab_list_layout.addWidget(self.table)

        paging_layout = QHBoxLayout()
        self.lbl_record_count = QLabel("تعداد کل مشتریان: ۰ مورد")
        self.lbl_record_count.setStyleSheet("color: #64748B; font-weight: bold; font-size: 12px;")
        paging_layout.addWidget(self.lbl_record_count)
        paging_layout.addStretch()
        tab_list_layout.addLayout(paging_layout)

        self.tab_widget.addTab(tab_list_page, "لیست مشتریان")
        self.tab_widget.addTab(self._create_groups_tab(), "گروه‌های مشتریان")
        self.tab_widget.addTab(self._create_reports_tab(), "گزارشات و داشبورد CRM")
        main_layout.addWidget(self.tab_widget)

    def _create_groups_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        grp_table = QTableWidget()
        grp_headers = ["ردیف", "کد گروه", "نام گروه مشتریان", "تعداد مشتریان", "توضیحات"]
        grp_table.setColumnCount(len(grp_headers))
        grp_table.setHorizontalHeaderLabels(grp_headers)
        grp_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        sample_groups = [
            ("1", "GRP-001", "مشتریان بازرگانی", "۲۴", "مشتریان کلان با خریدهای تناژ بالا"),
            ("2", "GRP-002", "صنایع نفت، گاز و پتروشیمی", "۱۸", "تجهیزات و خدمات مرتبط با بخش انرژی"),
            ("3", "GRP-003", "صنایع غذایی", "۴۲", "خطوط تولید و بسته‌بندی"),
        ]
        grp_table.setRowCount(len(sample_groups))
        for r, row in enumerate(sample_groups):
            for c, val in enumerate(row):
                grp_table.setItem(r, c, QTableWidgetItem(val))
        layout.addWidget(grp_table)
        return page

    def _create_reports_tab(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        layout = QVBoxLayout(container)
        charts_layout = QHBoxLayout()

        bar_card = QFrame()
        bar_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px; }")
        b_box = QVBoxLayout(bar_card)
        b_box.addWidget(QLabel("<b>ارزش کل قراردادها در ۶ ماه اخیر (میلیون ریال)</b>"))
        b_box.addWidget(SimpleBarChart())
        charts_layout.addWidget(bar_card)

        donut_card = QFrame()
        donut_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px; }")
        d_box = QVBoxLayout(donut_card)
        d_box.addWidget(QLabel("<b>توزیع مشتریان بر اساس گروه‌بندی</b>"))
        d_box.addWidget(SimpleDonutChart())
        charts_layout.addWidget(donut_card)

        layout.addLayout(charts_layout)
        scroll.setWidget(container)
        return scroll

    def _connect_signals(self):
        self.vm.data_loaded.connect(self._populate_table)
        self.vm.customer_added.connect(self._on_customer_added)

    def _populate_table(self, customers):
        self.all_customers_cache = customers or []
        self._render_table_rows(self.all_customers_cache)

    def _render_table_rows(self, customers):
        self.table.setRowCount(0)
        self.lbl_record_count.setText(f"تعداد کل مشتریان: {len(customers)} مورد")

        for row_idx, cus in enumerate(customers):
            self.table.insertRow(row_idx)

            chk_widget = QWidget()
            chk_layout = QHBoxLayout(chk_widget)
            chk_layout.setContentsMargins(0, 0, 0, 0)
            chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chk = QCheckBox()
            cust_id = getattr(cus, 'id', None)
            chk.setProperty("customer_id", cust_id)
            chk_layout.addWidget(chk)
            self.table.setCellWidget(row_idx, 0, chk_widget)

            item_row = QTableWidgetItem(str(row_idx + 1))
            item_row.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 1, item_row)

            item_code = QTableWidgetItem(cus.customer_code or f"CUST-{row_idx+1001}")
            item_code.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_code.setForeground(QBrush(QColor("#0284C7")))
            self.table.setItem(row_idx, 2, item_code)

            item_name = QTableWidgetItem(cus.company_name or "-")
            item_name.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row_idx, 3, item_name)

            item_type = QTableWidgetItem(cus.customer_type or "حقوقی")
            item_type.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 4, item_type)

            grp_name = getattr(cus, 'customer_group', None) or getattr(cus, 'group_name', None) or "مشتریان بازرگانی"
            item_grp = QTableWidgetItem(grp_name)
            item_grp.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 5, item_grp)

            country = getattr(cus, 'city', None) or getattr(cus, 'province', None) or "ایران"
            item_country = QTableWidgetItem(country)
            item_country.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 6, item_country)

            phone_val = getattr(cus, 'phone', None) or getattr(cus, 'mobile', None) or "-"
            item_phone = QTableWidgetItem(phone_val)
            item_phone.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 7, item_phone)

            item_email = QTableWidgetItem(cus.email or "-")
            item_email.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 8, item_email)

            contact_val = getattr(cus, 'sales_agent', None) or "-"
            item_contact = QTableWidgetItem(contact_val)
            item_contact.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 9, item_contact)

            status_text = cus.status or "فعال"
            badge = StatusBadge(status_text, is_active=(status_text in ["فعال", "Active"]))
            b_container = QWidget()
            bl = QHBoxLayout(b_container)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            bl.addWidget(badge)
            self.table.setCellWidget(row_idx, 10, b_container)

            created_date = getattr(cus, 'created_at', None)
            date_str = created_date.strftime("%Y/%m/%d") if hasattr(created_date, 'strftime') else "۱۴۰۳/۰۶/۱۵"
            item_date = QTableWidgetItem(date_str)
            item_date.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 11, item_date)

            act_widget = QWidget()
            al = QHBoxLayout(act_widget)
            al.setContentsMargins(2, 2, 2, 2)
            al.setSpacing(4)
            al.setAlignment(Qt.AlignmentFlag.AlignCenter)

            b_view = QPushButton("👁")
            b_view.setFixedSize(26, 26)
            b_view.setToolTip("مشاهده پرونده")
            b_view.setStyleSheet("background-color: #F0F9FF; color: #0284C7; border: 1px solid #BAE6FD; border-radius: 4px;")
            if cust_id:
                b_view.clicked.connect(lambda _, cid=cust_id: self._view_customer_details(cid))

            b_del = QPushButton("🗑")
            b_del.setFixedSize(26, 26)
            b_del.setToolTip("حذف")
            b_del.setStyleSheet("background-color: #FEF2F2; color: #DC2626; border: 1px solid #FECACA; border-radius: 4px;")
            if cust_id:
                b_del.clicked.connect(lambda _, cid=cust_id: self._delete_single_customer(cid))

            al.addWidget(b_view)
            al.addWidget(b_del)
            self.table.setCellWidget(row_idx, 12, act_widget)

    def _apply_filters(self):
        search_txt = self.txt_global_search.text().strip().lower()
        filter_type = self.cmb_filter_type.currentText()
        filter_country = self.cmb_filter_country.currentText()
        filter_status = self.cmb_filter_status.currentText()

        filtered = []
        for cus in self.all_customers_cache:
            name = (cus.company_name or "").lower()
            code = (cus.customer_code or "").lower()
            phone = (getattr(cus, 'phone', None) or getattr(cus, 'mobile', None) or "").lower()
            email = (cus.email or "").lower()

            if search_txt and not (search_txt in name or search_txt in code or search_txt in phone or search_txt in email):
                continue
            if filter_type != "همه" and filter_type not in (cus.customer_type or ""):
                continue
            country = getattr(cus, 'city', None) or getattr(cus, 'province', None) or ""
            if filter_country != "همه" and filter_country not in country:
                continue
            if filter_status != "همه" and cus.status != filter_status:
                continue
            filtered.append(cus)
        self._render_table_rows(filtered)

    def _reset_filters(self):
        self.txt_global_search.clear()
        self.cmb_filter_type.setCurrentIndex(0)
        self.cmb_filter_country.setCurrentIndex(0)
        self.cmb_filter_status.setCurrentIndex(0)
        self._render_table_rows(self.all_customers_cache)

    def _open_new_customer_registration(self):
        if CustomerRegistrationView:
            dlg = QDialog(self)
            dlg.setWindowTitle("ثبت پرونده مشتری جدید - DDV ERP")
            dlg.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            dlg.resize(1120, 740)
            dl = QVBoxLayout(dlg)
            dl.setContentsMargins(4, 4, 4, 4)
            form = CustomerRegistrationView(parent=dlg)
            dl.addWidget(form)
            form.customer_saved.connect(lambda data: (dlg.accept(), self.vm.load_customers()))
            form.canceled.connect(dlg.reject)
            dlg.exec()
        else:
            QMessageBox.information(self, "اطلاع", "فرم ثبت مشتری در دسترس نیست.")

    def _view_customer_details(self, customer_id: int):
        if CustomerDetailDialog:
            dlg = CustomerDetailDialog(customer_id=customer_id, parent=self)
            dlg.exec()
        else:
            QMessageBox.information(self, "اطلاع", "دیالوگ جزئیات در دسترس نیست.")

    def _delete_single_customer(self, customer_id: int):
        confirm = QMessageBox.question(
            self, "تایید حذف", "آیا از حذف این مشتری اطمینان دارید؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                svc = CustomerApplicationSer