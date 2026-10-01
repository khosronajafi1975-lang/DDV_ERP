from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.presentation.viewmodels.inquiry_form_vm import InquiryFormViewModel


class InquiryCreateView(QWidget):
    """
    فرم ثبت استعلام و تشکیل پرونده حمل و نقل بین‌المللی
    طراحی شده با استایل استاندارد شرکتی، هماهنگ با تم روشن و کنتراست بالا
    """

    def __init__(self, view_model: InquiryFormViewModel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.vm = view_model
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # استایل‌شیت یکپارچه و خوانا برای کل فرم
        self.setStyleSheet("""
            QWidget {
                background-color: #F8FAFC;
                color: #0F172A;
                font-family: 'Segoe UI', Tahoma, sans-serif;
            }
            QGroupBox {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                margin-top: 14px;
                font-weight: bold;
                font-size: 12px;
                color: #0F172A;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top right;
                padding: 0 10px;
                background-color: #FFFFFF;
                color: #0A2540;
                font-weight: bold;
            }
            QLabel {
                background-color: transparent;
                color: #334155;
                font-size: 11px;
                font-weight: 500;
            }
            QLineEdit, QComboBox {
                background-color: #FFFFFF;
                border: 1px solid #94A3B8;
                border-radius: 5px;
                padding: 5px 8px;
                min-height: 24px;
                color: #0F172A;
                font-size: 11px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1.5px solid #0066CC;
                background-color: #F0F7FF;
            }
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                gridline-color: #E2E8F0;
                color: #0F172A;
            }
            QHeaderView::section {
                background-color: #0A2540;
                color: #FFFFFF;
                padding: 6px;
                font-weight: bold;
                font-size: 11px;
                border: none;
            }
            QCheckBox {
                color: #1E293B;
                font-size: 11px;
                font-weight: 500;
                spacing: 6px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #64748B;
                background-color: #FFFFFF;
            }
            QCheckBox::indicator:checked {
                background-color: #0066CC;
                border: 1px solid #0066CC;
            }
        """)

        self._setup_ui()
        self._bind_view_model()

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 12, 16, 16)
        main_layout.setSpacing(12)

        # نوار هدر و دکمه‌های اقدام
        main_layout.addLayout(self._create_header_toolbar())

        # ناحیه اسکرول برای محتوای اصلی
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")

        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(4, 4, 4, 10)
        lay.setSpacing(14)

        # بخش ۱: کارت‌های مشخصات پرونده، مشتری و مسیر
        top_cards_layout = QHBoxLayout()
        top_cards_layout.setSpacing(12)
        top_cards_layout.addWidget(self._build_case_info_box(), 1)
        top_cards_layout.addWidget(self._build_client_info_box(), 1)
        top_cards_layout.addWidget(self._build_route_info_box(), 1)
        lay.addLayout(top_cards_layout)

        # بخش ۲: ابعاد و محاسبات بار
        lay.addWidget(self._build_cargo_box())

        # بخش ۳: نیازمندی‌ها و خدمات جانبی
        lay.addWidget(self._build_services_box())

        # بخش ۴: ردیف‌های هزینه‌ای و اسناد
        lower_layout = QHBoxLayout()
        lower_layout.setSpacing(12)
        lower_layout.addWidget(self._build_quote_items_box(), 3)
        lower_layout.addWidget(self._build_attachments_box(), 2)
        lay.addLayout(lower_layout)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _create_header_toolbar(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 4)

        title_box = QVBoxLayout()
        lbl_title = QLabel("ثبت استعلام حمل (تشکیل پرونده جدید)")
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0A2540;")
        lbl_sub = QLabel("شماره پیش‌نویس: [تخصیص خودکار سیستمی]")
        lbl_sub.setStyleSheet("font-size: 11px; color: #64748B;")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)
        bar.addLayout(title_box)

        bar.addStretch(1)

        self.btn_cancel = QPushButton("انصراف")
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #475569;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #F1F5F9; }
        """)

        self.btn_draft = QPushButton("ذخیره موقت")
        self.btn_draft.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #0284C7;
                border: 1px solid #0284C7;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #E0F2FE; }
        """)

        self.btn_save_submit = QPushButton("💾 ذخیره و ارسال")
        self.btn_save_submit.setStyleSheet("""
            QPushButton {
                background-color: #0066CC;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 20px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0052A3; }
        """)

        bar.addWidget(self.btn_cancel)
        bar.addWidget(self.btn_draft)
        bar.addWidget(self.btn_save_submit)
        return bar

    def _build_case_info_box(self) -> QGroupBox:
        grp = QGroupBox("مشخصات پرونده")
        lay = QGridLayout(grp)
        lay.setSpacing(8)

        self.cb_priority = QComboBox()
        self.cb_priority.addItems(["عادی (Normal)", "فوری (Urgent)", "بسیار مهم (Critical)"])

        self.txt_sales_expert = QLineEdit()
        self.txt_sales_expert.setPlaceholderText("نام کارشناس فروش...")

        self.cb_branch = QComboBox()
        self.cb_branch.addItems(["دفتر مرکزی تهران", "دفتر بندرعباس", "دفتر بازرگان", "دفتر دبی"])

        lay.addWidget(QLabel("اولویت پرونده:"), 0, 0)
        lay.addWidget(self.cb_priority, 0, 1)

        lay.addWidget(QLabel("کارشناس فروش:"), 1, 0)
        lay.addWidget(self.txt_sales_expert, 1, 1)

        lay.addWidget(QLabel("شعبه مربوطه:"), 2, 0)
        lay.addWidget(self.cb_branch, 2, 1)

        return grp

    def _build_client_info_box(self) -> QGroupBox:
        grp = QGroupBox("مشتری و صاحب کالا")
        lay = QGridLayout(grp)
        lay.setSpacing(8)

        self.txt_client_name = QLineEdit()
        self.txt_client_name.setPlaceholderText("نام کامل شرکت یا مشتری...")

        self.txt_contact_person = QLineEdit()
        self.txt_contact_person.setPlaceholderText("شخص رابط / مدیر بازرگانی")

        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("0912xxxxxxx")

        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("info@company.com")

        lay.addWidget(QLabel("نام مشتری:*"), 0, 0)
        lay.addWidget(self.txt_client_name, 0, 1)

        lay.addWidget(QLabel("شخص رابط:"), 0, 2)
        lay.addWidget(self.txt_contact_person, 0, 3)

        lay.addWidget(QLabel("تلفن تماس:*"), 1, 0)
        lay.addWidget(self.txt_phone, 1, 1)

        lay.addWidget(QLabel("ایمیل:"), 1, 2)
        lay.addWidget(self.txt_email, 1, 3)

        return grp

    def _build_route_info_box(self) -> QGroupBox:
        grp = QGroupBox("مسیر و روش حمل")
        lay = QGridLayout(grp)
        lay.setSpacing(8)

        self.cb_mode = QComboBox()
        self.cb_mode.addItems(["دریایی (Sea Freight)", "هوایی (Air Freight)", "زمینی / جاده‌ای (Road)", "ریلی (Rail)", "ترکیبی (Multimodal)"])

        self.cb_incoterm = QComboBox()
        self.cb_incoterm.addItems(["FOB", "EXW", "CFR", "CIF", "FCA", "DDP", "CPT"])

        self.txt_origin_country = QLineEdit()
        self.txt_origin_country.setPlaceholderText("مثال: چین (شانگهای)")

        self.txt_dest_country = QLineEdit()
        self.txt_dest_country.setPlaceholderText("مثال: ایران (بندرعباس)")

        lay.addWidget(QLabel("روش حمل:"), 0, 0)
        lay.addWidget(self.cb_mode, 0, 1)

        lay.addWidget(QLabel("اینکوترمز:"), 0, 2)
        lay.addWidget(self.cb_incoterm, 0, 3)

        lay.addWidget(QLabel("مبدأ:*"), 1, 0)
        lay.addWidget(self.txt_origin_country, 1, 1)

        lay.addWidget(QLabel("مقصد:*"), 1, 2)
        lay.addWidget(self.txt_dest_country, 1, 3)

        return grp

    def _build_cargo_box(self) -> QGroupBox:
        grp = QGroupBox("اطلاعات کالا، ابعاد و محاسبات اوزان")
        lay = QHBoxLayout(grp)
        lay.setSpacing(14)

        # جدول ابعاد کالا
        v_table = QVBoxLayout()
        self.tbl_dimensions = QTableWidget(0, 5)
        self.tbl_dimensions.setHorizontalHeaderLabels([
            "طول (cm)", "عرض (cm)", "ارتفاع (cm)", "تعداد", "حجم (CBM)"
        ])
        self.tbl_dimensions.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_dimensions.setFixedHeight(140)
        v_table.addWidget(self.tbl_dimensions)

        h_tbl_btn = QHBoxLayout()
        self.btn_add_dim = QPushButton("+ افزودن ردیف بسته")
        self.btn_add_dim.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; padding: 4px 10px; font-size: 11px; border-radius: 4px;")
        self.btn_del_dim = QPushButton("- حذف ردیف")
        self.btn_del_dim.setStyleSheet("background-color: #FEE2E2; color: #DC2626; border: 1px solid #FECACA; padding: 4px 10px; font-size: 11px; border-radius: 4px;")
        h_tbl_btn.addWidget(self.btn_add_dim)
        h_tbl_btn.addWidget(self.btn_del_dim)
        h_tbl_btn.addStretch(1)
        v_table.addLayout(h_tbl_btn)
        lay.addLayout(v_table, 3)

        # پنل خلاصه محاسبات
        calc_frame = QFrame()
        calc_frame.setStyleSheet("background-color: #F1F5F9; border-radius: 6px; border: 1px solid #E2E8F0; padding: 8px;")
        v_calc = QVBoxLayout(calc_frame)
        v_calc.setSpacing(6)

        v_calc.addWidget(QLabel("وزن ناخالص (Gross - kg):"))
        self.txt_gross_weight = QLineEdit()
        self.txt_gross_weight.setText("0.0")
        v_calc.addWidget(self.txt_gross_weight)

        v_calc.addWidget(QLabel("وزن خالص (Net - kg):"))
        self.txt_net_weight = QLineEdit()
        self.txt_net_weight.setText("0.0")
        v_calc.addWidget(self.txt_net_weight)

        h_cbm = QHBoxLayout()
        h_cbm.addWidget(QLabel("مجموع CBM:"))
        self.lbl_total_cbm = QLabel("0.0000")
        self.lbl_total_cbm.setStyleSheet("font-weight: bold; color: #0066CC;")
        h_cbm.addStretch(1)
        h_cbm.addWidget(self.lbl_total_cbm)
        v_calc.addLayout(h_cbm)

        h_chg = QHBoxLayout()
        h_chg.addWidget(QLabel("وزن قابل محاسبه (Chargeable):"))
        self.lbl_chargeable_weight = QLabel("0.000 kg")
        self.lbl_chargeable_weight.setStyleSheet("font-weight: bold; color: #16A34A; font-size: 12px;")
        h_chg.addStretch(1)
        h_chg.addWidget(self.lbl_chargeable_weight)
        v_calc.addLayout(h_chg)

        lay.addWidget(calc_frame, 1)
        return grp

    def _build_services_box(self) -> QGroupBox:
        grp = QGroupBox("گزینه‌ها و نیازمندی‌های سرویس")
        lay = QHBoxLayout(grp)
        lay.setContentsMargins(14, 12, 14, 12)

        self.chk_customs = QCheckBox("ترخیص گمرکی")
        self.chk_pickup = QCheckBox("پیک‌آپ از مبدأ (Pickup)")
        self.chk_insurance = QCheckBox("بیمه محموله")
        self.chk_danger = QCheckBox("کالای خطرناک (DG / IMO)")
        self.chk_stackable = QCheckBox("امکان چیدمان روی هم (Stackable)")

        lay.addWidget(self.chk_customs)
        lay.addWidget(self.chk_pickup)
        lay.addWidget(self.chk_insurance)
        lay.addWidget(self.chk_danger)
        lay.addWidget(self.chk_stackable)
        return grp

    def _build_quote_items_box(self) -> QGroupBox:
        grp = QGroupBox("ریز اقلام قیمت‌گذاری و هزینه‌ها")
        lay = QVBoxLayout(grp)

        self.tbl_quotes = QTableWidget(0, 4)
        self.tbl_quotes.setHorizontalHeaderLabels(["شرح هزینه", "مبلغ", "ارز", "ملاحظات"])
        self.tbl_quotes.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_quotes.setFixedHeight(120)
        lay.addWidget(self.tbl_quotes)

        h_btn = QHBoxLayout()
        self.btn_add_quote = QPushButton("+ افزودن آیتم هزینه")
        self.btn_add_quote.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; padding: 4px 10px; font-size: 11px; border-radius: 4px;")
        h_btn.addWidget(self.btn_add_quote)
        h_btn.addStretch(1)
        lay.addLayout(h_btn)

        return grp

    def _build_attachments_box(self) -> QGroupBox:
        grp = QGroupBox("پیوست اسناد پرونده")
        lay = QVBoxLayout(grp)

        self.tbl_files = QTableWidget(0, 2)
        self.tbl_files.setHorizontalHeaderLabels(["نام فایل", "مسیر"])
        self.tbl_files.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tbl_files.setFixedHeight(120)
        lay.addWidget(self.tbl_files)

        h_btn = QHBoxLayout()
        self.btn_add_file = QPushButton("📎 انتخاب فایل پیوست...")
        self.btn_add_file.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; padding: 4px 10px; font-size: 11px; border-radius: 4px;")
        h_btn.addWidget(self.btn_add_file)
        h_btn.addStretch(1)
        lay.addLayout(h_btn)

        return grp

    def _bind_view_model(self) -> None:
        self.btn_add_dim.clicked.connect(self._add_dim_row)
        self.btn_del_dim.clicked.connect(self._del_dim_row)
        self.btn_add_quote.clicked.connect(self._add_quote_row)
        self.btn_add_file.clicked.connect(self._browse_file)
        self.btn_save_submit.clicked.connect(self._on_submit)
        self.btn_draft.clicked.connect(self._on_submit)

        self.tbl_dimensions.itemChanged.connect(self._on_dim_changed)
        self.txt_gross_weight.textChanged.connect(self._on_weight_changed)

        if hasattr(self.vm, "calculation_updated"):
            self.vm.calculation_updated.connect(self._update_calc_ui)
        if hasattr(self.vm, "submission_success"):
            self.vm.submission_success.connect(self._show_success)
        if hasattr(self.vm, "submission_failed"):
            self.vm.submission_failed.connect(self._show_error)

    def _add_dim_row(self) -> None:
        r = self.tbl_dimensions.rowCount()
        self.tbl_dimensions.insertRow(r)
        for c in range(4):
            self.tbl_dimensions.setItem(r, c, QTableWidgetItem("0"))
        res_item = QTableWidgetItem("0.000")
        res_item.setFlags(res_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.tbl_dimensions.setItem(r, 4, res_item)

    def _del_dim_row(self) -> None:
        r = self.tbl_dimensions.currentRow()
        if r >= 0:
            self.tbl_dimensions.removeRow(r)
            self._recalculate()

    def _add_quote_row(self) -> None:
        r = self.tbl_quotes.rowCount()
        self.tbl_quotes.insertRow(r)
        self.tbl_quotes.setItem(r, 0, QTableWidgetItem("کرایه حمل پایه"))
        self.tbl_quotes.setItem(r, 1, QTableWidgetItem("0"))
        self.tbl_quotes.setItem(r, 2, QTableWidgetItem("USD"))
        self.tbl_quotes.setItem(r, 3, QTableWidgetItem("-"))

    def _browse_file(self) -> None:
        fpath, _ = QFileDialog.getOpenFileName(self, "انتخاب سند پیوست")
        if fpath:
            import os
            fname = os.path.basename(fpath)
            r = self.tbl_files.rowCount()
            self.tbl_files.insertRow(r)
            self.tbl_files.setItem(r, 0, QTableWidgetItem(fname))
            self.tbl_files.setItem(r, 1, QTableWidgetItem(fpath))

    def _on_dim_changed(self, item: QTableWidgetItem) -> None:
        self._recalculate()

    def _on_weight_changed(self, text: str) -> None:
        self._recalculate()

    def _recalculate(self) -> None:
        dims = []
        for r in range(self.tbl_dimensions.rowCount()):
            try:
                l = float(self.tbl_dimensions.item(r, 0).text() if self.tbl_dimensions.item(r, 0) else 0)
                w = float(self.tbl_dimensions.item(r, 1).text() if self.tbl_dimensions.item(r, 1) else 0)
                h = float(self.tbl_dimensions.item(r, 2).text() if self.tbl_dimensions.item(r, 2) else 0)
                q = int(self.tbl_dimensions.item(r, 3).text() if self.tbl_dimensions.item(r, 3) else 1)
                cbm = (l * w * h * q) / 1_000_000.0
                if self.tbl_dimensions.item(r, 4):
                    self.tbl_dimensions.item(r, 4).setText(f"{cbm:.4f}")
                dims.append({"length": l, "width": w, "height": h, "quantity": q})
            except ValueError:
                pass

        try:
            gw = float(self.txt_gross_weight.text())
        except ValueError:
            gw = 0.0

        if hasattr(self.vm, "recalculate"):
            self.vm.recalculate(dims, gw)

    def _update_calc_ui(self, data: dict) -> None:
        self.lbl_total_cbm.setText(f"{data.get('total_cbm', 0.0):.4f}")
        self.lbl_chargeable_weight.setText(f"{data.get('chargeable_weight', 0.0):,.2f} kg")

    def _on_submit(self) -> None:
        metadata = {
            "client_name": self.txt_client_name.text().strip(),
            "contact_person": self.txt_contact_person.text().strip(),
            "phone": self.txt_phone.text().strip(),
            "email": self.txt_email.text().strip(),
            "mode": self.cb_mode.currentText(),
            "incoterm": self.cb_incoterm.currentText(),
            "origin": self.txt_origin_country.text().strip(),
            "destination": self.txt_dest_country.text().strip(),
            "priority": self.cb_priority.currentText(),
            "sales_expert": self.txt_sales_expert.text().strip(),
            "branch": self.cb_branch.currentText(),
            "has_customs": self.chk_customs.isChecked(),
            "has_pickup": self.chk_pickup.isChecked(),
            "has_insurance": self.chk_insurance.isChecked(),
            "is_dangerous": self.chk_danger.isChecked(),
            "is_stackable": self.chk_stackable.isChecked(),
        }
        if hasattr(self.vm, "submit_form"):
            self.vm.submit_form(metadata)

    def _show_success(self, msg: str) -> None:
        QMessageBox.information(self, "موفقیت", msg)

    def _show_error(self, err: str) -> None:
        QMessageBox.critical(self, "خطا در ثبت", err)
