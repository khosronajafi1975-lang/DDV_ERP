# -*- coding: utf-8 -*-
"""Customer Management View - Presentation Layer"""
from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QDialog, QFormLayout, QComboBox, QTextEdit,
    QDoubleSpinBox, QMessageBox
)
from PySide6.QtCore import Qt
from src.domains.customer.service import CustomerApplicationService
from src.domains.customer.models import Customer


class NewCustomerDialog(QDialog):
    def __init__(self, service: CustomerApplicationService, parent=None):
        super().__init__(parent)
        self.service = service
        self.setWindowTitle("ثبت پرونده مشتری جدید")
        self.setMinimumWidth(450)
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()

    def _init_ui(self):
        layout = QFormLayout(self)

        self.txt_code = QLineEdit()
        self.txt_code.setPlaceholderText("مثال: CUST-1001")
        layout.addRow("کد مشتری *:", self.txt_code)

        self.txt_company = QLineEdit()
        layout.addRow("نام شرکت / شخص حقوقی *:", self.txt_company)

        self.txt_contact = QLineEdit()
        layout.addRow("نام رابط / فرد مسئول *:", self.txt_contact)

        self.txt_phone = QLineEdit()
        layout.addRow("شماره تماس *:", self.txt_phone)

        self.txt_email = QLineEdit()
        layout.addRow("پست الکترونیک:", self.txt_email)

        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["حقوقی", "حقیقی", "بین‌الملل"])
        layout.addRow("نوع مشتری:", self.cmb_type)

        self.spn_credit = QDoubleSpinBox()
        self.spn_credit.setMaximum(1_000_000_000_000.0)
        self.spn_credit.setSingleStep(1_000_000.0)
        layout.addRow("سقف اعتبار (ریال):", self.spn_credit)

        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["فعال", "تعلیق", "بالقوه"])
        layout.addRow("وضعیت:", self.cmb_status)

        self.txt_city = QLineEdit("تهران / ایران")
        layout.addRow("شهر / کشور:", self.txt_city)

        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(80)
        layout.addRow("توضیحات تکمیلی:", self.txt_notes)

        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("ثبت و ذخیره")
        self.btn_save.clicked.connect(self._save_customer)
        self.btn_cancel = QPushButton("انصراف")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addRow(btn_layout)

    def _save_customer(self):
        code = self.txt_code.text().strip()
        company = self.txt_company.text().strip()
        contact = self.txt_contact.text().strip()
        phone = self.txt_phone.text().strip()

        if not code or not company or not contact or not phone:
            QMessageBox.warning(self, "خطای اعتبارسنجی", "لطفاً فیلدهای ستاره‌دار اجباری را تکمیل فرمایید.")
            return

        payload = {
            "customer_code": code,
            "company_name": company,
            "contact_person": contact,
            "phone": phone,
            "email": self.txt_email.text().strip() or None,
            "customer_type": self.cmb_type.currentText(),
            "credit_limit": float(self.spn_credit.value()),
            "status": self.cmb_status.currentText(),
            "city_country": self.txt_city.text().strip(),
            "notes": self.txt_notes.toPlainText().strip() or None
        }

        try:
            self.service.register_customer(payload)
            QMessageBox.information(self, "موفقیت", "پرونده مشتری با موفقیت ثبت شد.")
            self.accept()
        except Exception as ex:
            QMessageBox.critical(self, "خطا در ثبت مشتری", str(ex))


class CustomerManagementView(QWidget):
    def __init__(self, service: Optional[CustomerApplicationService] = None, parent=None):
        super().__init__(parent)
        self.service = service or CustomerApplicationService()
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()
        self.load_data()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header bar
        header_layout = QHBoxLayout()
        lbl_title = QLabel("مدیریت امور مشتریان (CRM)")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1E293B;")
        header_layout.addWidget(lbl_title)

        header_layout.addStretch()

        self.btn_refresh = QPushButton("به‌روزرسانی")
        self.btn_refresh.clicked.connect(self.load_data)
        header_layout.addWidget(self.btn_refresh)

        self.btn_new = QPushButton("+ ثبت مشتری جدید")
        self.btn_new.setStyleSheet("background-color: #2563EB; color: white; padding: 6px 12px; font-weight: bold;")
        self.btn_new.clicked.connect(self._open_new_customer_dialog)
        header_layout.addWidget(self.btn_new)

        main_layout.addLayout(header_layout)

        # Search bar
        search_layout = QHBoxLayout()
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("جستجو بر اساس کد، نام شرکت، یا رابط...")
        self.txt_search.returnPressed.connect(self._search_customers)
        search_layout.addWidget(self.txt_search)

        btn_search = QPushButton("جستجو")
        btn_search.clicked.connect(self._search_customers)
        search_layout.addWidget(btn_search)
        main_layout.addLayout(search_layout)

        # Customers Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "شناسه", "کد مشتری", "نام شرکت / شخص", "رابط", "شماره تماس", "نوع", "وضعیت", "شهر / کشور"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        main_layout.addWidget(self.table)

        # Status footer
        self.lbl_status = QLabel("تعداد کل مشتریان: 0")
        main_layout.addWidget(self.lbl_status)

    def load_data(self):
        try:
            customers = self.service.get_all_customers()
            total = self.service.get_total_count()
            self._populate_table(customers)
            self.lbl_status.setText(f"تعداد کل مشتریان: {total}")
        except Exception as e:
            QMessageBox.critical(self, "خطا در بارگذاری", f"خطا در دریافت لیست مشتریان:\n{e}")

    def _search_customers(self):
        query = self.txt_search.text().strip()
        if not query:
            self.load_data()
            return

        try:
            customers = self.service.search_customers(query)
            self._populate_table(customers)
            self.lbl_status.setText(f"نتایج جستجو برای '{query}': {len(customers)} مورد")
        except Exception as e:
            QMessageBox.critical(self, "خطا در جستجو", f"خطا در جستجوی مشتریان:\n{e}")

    def _populate_table(self, customers: List[Customer]):
        self.table.setRowCount(0)
        for row, cust in enumerate(customers):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(cust.id)))
            self.table.setItem(row, 1, QTableWidgetItem(str(cust.customer_code)))
            self.table.setItem(row, 2, QTableWidgetItem(str(cust.company_name)))
            self.table.setItem(row, 3, QTableWidgetItem(str(cust.contact_person)))
            self.table.setItem(row, 4, QTableWidgetItem(str(cust.phone)))
            self.table.setItem(row, 5, QTableWidgetItem(str(cust.customer_type or "-")))
            self.table.setItem(row, 6, QTableWidgetItem(str(cust.status or "-")))
            self.table.setItem(row, 7, QTableWidgetItem(str(cust.city_country or "-")))

    def _open_new_customer_dialog(self):
        dlg = NewCustomerDialog(service=self.service, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_data()
