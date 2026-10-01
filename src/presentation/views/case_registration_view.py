# filename: src/presentation/views/case_registration_view.py
"""
DDVala ERP - DG-08 Case Registration View (ثبت پرونده حمل جدید)
Pixel-perfect implementation matching Industrial Prototype.
"""

from __future__ import annotations
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor, QCursor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QLineEdit, QComboBox, QPushButton, QCheckBox, QTableWidget, 
    QTableWidgetItem, QHeaderView, QFrame, QScrollArea, QSizePolicy
)


class CaseRegistrationView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # -------------------------------------------------------------
        # ۱. بخش محتوای اصلی و اسکرول‌خور (سمت راست / وسط)
        # -------------------------------------------------------------
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea { border: none; background-color: transparent; }
            QScrollBar:vertical {
                border: none; background: #e2e8f0; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #94a3b8; border-radius: 3px;
            }
        """)

        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: transparent;")
        self.form_layout = QVBoxLayout(content_widget)
        self.form_layout.setContentsMargins(0, 0, 8, 0)
        self.form_layout.setSpacing(14)

        # اضافه کردن تمام سکشن‌های فرم به بدنه
        self._build_top_actions_bar()
        self._build_basic_info_card()
        self._build_cargo_details_card()
        self._build_dimensions_and_services_card()
        self._build_bottom_grid_cards()
        self._build_footer_bar()

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area, 1)

        # -------------------------------------------------------------
        # ۲. ستون خلاصه پرونده (کارت عمودی سمت چپ / بالا)
        # -------------------------------------------------------------
        summary_panel = self._build_case_summary_panel()
        # main_layout.addWidget(summary_panel) - Removed side column

    # -----------------------------------------------------------------
    # ویجت‌های کمکی استایل‌دهی (UI Helpers)
    # -----------------------------------------------------------------
    def _create_card(self, title: str | None = None, icon: str = "") -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        if title:
            header_layout = QHBoxLayout()
            header_layout.setContentsMargins(0, 0, 0, 4)
            lbl = QLabel(f"{icon}  {title}" if icon else title)
            lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            lbl.setStyleSheet("color: #1e3a8a; border: none;")
            header_layout.addWidget(lbl)
            header_layout.addStretch()
            layout.addLayout(header_layout)

            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet("background-color: #f1f5f9; border: none; max-height: 1px;")
            layout.addWidget(line)

        return card, layout

    def _field_style(self) -> str:
        return """
            QLineEdit, QComboBox {
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 5px 8px;
                background-color: #ffffff;
                font-size: 11px;
                color: #1e293b;
                min-height: 20px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #3b82f6;
                background-color: #f8fafc;
            }
            QComboBox::drop-down {
                border: none;
                width: 18px;
            }
        """

    def _add_labeled_widget(self, parent_layout: QGridLayout, row: int, col: int, label_text: str, widget: QWidget, required: bool = False):
        vbox = QVBoxLayout()
        vbox.setSpacing(3)
        vbox.setContentsMargins(0, 0, 0, 0)
        
        lbl_text = f"{label_text} <span style='color:#ef4444;'>*</span>" if required else label_text
        lbl = QLabel(lbl_text)
        lbl.setFont(QFont("Segoe UI", 9))
        lbl.setStyleSheet("color: #475569; border: none;")
        
        widget.setStyleSheet(self._field_style())
        vbox.addWidget(lbl)
        vbox.addWidget(widget)
        parent_layout.addLayout(vbox, row, col)

    # -----------------------------------------------------------------
    # ۱. نوار دکمه‌های عملیاتی و مسیر ناوبری
    # -----------------------------------------------------------------
    def _build_top_actions_bar(self) -> None:
        card, layout = self._create_card()
        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)

        # دکمه‌های اقدام سمت راست
        btn_save = QPushButton("💾 ذخیره")
        btn_save.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_save.setStyleSheet("""
            QPushButton {
                background-color: #1d4ed8; color: white; font-weight: bold;
                border-radius: 6px; padding: 7px 18px; font-size: 11px; border: none;
            }
            QPushButton:hover { background-color: #1e40af; }
        """)

        btn_save_continue = QPushButton("📄 ذخیره و ادامه")
        btn_save_continue.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_save_continue.setStyleSheet("""
            QPushButton {
                background-color: #ffffff; color: #1d4ed8; font-weight: 500;
                border: 1px solid #3b82f6; border-radius: 6px; padding: 7px 14px; font-size: 11px;
            }
            QPushButton:hover { background-color: #eff6ff; }
        """)

        btn_cancel = QPushButton("✕ انصراف")
        btn_cancel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #ffffff; color: #dc2626; font-weight: 500;
                border: 1px solid #fca5a5; border-radius: 6px; padding: 7px 14px; font-size: 11px;
            }
            QPushButton:hover { background-color: #fef2f2; }
        """)

        h_layout.addWidget(btn_save)
        h_layout.addWidget(btn_save_continue)
        h_layout.addWidget(btn_cancel)
        h_layout.addStretch()

        # شناسه و مسیر صفحه در سمت چپ هدر
        path_box = QVBoxLayout()
        path_box.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title_lbl = QLabel("ثبت پرونده حمل جدید 📁")
        title_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #0f172a; border: none;")
        
        breadcrumb_lbl = QLabel("داشبورد  >  مدیریت پرونده‌ها  >  ثبت پرونده حمل جدید")
        breadcrumb_lbl.setFont(QFont("Segoe UI", 8))
        breadcrumb_lbl.setStyleSheet("color: #64748b; border: none;")
        
        path_box.addWidget(title_lbl)
        path_box.addWidget(breadcrumb_lbl)
        h_layout.addLayout(path_box)

        badge_code = QLabel("SF-1404-00387")
        badge_code.setStyleSheet("""
            background-color: #f1f5f9; color: #334155; font-weight: bold;
            border: 1px solid #cbd5e1; border-radius: 6px; padding: 6px 12px; font-size: 11px;
        """)
        h_layout.addWidget(badge_code)

        layout.addLayout(h_layout)
        self.form_layout.addWidget(card)

    # -----------------------------------------------------------------
    # ۲. مشخصات و شناسنامه پرونده
    # -----------------------------------------------------------------
    def _build_basic_info_card(self) -> None:
        card, layout = self._create_card()
        grid = QGridLayout()
        grid.setSpacing(10)

        # ردیف اول
        txt_cust_code = QLineEdit("CUS-000245")
        txt_cust_name = QLineEdit("شرکت پیشرو تجارت پارس")
        txt_owner = QLineEdit("آریو پلیمر ایرانیان")
        txt_date = QLineEdit("1404/04/28 📅")
        txt_inquiry = QLineEdit("INQ-1404-0128 🔒")
        cmb_manager = QComboBox()
        cmb_manager.addItems(["علی محمدی", "رضا صادقی", "مریم افشار"])

        self._add_labeled_widget(grid, 0, 5, "کد مشتری", txt_cust_code, True)
        self._add_labeled_widget(grid, 0, 4, "نام مشتری", txt_cust_name, True)
        self._add_labeled_widget(grid, 0, 3, "نام صاحب کالا", txt_owner)
        self._add_labeled_widget(grid, 0, 2, "تاریخ ایجاد", txt_date)
        self._add_labeled_widget(grid, 0, 1, "شماره استعلام", txt_inquiry)
        self._add_labeled_widget(grid, 0, 0, "مسئول پرونده", cmb_manager, True)

        # ردیف دوم
        cmb_op_type = QComboBox()
        cmb_op_type.addItems(["صادرات", "واردات", "ترانزیت"])
        cmb_ship_type = QComboBox()
        cmb_ship_type.addItems(["دریایی", "هوایی", "زمینی", "ریلی", "ترکیبی"])
        cmb_proc = QComboBox()
        cmb_proc.addItems(["FCL", "LCL", "Bulk", "Break Bulk"])
        cmb_vehicle = QComboBox()
        cmb_vehicle.addItems(["کشتی کانتینری", "لنج باری", "کامیون چادری", "بوژی"])
        cmb_inco = QComboBox()
        cmb_inco.addItems(["CIF", "FOB", "EXW", "CFR", "CPT", "DDP", "DAP"])
        cmb_status = QComboBox()
        cmb_status.addItems(["🟡 در حال ثبت", "🟢 فعال", "🔵 ترخیص شده", "🔴 بسته شده"])

        self._add_labeled_widget(grid, 1, 5, "نوع عملیات", cmb_op_type, True)
        self._add_labeled_widget(grid, 1, 4, "نوع حمل", cmb_ship_type, True)
        self._add_labeled_widget(grid, 1, 3, "رویه حمل", cmb_proc, True)
        self._add_labeled_widget(grid, 1, 2, "وسیله حمل", cmb_vehicle, True)
        self._add_labeled_widget(grid, 1, 1, "اینکوترمز", cmb_inco, True)
        self._add_labeled_widget(grid, 1, 0, "وضعیت پرونده", cmb_status, True)

        layout.addLayout(grid)
        self.form_layout.addWidget(card)

    # -----------------------------------------------------------------
    # ۳. اطلاعات کالا
    # -----------------------------------------------------------------
    def _build_cargo_details_card(self) -> None:
        card, layout = self._create_card("اطلاعات کالا", "📦")
        grid = QGridLayout()
        grid.setSpacing(10)

        # ردیف ۱
        txt_hs = QLineEdit("3901.20.90")
        txt_eng_name = QLineEdit("Linear Low Density Polyethylene")
        txt_fa_desc = QLineEdit("پلی اتیلن سبک خطی")
        txt_comm_desc = QLineEdit("Lupolen")

        self._add_labeled_widget(grid, 0, 3, "کد کالا (HS Code)", txt_hs, True)
        self._add_labeled_widget(grid, 0, 2, "نام انگلیسی", txt_eng_name)
        self._add_labeled_widget(grid, 0, 1, "شرح کالا", txt_fa_desc, True)
        self._add_labeled_widget(grid, 0, 0, "شرح کالا (تجاری)", txt_comm_desc)

        # ردیف ۲
        txt_cbm = QLineEdit("30.00")
        cmb_pack = QComboBox()
        cmb_pack.addItems(["کانتینر", "پالت", "باکس پالت", "کارتن", "کیسه"])
        cmb_imo = QComboBox()
        cmb_imo.addItems(["3 - مایعات قابل اشتعال", "Class 1", "Class 2", "Non-IMO"])
        txt_weight = QLineEdit("250,000")
        cmb_unit = QComboBox()
        cmb_unit.addItems(["25,000", "کیلوگرم", "تن", "تعداد"])
        cmb_curr = QComboBox()
        cmb_curr.addItems(["USD", "EUR", "AED", "IRR"])
        cmb_scale = QComboBox()
        cmb_scale.addItems(["کیلوگرم", "تن"])

        self._add_labeled_widget(grid, 1, 6, "حجم تقریبی (CBM)", txt_cbm)
        self._add_labeled_widget(grid, 1, 5, "نوع بسته‌بندی", cmb_pack, True)
        self._add_labeled_widget(grid, 1, 4, "کد IMO Class", cmb_imo)
        self._add_labeled_widget(grid, 1, 3, "وزن تقریبی (Net)", txt_weight, True)
        self._add_labeled_widget(grid, 1, 2, "واحد اندازه‌گیری", cmb_unit, True)
        self._add_labeled_widget(grid, 1, 1, "ارز فاکتور", cmb_curr, True)
        self._add_labeled_widget(grid, 1, 0, "آیزو پکینگ کالا", cmb_scale, True)

        # چک‌باکس مجوز و دکمه‌های محاسبه
        calc_layout = QHBoxLayout()
        calc_layout.setContentsMargins(0, 6, 0, 0)

        chk_permit = QCheckBox("نیاز به مجوز")
        chk_permit.setChecked(True)
        chk_permit.setStyleSheet("font-size: 11px; color: #1e293b;")

        btn_cbm = QPushButton("📐 محاسبه CBM کالا")
        btn_cbm.setStyleSheet("""
            QPushButton {
                background: #ffffff; color: #2563eb; border: 1px solid #bfdbfe;
                border-radius: 6px; padding: 6px 14px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #eff6ff; }
        """)

        btn_air_weight = QPushButton("✈️ محاسبه وزن حجمی (هوایی)")
        btn_air_weight.setStyleSheet("""
            QPushButton {
                background: #ffffff; color: #0284c7; border: 1px solid #bae6fd;
                border-radius: 6px; padding: 6px 14px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #f0f9ff; }
        """)

        calc_layout.addWidget(btn_air_weight)
        calc_layout.addWidget(btn_cbm)
        calc_layout.addSpacing(15)
        calc_layout.addWidget(chk_permit)
        calc_layout.addStretch()

        layout.addLayout(grid)
        layout.addLayout(calc_layout)
        self.form_layout.addWidget(card)

    # -----------------------------------------------------------------
    # ۴. ابعاد، محاسبات و سرویس‌های ارزش‌افزوده
    # -----------------------------------------------------------------
    def _build_dimensions_and_services_card(self) -> None:
        card, layout = self._create_card("ابعاد و محاسبات", "📐")
        h_split = QHBoxLayout()
        h_split.setSpacing(14)

        # ستون راست: چک‌باکس‌های سرویس‌های لجستیکی
        services_frame = QFrame()
        services_frame.setStyleSheet("background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px;")
        serv_layout = QGridLayout(services_frame)
        serv_layout.setContentsMargins(10, 10, 10, 10)
        serv_layout.setSpacing(8)

        services_list = [
            ("پیکاپ از مبدا", True), ("ترخیص واردات", False), ("تحویل در مقصد", True),
            ("ترخیص صادرات", True), ("بسته‌بندی", True), ("بازرسی کالا", True),
            ("لیبل‌گذاری", True), ("برندینگ", True), ("بیمه بار", True),
            ("حمل تحت TIR", False), ("Carnet Licence", False), ("Export License", True),
            ("حمل یخچالی", False), ("حمل کالای خطرناک", True),
            ("استک‌بل (Stackable)", False), ("نان استک‌بل (Non-Stackable)", False)
        ]

        for idx, (s_name, s_val) in enumerate(services_list):
            cb = QCheckBox(s_name)
            cb.setChecked(s_val)
            cb.setStyleSheet("font-size: 10px; color: #334155; border: none;")
            row = idx // 2
            col = idx % 2
            serv_layout.addWidget(cb, row, col)

        h_split.addWidget(services_frame, 0)

        # ستون چپ: جدول محاسبات ابعاد و کارت‌های خلاصه
        calc_vbox = QVBoxLayout()
        calc_vbox.setSpacing(8)

        # نوار دکمه‌های جدول
        tbl_top_bar = QHBoxLayout()
        btn_add_row = QPushButton("+ افزودن ردیف")
        btn_add_row.setStyleSheet("""
            QPushButton {
                background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe;
                border-radius: 6px; padding: 4px 10px; font-size: 11px; font-weight: bold;
            }
        """)
        btn_del_row = QPushButton("🗑️ حذف انتخاب شده")
        btn_del_row.setStyleSheet("""
            QPushButton {
                background: #fef2f2; color: #ef4444; border: 1px solid #fecaca;
                border-radius: 6px; padding: 4px 10px; font-size: 11px;
            }
        """)
        tbl_top_bar.addWidget(btn_add_row)
        tbl_top_bar.addWidget(btn_del_row)
        tbl_top_bar.addStretch()
        calc_vbox.addLayout(tbl_top_bar)

        # جدول ابعاد
        dim_table = QTableWidget(2, 10)
        dim_table.setHorizontalHeaderLabels([
            "عملیات", "وزن حجمی کل (kg)", "وزن حجمی تک (kg)", "CBM کل",
            "CBM تک", "واحد", "ارتفاع (cm)", "عرض (cm)", "طول (cm)", "نوع بسته‌بندی"
        ])
        dim_table.verticalHeader().setVisible(False)
        dim_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        dim_table.setFixedHeight(95)
        dim_table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff; border: 1px solid #e2e8f0;
                font-size: 10px; color: #1e293b; gridline-color: #f1f5f9;
            }
            QHeaderView::section {
                background-color: #f8fafc; color: #475569;
                font-weight: bold; border: 1px solid #e2e8f0; font-size: 10px; padding: 3px;
            }
        """)

        # ردیف ۱ فرضی
        data_r1 = ["✏️ 🗑️", "166.70", "16.87", "0.100", "0.0100", "10 عدد", "10", "10", "20", "کارتن"]
        for c_idx, val in enumerate(data_r1):
            item = QTableWidgetItem(val)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            dim_table.setItem(0, c_idx, item)

        # ردیف ۲ فرضی
        data_r2 = ["✏️ 🗑️", "933.35", "186.67", "0.560", "0.1120", "5 عدد", "40", "40", "70", "کارتن"]
        for c_idx, val in enumerate(data_r2):
            item = QTableWidgetItem(val)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            dim_table.setItem(1, c_idx, item)

        calc_vbox.addWidget(dim_table)

        # ۳ کارت خلاصه تجمیعی در زیر جدول
        sum_cards_layout = QHBoxLayout()
        sum_cards_layout.setSpacing(10)

        card_cbm = self._build_stat_badge("CBM کلی کالا", "0.660 m³", "#dcfce7", "#166534")
        card_air = self._build_stat_badge("وزن حجمی کلی (هوایی)", "1,100.05 kg", "#e0f2fe", "#075985")
        card_tare = self._build_stat_badge("وزن تحت کش کالا", "0.660.01", "#f1f5f9", "#334155")

        formula_lbl = QLabel("* فرمول محاسبه وزن حجمی هوایی: (طول × عرض × ارتفاع) ÷ 6000")
        formula_lbl.setFont(QFont("Segoe UI", 8))
        formula_lbl.setStyleSheet("color: #94a3b8; border: none;")

        sum_cards_layout.addWidget(formula_lbl)
        sum_cards_layout.addStretch()
        sum_cards_layout.addWidget(card_tare)
        sum_cards_layout.addWidget(card_air)
        sum_cards_layout.addWidget(card_cbm)

        calc_vbox.addLayout(sum_cards_layout)
        h_split.addLayout(calc_vbox, 1)

        layout.addLayout(h_split)
        self.form_layout.addWidget(card)

    def _build_stat_badge(self, title: str, val: str, bg: str, fg: str) -> QWidget:
        w = QWidget()
        w.setStyleSheet(f"background-color: {bg}; border-radius: 6px; padding: 4px 10px; border: 1px solid {fg}33;")
        l = QVBoxLayout(w)
        l.setContentsMargins(4, 4, 4, 4)
        l.setSpacing(2)
        
        t = QLabel(title)
        t.setFont(QFont("Segoe UI", 8))
        t.setStyleSheet(f"color: {fg}; font-weight: 500; border: none;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        v = QLabel(val)
        v.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {fg}; border: none;")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        l.addWidget(t)
        l.addWidget(v)
        return w

    # -----------------------------------------------------------------
    # ۵. گرید ۴ کارته پایین صفحه (ADR, قیمت هدف، اسناد)
    # -----------------------------------------------------------------
    def _build_bottom_grid_cards(self) -> None:
        grid_row = QHBoxLayout()
        grid_row.setSpacing(12)

        # کارت ۱: مجوزهای کالای خطرناک (ADR)
        card_adr, l_adr = self._create_card("مجوزهای کالای خطرناک (ADR)", "⚠️")
        card_adr.setStyleSheet("background-color: #fff1f2; border: 1px solid #fecdd3; border-radius: 10px;")
        g_adr = QGridLayout()
        g_adr.setSpacing(6)

        cmb_imo_cls = QComboBox()
        cmb_imo_cls.addItems(["3", "1", "2", "4", "5", "6", "7", "8", "9"])
        cmb_pkg_grp = QComboBox()
        cmb_pkg_grp.addItems(["II", "I", "III"])
        txt_tech_desc = QLineEdit("FLAMMABLE LIQUID")
        txt_un = QLineEdit("1263")
        txt_proper = QLineEdit("PAINT / FLAMMABLE LIQUID")

        self._add_labeled_widget(g_adr, 0, 2, "کلاس IMO", cmb_imo_cls)
        self._add_labeled_widget(g_adr, 0, 1, "گروه بسته‌بندی", cmb_pkg_grp)
        self._add_labeled_widget(g_adr, 0, 0, "شرح فنی", txt_tech_desc)
        self._add_labeled_widget(g_adr, 1, 2, "یون نامبر (UN)", txt_un)
        self._add_labeled_widget(g_adr, 1, 0, "نام حمل صحیح", txt_proper)

        btn_msds = QPushButton("📥 دریافت فایل MSDS")
        btn_msds.setStyleSheet("background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; border-radius: 6px; padding: 4px; font-size: 10px;")
        btn_other_permits = QPushButton("📥 دریافت سایر مجوزها")
        btn_other_permits.setStyleSheet("background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; border-radius: 6px; padding: 4px; font-size: 10px;")

        g_adr.addWidget(btn_msds, 2, 2)
        g_adr.addWidget(btn_other_permits, 2, 0)
        l_adr.addLayout(g_adr)
        grid_row.addWidget(card_adr, 1)

        # کارت ۲: قیمت هدف مشتری
        card_price, l_price = self._create_card("قیمت هدف مشتری", "🎯")
        g_price = QGridLayout()
        g_price.setSpacing(6)

        txt_target = QLineEdit("1,000")
        cmb_t_curr = QComboBox()
        cmb_t_curr.addItems(["USD 🇺🇸", "EUR 🇪🇺", "AED 🇦🇪"])
        txt_source = QLineEdit("قیمت از شرکت لاین توشه شد.")

        self._add_labeled_widget(g_price, 0, 0, "مبلغ هدف", txt_target, True)
        self._add_labeled_widget(g_price, 1, 0, "ارز", cmb_t_curr, True)
        self._add_labeled_widget(g_price, 2, 0, "شرح / منبع قیمت", txt_source)

        l_price.addLayout(g_price)
        grid_row.addWidget(card_price, 1)

        # کارت ۳: پیوست اسناد
        card_docs, l_docs = self._create_card("پیوست اسناد", "ℹ️")
        
        # ۴ دکمه میانبر اسناد بالا
        docs_top = QHBoxLayout()
        docs_top.setSpacing(6)
        for d_title in ["ثبت سفارش ✔️", "Proforma ✔️", "Packing List ✔️", "Invoice ✔️"]:
            b = QPushButton(d_title)
            b.setStyleSheet("""
                QPushButton {
                    background: #f0fdf4; color: #15803d; border: 1px solid #bbf7d0;
                    border-radius: 6px; padding: 4px 6px; font-size: 9px; font-weight: bold;
                }
            """)
            docs_top.addWidget(b)
        l_docs.addLayout(docs_top)

        # ردیف افزودن سند
        add_doc_box = QHBoxLayout()
        txt_new_doc = QLineEdit()
        txt_new_doc.setPlaceholderText("نام سند را وارد کنید...")
        txt_new_doc.setStyleSheet(self._field_style())
        btn_add_d = QPushButton("+")
        btn_add_d.setStyleSheet("background: #2563eb; color: white; border-radius: 6px; font-weight: bold; min-width: 28px; min-height: 28px;")
        add_doc_box.addWidget(txt_new_doc)
        add_doc_box.addWidget(btn_add_d)
        l_docs.addLayout(add_doc_box)

        # جدول اسناد بارگذاری‌شده
        doc_table = QTableWidget(3, 5)
        doc_table.setHorizontalHeaderLabels(["عملیات", "حجم", "تاریخ بارگذاری", "نام فایل", "نام سند"])
        doc_table.verticalHeader().setVisible(False)
        doc_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        doc_table.setFixedHeight(90)
        doc_table.setStyleSheet("""
            QTableWidget {
                background: #ffffff; border: 1px solid #e2e8f0; font-size: 9px;
            }
            QHeaderView::section {
                background: #f8fafc; font-size: 9px; border: 1px solid #e2e8f0; font-weight: bold;
            }
        """)

        docs_data = [
            ("👁️ 🗑️", "1.2 MB", "1404/04/28 10:45", "MSDS_1263.pdf", "مجوز MSDS"),
            ("👁️ 🗑️", "890 KB", "1404/04/28 10:46", "CO_Invoice.pdf", "Certificate of Origin"),
            ("👁️ 🗑️", "1.4 MB", "1404/04/28 10:47", "BL_Draft.pdf", "بارنامه (B/L)")
        ]
        for r_i, r_data in enumerate(docs_data):
            for c_i, val in enumerate(r_data):
                it = QTableWidgetItem(val)
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                doc_table.setItem(r_i, c_i, it)

        l_docs.addWidget(doc_table)
        grid_row.addWidget(card_docs, 2)

        self.form_layout.addLayout(grid_row)

    # -----------------------------------------------------------------
    # ۶. فوتر فرم
    # -----------------------------------------------------------------
    def _build_footer_bar(self) -> None:
        f_layout = QHBoxLayout()
        f_layout.setContentsMargins(6, 4, 6, 4)

        lbl_star = QLabel("* موارد دارای ستاره قرمز الزامی است.")
        lbl_star.setStyleSheet("color: #ef4444; font-size: 10px; font-weight: 500; border: none;")

        lbl_last_save = QLabel("آخرین ذخیره: 1404/04/28 - 11:56")
        lbl_last_save.setStyleSheet("color: #64748b; font-size: 10px; border: none;")

        f_layout.addWidget(lbl_star)
        f_layout.addStretch()
        f_layout.addWidget(lbl_last_save)
        self.form_layout.addLayout(f_layout)

    # -----------------------------------------------------------------
    # ۷. پنل کناری: خلاصه پرونده (Case Summary Panel)
    # -----------------------------------------------------------------
    def _build_case_summary_panel(self) -> QWidget:
        panel = QFrame()
        panel.setFixedWidth(240)
        panel.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("ℹ️ خلاصه پرونده")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet("color: #1e3a8a; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        return panel


