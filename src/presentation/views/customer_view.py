# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout, QMessageBox, QFrame, QLineEdit, QComboBox
)
from PySide6.QtCore import Qt
from src.domains.customer.repository import CustomerRepository
from src.presentation.viewmodels.customer_vm import CustomerViewModel

class CustomerFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ثبت پرونده مشتری جدید")
        self.setFixedWidth(460)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("""
            QDialog { background-color: #F8FAFC; font-family: 'Segoe UI', Tahoma; }
            QLabel { color: #334155; font-weight: 600; font-size: 13px; }
            QLineEdit, QComboBox { background-color: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 8px; padding: 7px 10px; color: #0F172A; font-size: 13px; }
            QLineEdit:focus, QComboBox:focus { border: 1.5px solid #0284C7; background-color: #F0F9FF; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        form = QFormLayout()
        self.txt_code = QLineEdit()
        self.txt_name = QLineEdit()
        self.txt_contact = QLineEdit()
        self.txt_phone = QLineEdit()
        self.txt_email = QLineEdit()
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["حقوقی", "حقیقی", "بین‌الملل"])
        self.txt_limit = QLineEdit("0")
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["فعال", "بالقوه", "تعلیق"])
        self.txt_location = QLineEdit("ایران")
        form.addRow("کد مشتری:", self.txt_code)
        form.addRow("نام شرکت / شخص:", self.txt_name)
        form.addRow("شخص رابط:", self.txt_contact)
        form.addRow("شماره تماس:", self.txt_phone)
        form.addRow("ایمیل:", self.txt_email)
        form.addRow("نوع مشتری:", self.cmb_type)
        form.addRow("سقف اعتبار (ریال):", self.txt_limit)
        form.addRow("وضعیت حساب:", self.cmb_status)
        form.addRow("شهر / کشور:", self.txt_location)
        layout.addLayout(form)
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("ذخیره و ثبت")
        btn_save.setStyleSheet("QPushButton { background-color: #0284C7; color: white; font-weight: bold; padding: 9px 20px; border-radius: 8px; border: none; } QPushButton:hover { background-color: #0369A1; }")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("انصراف")
        btn_cancel.setStyleSheet("QPushButton { background-color: #E2E8F0; color: #475569; font-weight: bold; padding: 9px 20px; border-radius: 8px; border: 1px solid #CBD5E1; } QPushButton:hover { background-color: #CBD5E1; }")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def get_data(self):
        return {"code": self.txt_code.text().strip(), "name": self.txt_name.text().strip(), "contact": self.txt_contact.text().strip(), "phone": self.txt_phone.text().strip(), "email": self.txt_email.text().strip(), "ctype": self.cmb_type.currentText(), "limit": self.txt_limit.text().strip(), "status": self.cmb_status.currentText(), "location": self.txt_location.text().strip()}

class CustomerManagementView(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.repo = CustomerRepository(db_manager=db_manager)
        self.vm = CustomerViewModel(self.repo)
        self._init_ui()
        self._connect_signals()
        self.vm.load_customers()

    def _init_ui(self):
        self.setStyleSheet("background-color: #F1F5F9;")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        header_frame = QFrame()
        header_frame.setStyleSheet("QFrame { background-color: #0284C7; border-radius: 12px; }")
        header_layout = QHBoxLayout(header_frame)
        title_lbl = QLabel("مدیریت ارتباط با مشتریان (CRM - DG02)")
        title_lbl.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: bold; background: transparent;")
        
        self.btn_refresh = QPushButton("بروزرسانی داده‌ها")
        self.btn_refresh.setStyleSheet("QPushButton { background-color: #FFFFFF; color: #0369A1; border-radius: 8px; padding: 8px 16px; font-weight: bold; } QPushButton:hover { background-color: #F0F9FF; }")
        self.btn_refresh.clicked.connect(self.vm.load_customers)

        self.btn_add = QPushButton("+ ثبت مشتری جدید")
        self.btn_add.setStyleSheet("QPushButton { background-color: #0369A1; color: #FFFFFF; border-radius: 8px; padding: 8px 18px; font-weight: bold; } QPushButton:hover { background-color: #075985; }")
        self.btn_add.clicked.connect(self._open_add_dialog)

        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_add)
        main_layout.addWidget(header_frame)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["کد مشتری", "نام شرکت / شخص", "شخص رابط", "شماره تماس", "نوع مشتری", "سقف اعتبار (ریال)", "وضعیت", "موقعیت"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        # استایل جدید جدول با هدر آبی تیره‌تر و کادربندی
        self.table.setStyleSheet("""
            QTableWidget { background-color: #FFFFFF; color: #0F172A; gridline-color: #E2E8F0; border: 1px solid #CBD5E1; border-radius: 12px; font-size: 13px; }
            QHeaderView::section { 
                background-color: #0369A1; 
                color: #FFFFFF; 
                padding: 12px; 
                border: 1px solid #0284C7;
                font-weight: bold; 
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTableWidget::item { padding: 10px; border-bottom: 1px solid #F1F5F9; }
        """)
        main_layout.addWidget(self.table)

    def _connect_signals(self):
        self.vm.data_loaded.connect(self._populate_table)
        self.vm.customer_added.connect(self._on_customer_added)

    def _populate_table(self, customers):
        self.table.setRowCount(0)
        for row_idx, cus in enumerate(customers):
            self.table.insertRow(row_idx)
            items = [cus.customer_code, cus.company_name, cus.contact_person, cus.phone, cus.customer_type, f"{cus.credit_limit:,.0f}" if cus.credit_limit else "0", cus.status, cus.city_country]
            for col_idx, val in enumerate(items):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

    def _open_add_dialog(self):
        dlg = CustomerFormDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if not data["code"] or not data["name"]: return
            self.vm.add_customer(data["code"], data["name"], data["contact"], data["phone"], data["email"], data["ctype"], data["limit"], data["status"], data["location"])

    def _on_customer_added(self, success, message):
        if success: QMessageBox.information(self, "موفقیت", message)
        else: QMessageBox.critical(self, "خطا", message)