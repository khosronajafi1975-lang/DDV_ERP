# -*- coding: utf-8 -*-
"""
ماژول DDV_ERP - مدیریت ارتباط با مشتریان (DG-02)
فرم استاندارد ثبت و ویرایش مشتری (Customer Registration Dialog/Form)
"""

from typing import Any, Dict, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QComboBox, QTextEdit, QPushButton,
    QGroupBox, QMessageBox, QScrollArea, QFrame
)


class CustomerRegistrationDialog(QDialog):
    """
    پنجره فرم ثبت مشخصات کامل مشتری
    سیگنال customer_submitted را با تمام فیلدهای استاندارد ارسال می‌کند.
    """
    customer_submitted = Signal(dict)

    def __init__(self, parent: Optional[QWidget] = None, initial_data: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ثبت پرونده مشتری جدید")
        self.setMinimumSize(780, 620)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.initial_data = initial_data or {}
        
        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
                color: #F8FAFC;
            }
            QGroupBox {
                border: 1px solid #334155;
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 14px;
                font-weight: bold;
                color: #93C5FD;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top right;
                padding: 0 10px;
                background-color: #0F172A;
            }
            QLabel {
                color: #94A3B8;
                font-size: 12px;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 6px;
                color: #F8FAFC;
                padding: 7px 10px;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 1px solid #3B82F6;
                background-color: #1E293B;
            }
        """)

        self._init_ui()
        if self.initial_data:
            self._fill_initial_data()

    def _init_ui(self) -> None:
        dialog_layout = QVBoxLayout(self)
        dialog_layout.setContentsMargins(14, 14, 14, 14)
        dialog_layout.setSpacing(12)

        # ناحیه اسکرول برای صفحات با رزولوشن مختلف
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        container = QWidget()
        form_layout = QVBoxLayout(container)
        form_layout.setSpacing(14)

        # ۱. اطلاعات پایه و هویتی
        form_layout.addWidget(self._build_identity_box())

        # ۲. اطلاعات تماس و آدرس
        form_layout.addWidget(self._build_contact_box())

        # ۳. تنظیمات تجاری و مالی
        form_layout.addWidget(self._build_commercial_box())

        scroll.setWidget(container)
        dialog_layout.addWidget(scroll, 1)

        # دکمه‌های تایید و لغو
        dialog_layout.addLayout(self._build_actions())

    def _build_identity_box(self) -> QGroupBox:
        box = QGroupBox("اطلاعات هویتی و ثبتی")
        grid = QGridLayout(box)
        grid.setSpacing(10)

        self.txt_customer_code = QLineEdit()
        self.txt_customer_code.setPlaceholderText("مثال: C-1045")
        grid.addWidget(QLabel("کد مشتری: *"), 0, 0)
        grid.addWidget(self.txt_customer_code, 0, 1)

        self.cmb_customer_type = QComboBox()
        self.cmb_customer_type.addItems(["حقوقی (شرکت)", "حقیقی", "دولتی / سازمانی"])
        grid.addWidget(QLabel("نوع مشتری:"), 0, 2)
        grid.addWidget(self.cmb_customer_type, 0, 3)

        self.txt_company_name = QLineEdit()
        self.txt_company_name.setPlaceholderText("نام رسمی شرکت یا نام و نام‌خانوادگی")
        grid.addWidget(QLabel("نام کامل: *"), 1, 0)
        grid.addWidget(self.txt_company_name, 1, 1, 1, 3)

        self.txt_national_id = QLineEdit()
        self.txt_national_id.setPlaceholderText("شناسه ملی / کد ملی")
        grid.addWidget(QLabel("شناسه/کد ملی:"), 2, 0)
        grid.addWidget(self.txt_national_id, 2, 1)

        self.txt_economic_code = QLineEdit()
        self.txt_economic_code.setPlaceholderText("کد اقتصادی")
        grid.addWidget(QLabel("کد اقتصادی:"), 2, 2)
        grid.addWidget(self.txt_economic_code, 2, 3)

        return box

    def _build_contact_box(self) -> QGroupBox:
        box = QGroupBox("اطلاعات تماس و نشانی قانونی")
        grid = QGridLayout(box)
        grid.setSpacing(10)

        self.txt_country = QLineEdit("ایران")
        grid.addWidget(QLabel("کشور:"), 0, 0)
        grid.addWidget(self.txt_country, 0, 1)

        self.txt_city = QLineEdit()
        self.txt_city.setPlaceholderText("مثلاً تهران")
        grid.addWidget(QLabel("شهر:"), 0, 2)
        grid.addWidget(self.txt_city, 0, 3)

        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("021-xxxxxxxx")
        grid.addWidget(QLabel("تلفن ثابت:"), 1, 0)
        grid.addWidget(self.txt_phone, 1, 1)

        self.txt_mobile = QLineEdit()
        self.txt_mobile.setPlaceholderText("09xxxxxxxxx")
        grid.addWidget(QLabel("شماره همراه:"), 1, 2)
        grid.addWidget(self.txt_mobile, 1, 3)

        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("info@company.com")
        grid.addWidget(QLabel("ایمیل:"), 2, 0)
        grid.addWidget(self.txt_email, 2, 1)

        self.txt_postal_code = QLineEdit()
        self.txt_postal_code.setPlaceholderText("کد پستی ۱۰ رقمی")
        grid.addWidget(QLabel("کد پستی:"), 2, 2)
        grid.addWidget(self.txt_postal_code, 2, 3)

        self.txt_address = QTextEdit()
        self.txt_address.setMaximumHeight(65)
        self.txt_address.setPlaceholderText("نشانی دقیق رسمی...")
        grid.addWidget(QLabel("آدرس:"), 3, 0)
        grid.addWidget(self.txt_address, 3, 1, 1, 3)

        return box

    def _build_commercial_box(self) -> QGroupBox:
        box = QGroupBox("شرایط تجاری و اعتباری")
        grid = QGridLayout(box)
        grid.setSpacing(10)

        self.cmb_group = QComboBox()
        self.cmb_group.addItems(["صاحب کالا", "واردکننده", "صادرکننده", "نماینده ترخیص", "همکار لجستیک"])
        grid.addWidget(QLabel("گروه مشتری:"), 0, 0)
        grid.addWidget(self.cmb_group, 0, 1)

        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["فعال", "غیرفعال", "مسدود"])
        grid.addWidget(QLabel("وضعیت:"), 0, 2)
        grid.addWidget(self.cmb_status, 0, 3)

        self.txt_credit_limit = QLineEdit("0")
        self.txt_credit_limit.setPlaceholderText("سقف اعتبار مالی")
        grid.addWidget(QLabel("سقف اعتبار (ریال):"), 1, 0)
        grid.addWidget(self.txt_credit_limit, 1, 1)

        self.cmb_currency = QComboBox()
        self.cmb_currency.addItems(["IRR", "USD", "EUR", "AED", "CNY"])
        grid.addWidget(QLabel("ارز پیش‌فرض:"), 1, 2)
        grid.addWidget(self.cmb_currency, 1, 3)

        return box

    def _build_actions(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        bar.setSpacing(10)

        btn_save = QPushButton("ذخیره و ثبت مشتری")
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 9px 24px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        btn_save.clicked.connect(self._on_save_clicked)

        btn_cancel = QPushButton("انصراف")
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #334155;
                color: #CBD5E1;
                border-radius: 6px;
                padding: 9px 20px;
            }
            QPushButton:hover {
                background-color: #475569;
            }
        """)
        btn_cancel.clicked.connect(self.reject)

        bar.addStretch()
        bar.addWidget(btn_save)
        bar.addWidget(btn_cancel)
        return bar

    def _on_save_clicked(self) -> None:
        # اعتبارسنجی اولیه
        code = self.txt_customer_code.text().strip()
        name = self.txt_company_name.text().strip()

        if not code or not name:
            QMessageBox.warning(self, "خطای اعتبارسنجی", "لطفاً کد مشتری و نام مشتری را وارد نمایید.")
            return

        payload = {
            "customer_code": code,
            "company_name": name,
            "customer_type": self.cmb_customer_type.currentText(),
            "national_id": self.txt_national_id.text().strip(),
            "economic_code": self.txt_economic_code.text().strip(),
            "country": self.txt_country.text().strip(),
            "city": self.txt_city.text().strip(),
            "phone": self.txt_phone.text().strip(),
            "mobile": self.txt_mobile.text().strip(),
            "email": self.txt_email.text().strip(),
            "postal_code": self.txt_postal_code.text().strip(),
            "address": self.txt_address.toPlainText().strip(),
            "customer_group": self.cmb_group.currentText(),
            "status": self.cmb_status.currentText(),
            "credit_limit": self.txt_credit_limit.text().strip(),
            "currency": self.cmb_currency.currentText()
        }

        self.customer_submitted.emit(payload)
        self.accept()

    def _fill_initial_data(self) -> None:
        self.txt_customer_code.setText(str(self.initial_data.get("customer_code", "")))
        self.txt_company_name.setText(str(self.initial_data.get("company_name", "")))
        self.txt_phone.setText(str(self.initial_data.get("phone", "")))
        self.txt_email.setText(str(self.initial_data.get("email", "")))
        self.txt_city.setText(str(self.initial_data.get("city", "")))
        self.txt_country.setText(str(self.initial_data.get("country", "ایران")))
