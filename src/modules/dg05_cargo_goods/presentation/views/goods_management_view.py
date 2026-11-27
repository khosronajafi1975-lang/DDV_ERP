"""
DDV_ERP - Goods Management View & Form (DG05)
Path: src/modules/dg05_cargo_goods/presentation/views/goods_management_view.py
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QDialog, QMessageBox, QCheckBox,
    QDoubleSpinBox, QTextEdit
)

from src.presentation.styles.theme import resolve_ui_font, theme


def build_form_style() -> str:
    """استایل فرم از توکن‌های طراحی. هیچ رنگ یا اندازه‌ای اینجا ثابت نیست."""
    p = theme.palette
    s = theme.spacing
    r = theme.radius
    typo = theme.typography
    family = resolve_ui_font(typo.body_large).family()
    return f"""
QWidget {{
    font-family: '{family}';
    font-size: {typo.body_large}px;
    color: {p.text_primary};
    background-color: {p.app_background};
}}
QFrame#card {{
    background-color: {p.surface};
    border: 1px solid {p.border};
    border-radius: {r.md}px;
    padding: {s.md}px;
}}
QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit {{
    background-color: {p.surface};
    border: 1px solid {p.slate_300};
    border-radius: {r.sm}px;
    padding: {s.xs}px {s.sm}px;
    min-height: {s.xl}px;
}}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {{
    border: 1px solid {p.blue_600};
    background-color: {p.sky_50};
}}
QPushButton {{
    background-color: {p.slate_100};
    color: {p.slate_700};
    border: 1px solid {p.slate_300};
    border-radius: {r.sm}px;
    padding: {s.sm}px {s.lg}px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {p.slate_200};
}}
QPushButton#primaryBtn {{
    background-color: {p.blue_600};
    color: {p.text_inverse};
    border: none;
}}
QPushButton#primaryBtn:hover {{
    background-color: {p.blue_700};
}}
QPushButton#dangerBtn {{
    background-color: {p.red_600};
    color: {p.text_inverse};
    border: none;
}}
QPushButton#dangerBtn:hover {{
    background-color: {p.red_700};
}}
QTableWidget {{
    background-color: {p.surface};
    border: 1px solid {p.border};
    border-radius: {r.md}px;
    gridline-color: {p.slate_100};
    selection-background-color: {p.sky_100};
    selection-color: {p.text_primary};
}}
QHeaderView::section {{
    background-color: {p.slate_100};
    color: {p.slate_600};
    padding: {s.sm}px;
    border: 1px solid {p.border};
    font-weight: bold;
}}
"""


class GoodsEditDialog(QDialog):
    """دیالوگ ثبت و ویرایش کالا"""
    def __init__(self, parent=None, goods_data=None):
        super().__init__(parent)
        self.goods_data = goods_data or {}
        self.setWindowTitle("ثبت کالا جدید" if not goods_data else "ویرایش اطلاعات کالا")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(600, 520)
        self.setStyleSheet(build_form_style())
        self._init_ui()
        if goods_data:
            self._fill_data()

    def _init_ui(self):
        s = theme.spacing
        layout = QVBoxLayout(self)
        layout.setContentsMargins(s.xl, s.xl, s.xl, s.xl)
        layout.setSpacing(s.lg)

        card = QFrame()
        card.setObjectName("card")
        form_layout = QGridLayout(card)
        form_layout.setSpacing(s.md)

        # ردیف ۱: کد کالا و نام کالا
        form_layout.addWidget(QLabel("کد کالا (*):"), 0, 0)
        self.txt_code = QLineEdit()
        form_layout.addWidget(self.txt_code, 0, 1)

        form_layout.addWidget(QLabel("نام کالا (*):"), 0, 2)
        self.txt_name = QLineEdit()
        form_layout.addWidget(self.txt_name, 0, 3)

        # ردیف ۲: کد تعرفه (HS Code) و دسته‌بندی
        form_layout.addWidget(QLabel("کد تعرفه (HS):"), 1, 0)
        self.txt_hs = QLineEdit()
        form_layout.addWidget(self.txt_hs, 1, 1)

        form_layout.addWidget(QLabel("دسته‌بندی:"), 1, 2)
        self.cmb_category = QComboBox()
        self.cmb_category.addItems(["مواد اولیه", "محصول نهایی", "قطعات یدکی", "کالای مصرفی", "مواد شیمیایی", "سایر"])
        form_layout.addWidget(self.cmb_category, 1, 3)

        # ردیف ۳: نوع بسته‌بندی و واحد سنجش
        form_layout.addWidget(QLabel("نوع بسته‌بندی:"), 2, 0)
        self.cmb_packaging = QComboBox()
        self.cmb_packaging.addItems(["پالت", "کارتن", "بشکه", "کیسه", "کانتینر", "فله"])
        form_layout.addWidget(self.cmb_packaging, 2, 1)

        form_layout.addWidget(QLabel("واحد سنجش:"), 2, 2)
        self.cmb_unit = QComboBox()
        self.cmb_unit.addItems(["کیلوگرم", "تن", "تعداد", "لیتر", "متر مکعب"])
        form_layout.addWidget(self.cmb_unit, 2, 3)

        # ردیف ۴: وزن واحد (kg) و حجم (CBM)
        form_layout.addWidget(QLabel("وزن واحد (kg):"), 3, 0)
        self.spn_weight = QDoubleSpinBox()
        self.spn_weight.setRange(0.0, 999999.0)
        self.spn_weight.setDecimals(2)
        form_layout.addWidget(self.spn_weight, 3, 1)

        form_layout.addWidget(QLabel("حجم (CBM):"), 3, 2)
        self.spn_volume = QDoubleSpinBox()
        self.spn_volume.setRange(0.0, 99999.0)
        self.spn_volume.setDecimals(3)
        form_layout.addWidget(self.spn_volume, 3, 3)

        # ردیف ۵: شرایط دمایی و وضعیت
        form_layout.addWidget(QLabel("شرایط نگهداری:"), 4, 0)
        self.cmb_temp = QComboBox()
        self.cmb_temp.addItems(["معمولی", "یخچالی (۲ تا ۸ درجه)", "منجمد (زیر صفر)", "خشک و خنک"])
        form_layout.addWidget(self.cmb_temp, 4, 1)

        form_layout.addWidget(QLabel("وضعیت:"), 4, 2)
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["فعال", "غیرفعال", "در انتظار تایید"])
        form_layout.addWidget(self.cmb_status, 4, 3)

        # ردیف ۶: کالای خطرناک (DG)
        self.chk_dg = QCheckBox("کالای خطرناک (Dangerous Goods)")
        form_layout.addWidget(self.chk_dg, 5, 0, 1, 2)

        form_layout.addWidget(QLabel("کلاس خطر:"), 5, 2)
        self.txt_dg_class = QLineEdit()
        self.txt_dg_class.setPlaceholderText("مثلاً Class 3 یا UN 1203")
        form_layout.addWidget(self.txt_dg_class, 5, 3)

        # ردیف ۷: توضیحات
        form_layout.addWidget(QLabel("توضیحات:"), 6, 0)
        self.txt_desc = QTextEdit()
        self.txt_desc.setMaximumHeight(70)
        form_layout.addWidget(self.txt_desc, 6, 1, 1, 3)

        layout.addWidget(card)

        # دکمه‌های تایید و انصراف
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.btn_save = QPushButton("ذخیره اطلاعات")
        self.btn_save.setObjectName("primaryBtn")
        self.btn_save.clicked.connect(self._validate_and_save)

        self.btn_cancel = QPushButton("انصراف")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

    def _fill_data(self):
        self.txt_code.setText(self.goods_data.get("goods_code", ""))
        self.txt_code.setEnabled(False)  # کد در حالت ویرایش قفل است
        self.txt_name.setText(self.goods_data.get("goods_name", ""))
        self.txt_hs.setText(self.goods_data.get("hs_code", ""))
        self.cmb_category.setCurrentText(self.goods_data.get("goods_category", "مواد اولیه"))
        self.cmb_packaging.setCurrentText(self.goods_data.get("packaging_type", "پالت"))
        self.cmb_unit.setCurrentText(self.goods_data.get("unit_of_measure", "کیلوگرم"))
        self.spn_weight.setValue(float(self.goods_data.get("unit_weight", 0.0)))
        self.spn_volume.setValue(float(self.goods_data.get("volume_cbm", 0.0)))
        self.cmb_temp.setCurrentText(self.goods_data.get("temperature_control", "معمولی"))
        self.cmb_status.setCurrentText(self.goods_data.get("status", "فعال"))
        self.chk_dg.setChecked(self.goods_data.get("is_hazardous") in [True, "بله"])
        self.txt_dg_class.setText(self.goods_data.get("hazard_class", ""))
        self.txt_desc.setPlainText(self.goods_data.get("description", ""))

    def _validate_and_save(self):
        code = self.txt_code.text().strip()
        name = self.txt_name.text().strip()
        if not code or not name:
            QMessageBox.warning(self, "خطای اعتبارسنجی", "لطفاً کد کالا و نام کالا را وارد نمایید.")
            return

        self.result_data = {
            "goods_code": code,
            "goods_name": name,
            "hs_code": self.txt_hs.text().strip(),
            "goods_category": self.cmb_category.currentText(),
            "packaging_type": self.cmb_packaging.currentText(),
            "unit_of_measure": self.cmb_unit.currentText(),
            "unit_weight": self.spn_weight.value(),
            "volume_cbm": self.spn_volume.value(),
            "temperature_control": self.cmb_temp.currentText(),
            "status": self.cmb_status.currentText(),
            "is_hazardous": self.chk_dg.isChecked(),
            "hazard_class": self.txt_dg_class.text().strip() if self.chk_dg.isChecked() else "",
            "description": self.txt_desc.toPlainText().strip()
        }
        self.accept()

    def get_data(self):
        return getattr(self, "result_data", {})


class GoodsManagementView(QWidget):
    """ویوی اصلی مدیریت و لیست کالاها (DG05) - متصل به دیتابیس بدون داده فرضی"""
    data_changed = Signal(str, dict)

    COLUMNS = [
        "ردیف", "کد کالا", "نام کالا", "کد تعرفه (HS)", "دسته‌بندی",
        "نوع بسته‌بندی", "واحد", "وزن واحد", "حجم (CBM)", "کالای خطرناک", "وضعیت", "توضیحات"
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dataset = []  # فقط با داده‌های دیتابیس پر می‌شود؛ در ابتدا خالی است
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet(build_form_style())
        self._init_ui()
        self._load_from_database()

    def _init_ui(self):
        s = theme.spacing
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(s.lg, s.lg, s.lg, s.lg)
        main_layout.setSpacing(s.md)

        # ۱. پنل فیلتر و جستجو
        filter_card = QFrame()
        filter_card.setObjectName("card")
        f_layout = QGridLayout(filter_card)
        f_layout.setSpacing(s.md)

        f_layout.addWidget(QLabel("جستجوی نام/کد:"), 0, 0)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("نام یا کد کالا را وارد کنید...")
        self.search_input.returnPressed.connect(self._apply_filter)
        f_layout.addWidget(self.search_input, 0, 1)

        f_layout.addWidget(QLabel("دسته‌بندی:"), 0, 2)
        self.filter_category = QComboBox()
        self.filter_category.addItems(["همه موارد", "مواد اولیه", "محصول نهایی", "قطعات یدکی", "کالای مصرفی", "مواد شیمیایی", "سایر"])
        f_layout.addWidget(self.filter_category, 0, 3)

        f_layout.addWidget(QLabel("وضعیت:"), 0, 4)
        self.filter_status = QComboBox()
        self.filter_status.addItems(["همه", "فعال", "غیرفعال", "در انتظار تایید"])
        f_layout.addWidget(self.filter_status, 0, 5)

        btn_search = QPushButton("اعمال فیلتر")
        btn_search.setObjectName("primaryBtn")
        btn_search.clicked.connect(self._apply_filter)
        f_layout.addWidget(btn_search, 0, 6)

        btn_reset = QPushButton("پاک‌کردن")
        btn_reset.clicked.connect(self._reset_filter)
        f_layout.addWidget(btn_reset, 0, 7)

        main_layout.addWidget(filter_card)

        # ۲. نوار ابزار عملیات (Toolbar)
        action_layout = QHBoxLayout()
        action_layout.setSpacing(s.sm)

        self.btn_new = QPushButton("＋ ثبت کالا جدید")
        self.btn_new.setObjectName("primaryBtn")
        self.btn_new.clicked.connect(self._open_new_dialog)
        action_layout.addWidget(self.btn_new)

        self.btn_edit = QPushButton("ویرایش کالا")
        self.btn_edit.clicked.connect(self._open_edit_dialog)
        action_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("حذف کالا")
        self.btn_delete.setObjectName("dangerBtn")
        self.btn_delete.clicked.connect(self._delete_selected)
        action_layout.addWidget(self.btn_delete)

        action_layout.addStretch()

        self.btn_excel = QPushButton("خروجی اکسل")
        action_layout.addWidget(self.btn_excel)

        self.btn_print = QPushButton("چاپ گزارش")
        action_layout.addWidget(self.btn_print)

        self.btn_refresh = QPushButton("تازه‌سازی")
        self.btn_refresh.clicked.connect(self._refresh_table)
        action_layout.addWidget(self.btn_refresh)

        main_layout.addLayout(action_layout)

        # ۳. جدول اصلی کالاها
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        main_layout.addWidget(self.table)

        # ۴. نوار وضعیت و صفحه‌بندی
        footer_layout = QHBoxLayout()
        self.lbl_record_count = QLabel("تعداد کل رکوردها: ۰")
        footer_layout.addWidget(self.lbl_record_count)
        footer_layout.addStretch()

        self.btn_prev = QPushButton("قبلی")
        self.lbl_page = QLabel("صفحه ۱ از ۱")
        self.btn_next = QPushButton("بعدی")
        footer_layout.addWidget(self.btn_prev)
        footer_layout.addWidget(self.lbl_page)
        footer_layout.addWidget(self.btn_next)

        main_layout.addLayout(footer_layout)

    def _load_from_database(self):
        """فراخوانی رکوردها از پایگاه داده (اگر دیتابیس خالی باشد، لیست کاملاً خالی می‌ماند)"""
        self.dataset = []
        try:
            from src.infrastructure.database.session import session_scope
            from src.infrastructure.database.models.cargo_goods import CargoGoods

            with session_scope() as session:
                records = session.query(CargoGoods).all()
                for rec in records:
                    self.dataset.append({
                        "id": getattr(rec, "id", None),
                        "goods_code": getattr(rec, "goods_code", "") or "",
                        "goods_name": getattr(rec, "goods_name", "") or "",
                        "hs_code": getattr(rec, "hs_code", "") or "-",
                        "goods_category": getattr(rec, "goods_category", getattr(rec, "category", "-")) or "-",
                        "packaging_type": getattr(rec, "packaging_type", "-") or "-",
                        "unit_of_measure": getattr(rec, "unit_of_measure", getattr(rec, "unit", "-")) or "-",
                        "unit_weight": getattr(rec, "unit_weight", 0.0) or 0.0,
                        "volume_cbm": getattr(rec, "volume_cbm", getattr(rec, "unit_volume", 0.0)) or 0.0,
                        "is_hazardous": "بله" if getattr(rec, "is_hazardous", getattr(rec, "is_dg", False)) else "خیر",
                        "hazard_class": getattr(rec, "hazard_class", "") or "",
                        "status": getattr(rec, "status", "فعال") or "فعال",
                        "description": getattr(rec, "description", "") or ""
                    })
        except Exception as ex:
            # در صورت عدم ایجاد هنوز جدول، لیست دست‌نخورده و خالی می‌ماند
            print(f"[GoodsManagementView] DB Notice: {ex}")

        self._populate_table(self.dataset)

    def _populate_table(self, data_list):
        self.table.setRowCount(len(data_list))
        for row_idx, item in enumerate(data_list):
            row_vals = [
                str(row_idx + 1),
                item.get("goods_code", ""),
                item.get("goods_name", ""),
                item.get("hs_code", "-"),
                item.get("goods_category", "-"),
                item.get("packaging_type", "-"),
                item.get("unit_of_measure", "-"),
                str(item.get("unit_weight", 0.0)),
                str(item.get("volume_cbm", 0.0)),
                item.get("is_hazardous", "خیر"),
                item.get("status", "فعال"),
                item.get("description", "")
            ]
            for col_idx, val in enumerate(row_vals):
                table_item = QTableWidgetItem(str(val))
                table_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_idx, col_idx, table_item)

        self.lbl_record_count.setText(f"تعداد کل رکوردها: {len(data_list)}")

    def _open_new_dialog(self):
        dlg = GoodsEditDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            new_item = dlg.get_data()
            saved_to_db = False

            try:
                from src.infrastructure.database.session import session_scope
                from src.infrastructure.database.models.cargo_goods import CargoGoods

                with session_scope() as session:
                    record = CargoGoods(
                        goods_code=new_item["goods_code"],
                        goods_name=new_item["goods_name"],
                        hs_code=new_item["hs_code"],
                        goods_category=new_item["goods_category"],
                        packaging_type=new_item["packaging_type"],
                        unit_of_measure=new_item["unit_of_measure"],
                        unit_weight=new_item["unit_weight"],
                        volume_cbm=new_item["volume_cbm"],
                        temperature_control=new_item["temperature_control"],
                        status=new_item["status"],
                        is_hazardous=new_item["is_hazardous"],
                        hazard_class=new_item["hazard_class"],
                        description=new_item["description"]
                    )
                    session.add(record)
                    saved_to_db = True
            except Exception as ex:
                print(f"[GoodsManagementView] DB Save Error: {ex}")

            if saved_to_db:
                self._load_from_database()
            else:
                # پشتیبانی در حافظه موقت در صورت عدم اتصال لحظه‌ای دیتابیس
                new_item["is_hazardous"] = "بله" if new_item["is_hazardous"] else "خیر"
                self.dataset.append(new_item)
                self._populate_table(self.dataset)

            self.data_changed.emit("create", new_item)
            QMessageBox.information(self, "موفق", "کالای جدید با موفقیت ثبت شد.")

    def _open_edit_dialog(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "انتخاب سطر", "لطفاً ابتدا یک کالا را از جدول انتخاب نمایید.")
            return

        item_data = self.dataset[selected_row]
        dlg = GoodsEditDialog(self, goods_data=item_data)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            updated_data = dlg.get_data()

            try:
                from src.infrastructure.database.session import session_scope
                from src.infrastructure.database.models.cargo_goods import CargoGoods

                with session_scope() as session:
                    record = session.query(CargoGoods).filter_by(goods_code=updated_data["goods_code"]).first()
                    if record:
                        record.goods_name = updated_data["goods_name"]
                        record.hs_code = updated_data["hs_code"]
                        record.goods_category = updated_data["goods_category"]
                        record.packaging_type = updated_data["packaging_type"]
                        record.unit_of_measure = updated_data["unit_of_measure"]
                        record.unit_weight = updated_data["unit_weight"]
                        record.volume_cbm = updated_data["volume_cbm"]
                        record.temperature_control = updated_data["temperature_control"]
                        record.status = updated_data["status"]
                        record.is_hazardous = updated_data["is_hazardous"]
                        record.hazard_class = updated_data["hazard_class"]
                        record.description = updated_data["description"]
            except Exception as ex:
                print(f"[GoodsManagementView] DB Update Error: {ex}")

            self._load_from_database()
            self.data_changed.emit("update", updated_data)
            QMessageBox.information(self, "موفق", "تغییرات کالا با موفقیت ذخیره شد.")

    def _delete_selected(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "انتخاب سطر", "لطفاً ابتدا یک کالا را از جدول انتخاب نمایید.")
            return

        code = self.table.item(selected_row, 1).text()
        name = self.table.item(selected_row, 2).text()

        confirm = QMessageBox.question(
            self, "تایید حذف",
            f"آیا از حذف کالای '{name}' ({code}) اطمینان دارید؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                from src.infrastructure.database.session import session_scope
                from src.infrastructure.database.models.cargo_goods import CargoGoods

                with session_scope() as session:
                    record = session.query(CargoGoods).filter_by(goods_code=code).first()
                    if record:
                        session.delete(record)
            except Exception as ex:
                print(f"[GoodsManagementView] DB Delete Error: {ex}")

            self._load_from_database()
            self.data_changed.emit("delete", {"goods_code": code, "goods_name": name})

    def _apply_filter(self):
        query = self.search_input.text().strip().lower()
        cat = self.filter_category.currentText()
        stat = self.filter_status.currentText()

        filtered = []
        for item in self.dataset:
            code_str = str(item.get("goods_code", "")).lower()
            name_str = str(item.get("goods_name", "")).lower()
            match_query = not query or (query in code_str or query in name_str)
            match_cat = (cat == "همه موارد") or (item.get("goods_category") == cat)
            match_stat = (stat == "همه") or (item.get("status") == stat)

            if match_query and match_cat and match_stat:
                filtered.append(item)

        self._populate_table(filtered)

    def _reset_filter(self):
        self.search_input.clear()
        self.filter_category.setCurrentIndex(0)
        self.filter_status.setCurrentIndex(0)
        self._load_from_database()

    def _refresh_table(self):
        self.search_input.clear()
        self.filter_category.setCurrentIndex(0)
        self.filter_status.setCurrentIndex(0)
        self._load_from_database()
