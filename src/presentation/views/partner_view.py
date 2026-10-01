# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QComboBox, QDialog, QGridLayout,
    QMessageBox, QFrame
)
from PySide6.QtCore import Qt
from src.domains.partner.repository import PartnerRepository
from src.presentation.viewmodels.partner_vm import PartnerViewModel

class PartnerFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ثبت مشخصات طرف حساب / شریک تجاری")
        self.setFixedWidth(560)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("""
            QDialog {
                background-color: #F8FAFC;
                font-family: 'Segoe UI', Tahoma;
            }
            QLabel {
                color: #334155;
                font-weight: 600;
                font-size: 12px;
            }
            QLineEdit, QComboBox {
                background-color: #FFFFFF;
                border: 1.5px solid #CBD5E1;
                border-radius: 8px;
                padding: 7px 10px;
                color: #0F172A;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1.5px solid #0284C7;
                background-color: #F0F9FF;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(12)

        self.txt_code = QLineEdit()
        self.txt_name = QLineEdit()
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["کریر / خط کشتیرانی", "کریر جاده‌ای", "خطوط هوایی", "فورواردر همکار", "کارگزار گمرکی / ترخیص‌کار", "انباردار / پایانه", "تأمین‌کننده خدمات"])
        
        self.txt_national_id = QLineEdit()
        self.txt_economic_code = QLineEdit()
        self.txt_contact = QLineEdit()
        self.txt_phone = QLineEdit()
        self.txt_email = QLineEdit()
        self.txt_location = QLineEdit("ایران / تهران")
        
        self.txt_limit = QLineEdit("0")
        self.cmb_currency = QComboBox()
        self.cmb_currency.addItems(["IRR", "USD", "EUR", "AED", "CNY"])
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["فعال", "در حال اعتبارسنجی", "مسدود"])
        self.txt_swift = QLineEdit()

        grid.addWidget(QLabel("کد شناسایی سیستمی:"), 0, 0)
        grid.addWidget(self.txt_code, 0, 1)
        grid.addWidget(QLabel("نام شرکت / عنوان:"), 0, 2)
        grid.addWidget(self.txt_name, 0, 3)

        grid.addWidget(QLabel("دسته‌بندی همکار:"), 1, 0)
        grid.addWidget(self.cmb_type, 1, 1)
        grid.addWidget(QLabel("شناسه ملی / ثبت:"), 1, 2)
        grid.addWidget(self.txt_national_id, 1, 3)

        grid.addWidget(QLabel("کد اقتصادی:"), 2, 0)
        grid.addWidget(self.txt_economic_code, 2, 1)
        grid.addWidget(QLabel("شخص رابط / مدیر:"), 2, 2)
        grid.addWidget(self.txt_contact, 2, 3)

        grid.addWidget(QLabel("شماره تماس:"), 3, 0)
        grid.addWidget(self.txt_phone, 3, 1)
        grid.addWidget(QLabel("ایمیل سازمانی:"), 3, 2)
        grid.addWidget(self.txt_email, 3, 3)

        grid.addWidget(QLabel("سقف اعتبار:"), 4, 0)
        grid.addWidget(self.txt_limit, 4, 1)
        grid.addWidget(QLabel("ارز مبنا:"), 4, 2)
        grid.addWidget(self.cmb_currency, 4, 3)

        grid.addWidget(QLabel("کد سوئیفت / شبا:"), 5, 0)
        grid.addWidget(self.txt_swift, 5, 1)
        grid.addWidget(QLabel("وضعیت حساب:"), 5, 2)
        grid.addWidget(self.cmb_status, 5, 3)

        grid.addWidget(QLabel("کشور / شهر:"), 6, 0)
        grid.addWidget(self.txt_location, 6, 1, 1, 3)

        layout.addLayout(grid)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        btn_save = QPushButton("ذخیره و ثبت")
        btn_save.setStyleSheet("""
            QPushButton { background-color: #0284C7; color: #FFFFFF; font-weight: bold; padding: 9px 24px; border-radius: 8px; border: none; }
            QPushButton:hover { background-color: #0369A1; }
        """)
        btn_save.clicked.connect(self.accept)
        
        btn_cancel = QPushButton("انصراف")
        btn_cancel.setStyleSheet("""
            QPushButton { background-color: #E2E8F0; color: #475569; font-weight: bold; padding: 9px 20px; border-radius: 8px; border: 1px solid #CBD5E1; }
            QPushButton:hover { background-color: #CBD5E1; }
        """)
        btn_cancel.clicked.connect(self.reject)
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def get_data(self):
        return {
            "partner_code": self.txt_code.text().strip(),
            "company_name": self.txt_name.text().strip(),
            "partner_type": self.cmb_type.currentText(),
            "national_id": self.txt_national_id.text().strip(),
            "economic_code": self.txt_economic_code.text().strip(),
            "contact_person": self.txt_contact.text().strip(),
            "phone": self.txt_phone.text().strip(),
            "email": self.txt_email.text().strip(),
            "country_city": self.txt_location.text().strip(),
            "credit_limit": self.txt_limit.text().strip(),
            "currency": self.cmb_currency.currentText(),
            "status": self.cmb_status.currentText(),
            "bank_swift": self.txt_swift.text().strip()
        }

class PartnerManagementView(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.repo = PartnerRepository(db_mgr=db_manager)
        self.vm = PartnerViewModel(self.repo)

        self._init_ui()
        self._connect_signals()
        self.vm.load_partners()

    def _init_ui(self):
        self.setStyleSheet("background-color: #F1F5F9;")
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # نوار سربرگ مدرن با گوشه‌های گرد
        header_frame = QFrame()
        header_frame.setStyleSheet("QFrame { background-color: #0284C7; border-radius: 12px; }")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 16, 20, 16)
        header_layout.setSpacing(12)

        title_lbl = QLabel("مدیریت طرف‌های حساب و شرکای تجاری (DG-03)")
        title_lbl.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: bold; background: transparent;")
        
        self.btn_refresh = QPushButton("بروزرسانی لیست")
        self.btn_refresh.setStyleSheet("""
            QPushButton { background-color: #FFFFFF; color: #0369A1; border-radius: 8px; padding: 8px 16px; font-weight: bold; }
            QPushButton:hover { background-color: #F0F9FF; }
        """)
        self.btn_refresh.clicked.connect(self.vm.load_partners)

        self.btn_add = QPushButton("+ ثبت طرف حساب جدید")
        self.btn_add.setStyleSheet("""
            QPushButton { background-color: #0369A1; color: #FFFFFF; border-radius: 8px; padding: 8px 18px; font-weight: bold; }
            QPushButton:hover { background-color: #075985; }
        """)
        self.btn_add.clicked.connect(self._open_add_dialog)

        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_add)
        main_layout.addWidget(header_frame)

        # جدول با سربرگ آبی سرمه‌ای و کادربندی‌های گرد
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "کد همکار", "نام شرکت / عنوان", "دسته‌بندی نقش", "شناسه ملی",
            "شخص رابط", "شماره تماس", "سقف اعتبار", "ارز", "وضعیت"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                color: #0F172A;
                gridline-color: #E2E8F0;
                border: 1px solid #CBD5E1;
                border-radius: 12px;
                font-size: 13px;
                selection-background-color: #E0F2FE;
                selection-color: #0369A1;
            }
            QHeaderView::section {
                background-color: #0369A1;
                color: #FFFFFF;
                padding: 12px;
                border: 1px solid #0284C7;
                font-weight: bold;
                font-size: 13px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #F1F5F9;
            }
        """)
        main_layout.addWidget(self.table)

    def _connect_signals(self):
        self.vm.data_loaded.connect(self._populate_table)
        self.vm.partner_added.connect(self._on_partner_added)

    def _populate_table(self, partners):
        self.table.setRowCount(0)
        for row_idx, p in enumerate(partners):
            self.table.insertRow(row_idx)
            items = [
                p.partner_code,
                p.company_name,
                p.partner_type,
                p.national_id or "-",
                p.contact_person or "-",
                p.phone or "-",
                f"{p.credit_limit:,.0f}" if p.credit_limit else "0",
                p.currency,
                p.status
            ]
            for col_idx, val in enumerate(items):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, item)

    def _open_add_dialog(self):
        dlg = PartnerFormDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if not data["partner_code"] or not data["company_name"]:
                QMessageBox.warning(self, "خطا", "کد همکار و نام شرکت الزامی است.")
                return
            self.vm.add_partner(data)

    def _on_partner_added(self, success, message):
        if success:
            QMessageBox.information(self, "موفقیت", message)
        else:
            QMessageBox.critical(self, "خطا", message)