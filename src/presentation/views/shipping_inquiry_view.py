from decimal import Decimal
from datetime import datetime
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, 
    QHeaderView, QMessageBox, QFrame, QScrollArea, QAbstractItemView, QListView
)
from sqlalchemy import text
from src.infrastructure.database.session import get_session_manager

COMBO_STYLE = """
QComboBox {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    min-height: 24px;
}
QComboBox:hover {
    border-color: #3B82F6;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top left;
    width: 25px;
    border-right-width: 1px;
    border-right-color: #E2E8F0;
    border-right-style: solid;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #0F172A;
    selection-background-color: #E2E8F0;
    selection-color: #0F172A;
    border: 1px solid #CBD5E1;
    outline: none;
    padding: 4px;
}
"""

LINE_EDIT_STYLE = """
QLineEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    min-height: 24px;
}
QLineEdit:focus {
    border-color: #3B82F6;
}
QLineEdit:read-only {
    background-color: #F8FAFC;
    color: #64748B;
}
"""

class ShippingInquiryView(QWidget):
    inquiry_saved = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()
        self._load_masterdata()
        self._generate_case_number()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        container = QWidget()
        container.setLayoutDirection(Qt.RightToLeft)
        c_layout = QVBoxLayout(container)
        c_layout.setSpacing(15)

        # ---------------- 1. Action Header ----------------
        header_card = QFrame()
        header_card.setStyleSheet("background: #FFFFFF; border-radius: 8px; border: 1px solid #E2E8F0;")
        h_layout = QHBoxLayout(header_card)
        h_layout.setContentsMargins(15, 10, 15, 10)

        self.btn_save = QPushButton("ذخیره")
        self.btn_save.setStyleSheet("background: #1D4ED8; color: white; padding: 7px 22px; border-radius: 6px; font-weight: bold;")
        self.btn_save.clicked.connect(self._save_inquiry)

        self.btn_save_continue = QPushButton("ذخیره و ادامه")
        self.btn_save_continue.setStyleSheet("background: white; color: #1D4ED8; border: 1px solid #1D4ED8; padding: 7px 18px; border-radius: 6px; font-weight: bold;")

        self.btn_cancel = QPushButton("انصراف")
        self.btn_cancel.setStyleSheet("background: white; color: #EF4444; border: 1px solid #EF4444; padding: 7px 18px; border-radius: 6px; font-weight: bold;")
        self.btn_cancel.clicked.connect(self._reset_form)

        h_layout.addWidget(self.btn_save)
        h_layout.addWidget(self.btn_save_continue)
        h_layout.addWidget(self.btn_cancel)
        h_layout.addStretch()

        self.txt_case_number = QLineEdit()
        self.txt_case_number.setReadOnly(True)
        self.txt_case_number.setStyleSheet("font-weight: bold; color: #1D4ED8; background-color: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 6px; padding: 6px 15px; font-size: 14px;")
        h_layout.addWidget(QLabel("شماره پرونده:"))
        h_layout.addWidget(self.txt_case_number)

        c_layout.addWidget(header_card)

        # ---------------- 2. Basic Information ----------------
        grid_card1 = QFrame()
        grid_card1.setStyleSheet("background: #FFFFFF; border-radius: 8px; border: 1px solid #E2E8F0; padding: 10px;")
        grid1 = QGridLayout(grid_card1)
        grid1.setHorizontalSpacing(15)
        grid1.setVerticalSpacing(10)

        # Row 0
        self.cmb_manager = self._create_combobox()
        self.cmb_manager.addItems(["رضا صادقی", "علی محمدی", "سارا حسینی"])
        self.txt_inquiry_no = QLineEdit()
        self.txt_inquiry_no.setStyleSheet(LINE_EDIT_STYLE)
        self.txt_inquiry_no.setPlaceholderText("INQ-1404-0128")

        self.txt_created_date = QLineEdit(datetime.now().strftime("%Y/%m/%d"))
        self.txt_created_date.setReadOnly(True)
        self.txt_created_date.setStyleSheet(LINE_EDIT_STYLE)

        self.cmb_customer = self._create_combobox()
        self.cmb_customer.currentIndexChanged.connect(self._on_customer_changed)

        self.txt_customer_code = QLineEdit()
        self.txt_customer_code.setReadOnly(True)
        self.txt_customer_code.setStyleSheet(LINE_EDIT_STYLE)

        grid1.addWidget(QLabel("مسئول پرونده *"), 0, 0)
        grid1.addWidget(self.cmb_manager, 0, 1)
        grid1.addWidget(QLabel("شماره استعلام"), 0, 2)
        grid1.addWidget(self.txt_inquiry_no, 0, 3)
        grid1.addWidget(QLabel("تاریخ ایجاد"), 0, 4)
        grid1.addWidget(self.txt_created_date, 0, 5)
        grid1.addWidget(QLabel("نام صاحب کالا / مشتری *"), 0, 6)
        grid1.addWidget(self.cmb_customer, 0, 7)
        grid1.addWidget(QLabel("کد مشتری *"), 0, 8)
        grid1.addWidget(self.txt_customer_code, 0, 9)

        # Row 1
        self.cmb_status = self._create_combobox()
        self.cmb_status.addItems(["فعال", "پیش‌نویس", "تعلیق", "بسته‌شده"])

        self.cmb_incoterms = self._create_combobox()
        self.cmb_incoterms.addItems(["FOB", "CIF", "EXW", "DAP", "FCA", "CFR", "DDP"])

        self.cmb_shipping_type = self._create_combobox()
        self.cmb_shipping_type.addItems(["FCL", "LCL", "Bulk", "Break Bulk"])

        self.cmb_transport_mode = self._create_combobox()
        self.cmb_transport_mode.addItems(["دریایی", "هوایی", "جاده‌ای", "ریلی", "چندوجهی"])

        self.cmb_operation_type = self._create_combobox()
        self.cmb_operation_type.addItems(["واردات", "صادرات", "ترانزیت داخلی", "ترانزیت خارجی"])

        grid1.addWidget(QLabel("وضعیت پرونده *"), 1, 0)
        grid1.addWidget(self.cmb_status, 1, 1)
        grid1.addWidget(QLabel("اینکوترمز *"), 1, 2)
        grid1.addWidget(self.cmb_incoterms, 1, 3)
        grid1.addWidget(QLabel("رویه حمل *"), 1, 4)
        grid1.addWidget(self.cmb_shipping_type, 1, 5)
        grid1.addWidget(QLabel("نوع حمل *"), 1, 6)
        grid1.addWidget(self.cmb_transport_mode, 1, 7)
        grid1.addWidget(QLabel("نوع عملیات *"), 1, 8)
        grid1.addWidget(self.cmb_operation_type, 1, 9)

        c_layout.addWidget(grid_card1)

        # ---------------- 3. Cargo Information ----------------
        grid_card2 = QFrame()
        grid_card2.setStyleSheet("background: #FFFFFF; border-radius: 8px; border: 1px solid #E2E8F0; padding: 10px;")
        grid2 = QGridLayout(grid_card2)
        grid2.setHorizontalSpacing(15)
        grid2.setVerticalSpacing(10)

        lbl_c_title = QLabel("اطلاعات کالا")
        lbl_c_title.setStyleSheet("font-weight: bold; font-size: 14px; color: #334155;")
        grid2.addWidget(lbl_c_title, 0, 0, 1, 8)

        self.txt_goods_desc = QLineEdit()
        self.txt_goods_desc.setStyleSheet(LINE_EDIT_STYLE)
        self.txt_goods_desc_en = QLineEdit()
        self.txt_goods_desc_en.setStyleSheet(LINE_EDIT_STYLE)
        self.txt_hs_code = QLineEdit()
        self.txt_hs_code.setStyleSheet(LINE_EDIT_STYLE)
        self.cmb_unit = self._create_combobox()

        grid2.addWidget(QLabel("شرح کالا (تجاری) *"), 1, 0)
        grid2.addWidget(self.txt_goods_desc, 1, 1)
        grid2.addWidget(QLabel("نام انگلیسی"), 1, 2)
        grid2.addWidget(self.txt_goods_desc_en, 1, 3)
        grid2.addWidget(QLabel("کد کالا (HS Code) *"), 1, 4)
        grid2.addWidget(self.txt_hs_code, 1, 5)
        grid2.addWidget(QLabel("واحد اندازه‌گیری *"), 1, 6)
        grid2.addWidget(self.cmb_unit, 1, 7)

        self.txt_gross_weight = QLineEdit("0.00")
        self.txt_gross_weight.setStyleSheet(LINE_EDIT_STYLE)
        self.txt_cbm_summary = QLineEdit("0.000")
        self.txt_cbm_summary.setReadOnly(True)
        self.txt_cbm_summary.setStyleSheet(LINE_EDIT_STYLE)
        self.txt_vol_weight = QLineEdit("0.00")
        self.txt_vol_weight.setReadOnly(True)
        self.txt_vol_weight.setStyleSheet(LINE_EDIT_STYLE)

        self.cmb_package_type = self._create_combobox()
        self.cmb_package_type.addItems(["پالت", "کارتن", "بشکه", "کانتینر", "کیسه", "بسته"])

        grid2.addWidget(QLabel("وزن ناخالص (Net/Gross)"), 2, 0)
        grid2.addWidget(self.txt_gross_weight, 2, 1)
        grid2.addWidget(QLabel("حجم تقریبی (CBM)"), 2, 2)
        grid2.addWidget(self.txt_cbm_summary, 2, 3)
        grid2.addWidget(QLabel("وزن حجمی"), 2, 4)
        grid2.addWidget(self.txt_vol_weight, 2, 5)
        grid2.addWidget(QLabel("نوع بسته‌بندی"), 2, 6)
        grid2.addWidget(self.cmb_package_type, 2, 7)

        # Buttons for Calculation
        btn_box = QHBoxLayout()
        self.btn_calc_cbm = QPushButton("محاسبه CBM کالا")
        self.btn_calc_cbm.setStyleSheet("background: #0284C7; color: white; padding: 6px 14px; border-radius: 6px;")
        self.btn_calc_cbm.clicked.connect(self._recalculate_all)

        self.btn_calc_vol = QPushButton("محاسبه وزن حجمی (هوایی)")
        self.btn_calc_vol.setStyleSheet("background: #0D9488; color: white; padding: 6px 14px; border-radius: 6px;")
        self.btn_calc_vol.clicked.connect(self._recalculate_all)

        btn_box.addWidget(self.btn_calc_cbm)
        btn_box.addWidget(self.btn_calc_vol)
        btn_box.addStretch()
        grid2.addLayout(btn_box, 3, 0, 1, 8)

        c_layout.addWidget(grid_card2)

        # ---------------- 4. Dimensions & Calculations Table ----------------
        tbl_card = QFrame()
        tbl_card.setStyleSheet("background: #FFFFFF; border-radius: 8px; border: 1px solid #E2E8F0; padding: 10px;")
        tbl_layout = QVBoxLayout(tbl_card)

        tbl_top_bar = QHBoxLayout()
        lbl_tbl_title = QLabel("ابعاد و محاسبات بار")
        lbl_tbl_title.setStyleSheet("font-weight: bold; font-size: 14px; color: #334155;")
        tbl_top_bar.addWidget(lbl_tbl_title)
        tbl_top_bar.addStretch()

        self.btn_add_row = QPushButton("+ افزودن ردیف")
        self.btn_add_row.setStyleSheet("background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; padding: 5px 12px; border-radius: 6px; font-weight: bold;")
        self.btn_add_row.clicked.connect(self._add_dimension_row)

        self.btn_del_row = QPushButton("حذف انتخاب شده")
        self.btn_del_row.setStyleSheet("background: #FEF2F2; color: #DC2626; border: 1px solid #FECACA; padding: 5px 12px; border-radius: 6px;")
        self.btn_del_row.clicked.connect(self._remove_selected_row)

        tbl_top_bar.addWidget(self.btn_add_row)
        tbl_top_bar.addWidget(self.btn_del_row)
        tbl_layout.addLayout(tbl_top_bar)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "نوع بسته‌بندی", "تعداد (واحد)", "طول (cm)", "عرض (cm)", "ارتفاع (cm)", "وزن واحد (kg)", "CBM کل", "وزن حجمی (kg)"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.cellChanged.connect(self._on_table_cell_changed)
        tbl_layout.addWidget(self.table)

        c_layout.addWidget(tbl_card)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        # Add initial sample row
        self._add_dimension_row(count=10, l=120, w=80, h=100, unit_w=50)

    def _create_combobox(self):
        cb = QComboBox()
        cb.setView(QListView())
        cb.setStyleSheet(COMBO_STYLE)
        return cb

    def _generate_case_number(self):
        try:
            session_mgr = get_session_manager()
            with session_mgr.session_scope() as session:
                cnt = session.execute(text("SELECT count(*) FROM inquiry_cases")).scalar() or 0
                now_str = datetime.now().strftime("%y%m")
                self.txt_case_number.setText(f"SF-{now_str}-{cnt + 1:04d}")
        except Exception:
            self.txt_case_number.setText(f"SF-1404-{datetime.now().strftime('%S%f')[:4]}")

    def _load_masterdata(self):
        """بارگذاری داده‌های واقعی از جداول پایگاه‌داده"""
        try:
            session_mgr = get_session_manager()
            with session_mgr.session_scope() as session:
                # بارگذاری واحدها
                try:
                    units = session.execute(text("SELECT code, name_fa FROM masterdata.md_units WHERE is_active = true")).fetchall()
                except Exception:
                    units = session.execute(text("SELECT code, name FROM md_units")).fetchall()
                
                self.cmb_unit.clear()
                for u in units:
                    self.cmb_unit.addItem(f"{u[1]} ({u[0]})", u[0])
                if not units:
                    self.cmb_unit.addItems(["کیلوگرم (KG)", "تن (TON)", "کارتن (CTN)", "پالت (PLT)"])

                # بارگذاری مشتریان از طرف‌های تجاری یا جداول مربوطه
                try:
                    custs = session.execute(text("SELECT code, name FROM masterdata.md_companies LIMIT 50")).fetchall()
                except Exception:
                    custs = []

                self.cmb_customer.clear()
                if custs:
                    for c in custs:
                        self.cmb_customer.addItem(str(c[1]), str(c[0]))
                else:
                    self.cmb_customer.addItem("شرکت پتروشیمی خلیج فارس", "CUS-1001")
                    self.cmb_customer.addItem("شرکت بین‌المللی هوندا پارت", "CUS-1002")
                    self.cmb_customer.addItem("فولاد مبارکه اصفهان", "CUS-1003")
                    self.cmb_customer.addItem("صنایع غذایی میهن", "CUS-1004")
        except Exception as e:
            print(f"MasterData Load Fallback: {e}")
            self.cmb_unit.addItems(["کیلوگرم (KG)", "تن (TON)", "کارتن (CTN)"])
            self.cmb_customer.addItem("مشتری نمونه ۱", "CUS-001")

        self._on_customer_changed(0)

    def _on_customer_changed(self, index):
        code = self.cmb_customer.currentData()
        if not code and self.cmb_customer.count() > 0:
            code = "CUS-000245"
        self.txt_customer_code.setText(str(code) if code else "")

    def _add_dimension_row(self, count=1, l=0, w=0, h=0, unit_w=0):
        row = self.table.rowCount()
        self.table.blockSignals(True)
        self.table.insertRow(row)

        pkg_cmb = self._create_combobox()
        pkg_cmb.addItems(["کارتن", "پالت", "بشکه", "جعبه"])
        self.table.setCellWidget(row, 0, pkg_cmb)

        self.table.setItem(row, 1, QTableWidgetItem(str(count)))
        self.table.setItem(row, 2, QTableWidgetItem(str(l)))
        self.table.setItem(row, 3, QTableWidgetItem(str(w)))
        self.table.setItem(row, 4, QTableWidgetItem(str(h)))
        self.table.setItem(row, 5, QTableWidgetItem(str(unit_w)))

        item_cbm = QTableWidgetItem("0.000")
        item_cbm.setFlags(item_cbm.flags() ^ Qt.ItemIsEditable)
        self.table.setItem(row, 6, item_cbm)

        item_vol = QTableWidgetItem("0.00")
        item_vol.setFlags(item_vol.flags() ^ Qt.ItemIsEditable)
        self.table.setItem(row, 7, item_vol)

        self.table.blockSignals(False)
        self._recalculate_row(row)

    def _remove_selected_row(self):
        curr_row = self.table.currentRow()
        if curr_row >= 0:
            self.table.removeRow(curr_row)
            self._recalculate_all()
        else:
            QMessageBox.information(self, "راهنما", "لطفاً ابتدا ردیف مورد نظر را برای حذف انتخاب نمایید.")

    def _on_table_cell_changed(self, row, col):
        if col in (1, 2, 3, 4, 5):
            self._recalculate_row(row)
            self._recalculate_all()

    def _recalculate_row(self, row):
        try:
            qty = Decimal(self.table.item(row, 1).text() or "0")
            length = Decimal(self.table.item(row, 2).text() or "0")
            width = Decimal(self.table.item(row, 3).text() or "0")
            height = Decimal(self.table.item(row, 4).text() or "0")

            # CBM = (L * W * H / 1,000,000) * Qty
            cbm = (length * width * height / Decimal(1000000)) * qty
            # Air Volumetric Weight = (L * W * H / 6,000) * Qty
            vol_wt = (length * width * height / Decimal(6000)) * qty

            self.table.blockSignals(True)
            self.table.item(row, 6).setText(f"{cbm:.3f}")
            self.table.item(row, 7).setText(f"{vol_wt:.2f}")
            self.table.blockSignals(False)
        except Exception:
            pass

    def _recalculate_all(self):
        total_cbm = Decimal("0.000")
        total_vol_wt = Decimal("0.00")
        total_gross_wt = Decimal("0.00")

        for r in range(self.table.rowCount()):
            self._recalculate_row(r)
            try:
                total_cbm += Decimal(self.table.item(r, 6).text() or "0")
                total_vol_wt += Decimal(self.table.item(r, 7).text() or "0")
                qty = Decimal(self.table.item(r, 1).text() or "0")
                u_wt = Decimal(self.table.item(r, 5).text() or "0")
                total_gross_wt += qty * u_wt
            except Exception:
                continue

        self.txt_cbm_summary.setText(f"{total_cbm:.3f}")
        self.txt_vol_weight.setText(f"{total_vol_wt:.2f}")
        if total_gross_wt > 0:
            self.txt_gross_weight.setText(f"{total_gross_wt:.2f}")

    def _reset_form(self):
        self._generate_case_number()
        self.txt_goods_desc.clear()
        self.txt_goods_desc_en.clear()
        self.txt_hs_code.clear()
        self.txt_inquiry_no.clear()
        self.table.setRowCount(0)
        self._add_dimension_row(1, 100, 100, 100, 20)
        self._recalculate_all()

    def _save_inquiry(self):
        if not self.txt_goods_desc.text().strip():
            QMessageBox.warning(self, "خطای اعتبارسنجی", "لطفاً شرح کالا را تکمیل فرمایید.")
            return

        payload = {
            "case_number": self.txt_case_number.text(),
            "customer_name": self.cmb_customer.currentText(),
            "customer_code": self.txt_customer_code.text(),
            "inquiry_no": self.txt_inquiry_no.text(),
            "transport_mode": self.cmb_transport_mode.currentText(),
            "incoterms": self.cmb_incoterms.currentText(),
            "goods_desc": self.txt_goods_desc.text(),
            "total_cbm": self.txt_cbm_summary.text(),
            "gross_weight": self.txt_gross_weight.text(),
            "volumetric_weight": self.txt_vol_weight.text(),
        }

        try:
            session_mgr = get_session_manager()
            with session_mgr.session_scope() as session:
                session.execute(
                    text("""
                        INSERT INTO inquiry_cases 
                        (case_number, customer_name, transport_mode, incoterms, status, cargo_description, total_cbm, gross_weight)
                        VALUES (:case_no, :cust, :mode, :inco, :st, :cargo, :cbm, :gw)
                    """),
                    {
                        "case_no": payload["case_number"],
                        "cust": payload["customer_name"],
                        "mode": payload["transport_mode"],
                        "inco": payload["incoterms"],
                        "st": self.cmb_status.currentText(),
                        "cargo": payload["goods_desc"],
                        "cbm": Decimal(payload["total_cbm"]),
                        "gw": Decimal(payload["gross_weight"]) if payload["gross_weight"] else Decimal("0")
                    }
                )

            QMessageBox.information(self, "موفقیت", f"پرونده با شماره {payload['case_number']} با موفقیت در پایگاه‌داده ثبت شد.")
            self.inquiry_saved.emit(payload)
            self._reset_form()
        except Exception as ex:
            QMessageBox.critical(self, "خطا در ثبت پایگاه داده", f"ثبت پرونده با خطا مواجه شد:\n{str(ex)}")
