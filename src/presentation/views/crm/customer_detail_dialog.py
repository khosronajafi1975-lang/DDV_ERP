# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QWidget, QFrame, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt
from src.domains.customer.service import CustomerApplicationService


class CustomerDetailDialog(QDialog):
    def __init__(self, customer_id: int, service: CustomerApplicationService = None, parent=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.service = service or CustomerApplicationService()
        self.setWindowTitle("پرونده اطلاعات جامع مشتری")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(900, 620)
        self._init_ui()
        self._load_customer_data()

    def _init_ui(self):
        self.setStyleSheet("""
            QDialog { background-color: #F8FAFC; font-family: 'Segoe UI', 'Tahoma', 'Vazirmatn', sans-serif; }
            QFrame.card { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 14px; }
            QLabel.title { font-size: 15px; font-weight: bold; color: #0F172A; }
            QLabel.label-key { color: #64748B; font-size: 12px; font-weight: 600; }
            QLabel.label-val { color: #0F172A; font-size: 12px; font-weight: bold; }
            QTableWidget { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; }
            QHeaderView::section { background-color: #F1F5F9; color: #334155; font-weight: bold; border: none; padding: 6px; }
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        header_card = QFrame()
        header_card.setProperty("class", "card")
        h_layout = QHBoxLayout(header_card)
        self.lbl_company_title = QLabel("در حال بارگذاری...")
        self.lbl_company_title.setProperty("class", "title")
        self.lbl_cust_code = QLabel("")
        self.lbl_cust_code.setStyleSheet("color: #0284C7; font-weight: bold; font-size: 13px;")
        h_layout.addWidget(self.lbl_company_title)
        h_layout.addStretch()
        h_layout.addWidget(self.lbl_cust_code)
        layout.addWidget(header_card)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabBar::tab { background: #E2E8F0; padding: 8px 20px; border-radius: 4px; margin-left: 4px; }
            QTabBar::tab:selected { background: #0284C7; color: white; }
        """)

        self.tab_general = QWidget()
        self.grid_general = QGridLayout(self.tab_general)
        self.grid_general.setSpacing(12)
        self.tabs.addTab(self.tab_general, "اطلاعات هویتی و تماس")

        self.tab_financial = QWidget()
        self.grid_financial = QGridLayout(self.tab_financial)
        self.grid_financial.setSpacing(12)
        self.tabs.addTab(self.tab_financial, "شرایط مالی و بازرگانی")

        self.tab_contacts = QWidget()
        tc_layout = QVBoxLayout(self.tab_contacts)
        self.table_contacts = QTableWidget()
        self.table_contacts.setColumnCount(6)
        self.table_contacts.setHorizontalHeaderLabels(["ردیف", "نام مخاطب", "سمت", "تلفن مستقیم", "موبایل", "ایمیل"])
        self.table_contacts.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_contacts.verticalHeader().setVisible(False)
        tc_layout.addWidget(self.table_contacts)
        self.tabs.addTab(self.tab_contacts, "مخاطبین و رابطین")
        layout.addWidget(self.tabs)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_close = QPushButton("بستن")
        btn_close.setFixedWidth(100)
        btn_close.setStyleSheet("background-color: #E2E8F0; border: 1px solid #CBD5E1; padding: 6px 14px; border-radius: 4px;")
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)
        layout.addLayout(btn_layout)

    def _load_customer_data(self):
        try:
            customer = self.service.get_customer_by_id(self.customer_id)
            if not customer:
                QMessageBox.warning(self, "خطا", "اطلاعات مشتری یافت نشد.")
                self.reject()
                return

            self.lbl_company_title.setText(customer.get("company_name", "بدون نام"))
            self.lbl_cust_code.setText(f"کد مشتری: {customer.get('customer_code', '-')}")

            fields_g = [
                ("نوع مشتری:", customer.get("customer_type", "-")),
                ("شناسه / کد ملی:", customer.get("national_id", "-")),
                ("کد اقتصادی:", customer.get("economic_code", "-")),
                ("تلفن ثابت:", customer.get("phone", "-")),
                ("موبایل:", customer.get("mobile", "-")),
                ("نمابر (فکس):", customer.get("fax", "-")),
                ("پست الکترونیکی:", customer.get("email", "-")),
                ("وب‌سایت:", customer.get("website", "-")),
                ("استان / شهر:", f"{customer.get('province', '-')} / {customer.get('city', '-')}"),
                ("کد پستی:", customer.get("postal_code", "-")),
                ("آدرس کارخانه / دفتر:", customer.get("address", "-")),
            ]

            for i, (k, v) in enumerate(fields_g):
                row = i // 2
                col = (i % 2) * 2
                lbl_k = QLabel(k)
                lbl_k.setProperty("class", "label-key")
                lbl_v = QLabel(str(v or "-"))
                lbl_v.setProperty("class", "label-val")
                self.grid_general.addWidget(lbl_k, row, col)
                self.grid_general.addWidget(lbl_v, row, col + 1)

            fields_f = [
                ("گروه مشتری:", customer.get("customer_group", "-")),
                ("حوزه فعالیت:", customer.get("business_field", "-")),
                ("شرایط پرداخت:", customer.get("payment_terms", "-")),
                ("واحد پولی:", customer.get("currency", "-")),
                ("وضعیت مالیاتی:", customer.get("tax_status", "-")),
                ("حساب بانکی:", customer.get("bank_account", "-")),
                ("رتبه اعتباری:", customer.get("tier", "-")),
                ("کارشناس فروش:", customer.get("sales_agent", "-")),
                ("وضعیت پرونده:", customer.get("status", "-")),
            ]

            for i, (k, v) in enumerate(fields_f):
                row = i // 2
                col = (i % 2) * 2
                lbl_k = QLabel(k)
                lbl_k.setProperty("class", "label-key")
                lbl_v = QLabel(str(v or "-"))
                lbl_v.setProperty("class", "label-val")
                self.grid_financial.addWidget(lbl_k, row, col)
                self.grid_financial.addWidget(lbl_v, row, col + 1)

            contacts = customer.get("contacts", [])
            self.table_contacts.setRowCount(len(contacts))
            for r_idx, c in enumerate(contacts):
                self.table_contacts.setItem(r_idx, 0, QTableWidgetItem(str(r_idx + 1)))
                self.table_contacts.setItem(r_idx, 1, QTableWidgetItem(c.get("contact_name", "-")))
                self.table_contacts.setItem(r_idx, 2, QTableWidgetItem(c.get("position", "-")))
                self.table_contacts.setItem(r_idx, 3, QTableWidgetItem(c.get("phone", "-")))
                self.table_contacts.setItem(r_idx, 4, QTableWidgetItem(c.get("mobile", "-")))
                self.table_contacts.setItem(r_idx, 5, QTableWidgetItem(c.get("email", "-")))
        except Exception as e:
            QMessageBox.critical(self, "خطا در بازیابی", f"خطا: {str(e)}")
