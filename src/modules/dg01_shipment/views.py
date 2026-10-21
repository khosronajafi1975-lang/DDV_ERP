# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, 
    QScrollArea, QGridLayout, QLineEdit, QComboBox, QCheckBox, 
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from .viewmodel import ShipmentViewModel

class ShipmentManagementView(QWidget):
    def __init__(self, viewmodel: ShipmentViewModel = None):
        super().__init__()
        self.viewmodel = viewmodel or ShipmentViewModel()
        self.setLayoutDirection(Qt.RightToLeft)
        
        # استایل‌شیت کلی برنامه
        self.setStyleSheet("""
            QWidget {
                font-family: 'Tahoma', 'Segoe UI', Arial;
                background-color: #F8FAFC;
                color: #0F172A;
                font-size: 11px;
            }
            QLineEdit, QComboBox {
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                padding: 4px 8px;
                font-size: 11px;
                min-height: 24px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #0284C7;
            }
            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #000000;
                selection-background-color: #E2E8F0;
                selection-color: #000000;
            }
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                gridline-color: #E2E8F0;
                color: #000000;
            }
            QHeaderView::section {
                background-color: #F1F5F9;
                color: #334155;
                font-weight: bold;
                border: none;
                padding: 6px;
                font-size: 10.5px;
            }
            QCheckBox {
                color: #1E293B;
                font-size: 11px;
                spacing: 5px;
            }
            .card {
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 1px solid #E2E8F0;
            }
        """)

        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ---------------------------------------------------------
        # ۱. سایدبار ناوبری تیره (سمت راست - Dark Navy)
        # ---------------------------------------------------------
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("background-color: #0F172A; color: #FFFFFF;")
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(10, 15, 10, 15)
        sb_layout.setSpacing(6)

        brand_lbl = QLabel("🌍 DDV ERP\nTMS & Logistics")
        brand_lbl.setFont(QFont("Tahoma", 11, QFont.Bold))
        brand_lbl.setStyleSheet("color: #FFFFFF; padding-bottom: 15px; border-bottom: 1px solid #1E293B;")
        brand_lbl.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(brand_lbl)

        menu_items = [
            ("📊 داشبورد اصلی", False),
            ("📁 ثبت پرونده جدید", True),
            ("👤 مدیریت ارتباط با مشتریان", False),
            ("🤝 شرکا و نمایندگان", False),
            ("📦 مدیریت کالا", False),
            ("🚛 مدیریت ناوگان", False),
            ("👨‍✈️ مدیریت رانندگان", False),
            ("📑 اسناد و ضمائم", False),
            ("💰 مالی و حسابداری", False),
            ("📈 گزارشات مدیریتی", False),
            ("⚙️ تنظیمات سیستم", False)
        ]
        for name, active in menu_items:
            btn = QPushButton(name)
            btn.setFixedHeight(32)
            btn.setCursor(Qt.PointingHandCursor)
            if active:
                btn.setStyleSheet("background-color: #2563EB; color: #FFFFFF; border-radius: 6px; text-align: right; padding-right: 12px; font-weight: bold;")
            else:
                btn.setStyleSheet("background-color: transparent; color: #94A3B8; border: none; text-align: right; padding-right: 12px;")
            sb_layout.addWidget(btn)

        sb_layout.addStretch()
        root_layout.addWidget(sidebar)

        # ---------------------------------------------------------
        # ۲. فضای کاری اصلی
        # ---------------------------------------------------------
        workspace = QWidget()
        ws_layout = QVBoxLayout(workspace)
        ws_layout.setContentsMargins(0, 0, 0, 0)
        ws_layout.setSpacing(0)

        # نوار بالای صفحه (Top Navbar)
        top_bar = QFrame()
        top_bar.setFixedHeight(50)
        top_bar.setStyleSheet("background-color: #FFFFFF; border-bottom: 1px solid #E2E8F0;")
        tb_layout = QHBoxLayout(top_bar)
        tb_layout.setContentsMargins(15, 0, 15, 0)

        header_title = QLabel("📁 <b>ثبت پرونده حمل جدید</b> <span style='color:#64748B; font-size:10px;'>| داشبورد > مدیریت پرونده‌ها</span>")
        header_title.setFont(QFont("Tahoma", 10.5))
        tb_layout.addWidget(header_title)

        tb_layout.addStretch()

        file_badge = QLabel("SF-1404-00387")
        file_badge.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 5px; padding: 4px 10px; font-weight: bold; color: #0F172A;")
        tb_layout.addWidget(file_badge)

        btn_user = QLabel("👤 علی محمدی (مدیر سیستم)")
        btn_user.setStyleSheet("color: #475569; font-size: 11px; padding: 0 10px;")
        tb_layout.addWidget(btn_user)

        ws_layout.addWidget(top_bar)

        # نوار ابزار دکمه‌های عملیاتی زیر هدر
        action_bar = QFrame()
        action_bar.setFixedHeight(46)
        action_bar.setStyleSheet("background-color: #FFFFFF; border-bottom: 1px solid #E2E8F0;")
        ab_layout = QHBoxLayout(action_bar)
        ab_layout.setContentsMargins(15, 0, 15, 0)

        btn_save = QPushButton("💾 ذخیره")
        btn_save.setFixedSize(85, 30)
        btn_save.setStyleSheet("background-color: #1E40AF; color: white; border-radius: 5px; font-weight: bold;")
        btn_save.clicked.connect(self.save_case)

        btn_save_next = QPushButton("💾 ذخیره و ادامه")
        btn_save_next.setFixedSize(110, 30)
        btn_save_next.setStyleSheet("background-color: #0284C7; color: white; border-radius: 5px; font-weight: bold;")

        btn_cancel = QPushButton("❌ انصراف")
        btn_cancel.setFixedSize(80, 30)
        btn_cancel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #CBD5E1; color: #475569; border-radius: 5px;")

        ab_layout.addWidget(btn_save)
        ab_layout.addWidget(btn_save_next)
        ab_layout.addWidget(btn_cancel)
        ab_layout.addStretch()
        ws_layout.addWidget(action_bar)

        # ---------------------------------------------------------
        # ۳. بخش بدنه فرم (فرم اسکرول‌خور + سایدبار خلاصه پرونده)
        # ---------------------------------------------------------
        main_content_area = QHBoxLayout()
        main_content_area.setContentsMargins(12, 12, 12, 12)
        main_content_area.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 8, 0)
        scroll_layout.setSpacing(12)

        # --- بلاک ۱: اطلاعات پایه پرونده ---
        card_main = QFrame()
        card_main.setProperty("class", "card")
        c1_layout = QGridLayout(card_main)
        c1_layout.setContentsMargins(12, 12, 12, 12)
        c1_layout.setSpacing(10)

        c1_layout.addWidget(QLabel("مسئول پرونده *"), 0, 5)
        self.combo_user = QComboBox()
        self.combo_user.addItems(["علی محمدی", "سارا احمدی", "رضا حسینی"])
        c1_layout.addWidget(self.combo_user, 1, 5)

        c1_layout.addWidget(QLabel("شماره استعلام"), 0, 4)
        self.txt_inquiry = QLineEdit("INQ-1404-0128")
        c1_layout.addWidget(self.txt_inquiry, 1, 4)

        c1_layout.addWidget(QLabel("تاریخ ایجاد"), 0, 3)
        self.txt_created = QLineEdit("1404/04/28")
        c1_layout.addWidget(self.txt_created, 1, 3)

        c1_layout.addWidget(QLabel("نام صاحب کالا"), 0, 2)
        self.txt_owner = QLineEdit("آریو پلیمر ایرانیان")
        c1_layout.addWidget(self.txt_owner, 1, 2)

        c1_layout.addWidget(QLabel("نام مشتری *"), 0, 1)
        self.txt_cust_name = QLineEdit("شرکت پیشرو تجارت پارس")
        c1_layout.addWidget(self.txt_cust_name, 1, 1)

        c1_layout.addWidget(QLabel("کد مشتری *"), 0, 0)
        h_cust = QHBoxLayout()
        self.txt_cust_code = QLineEdit("CUS-000245")
        btn_find_cust = QPushButton("🔍")
        btn_find_cust.setFixedSize(26, 26)
        btn_find_cust.clicked.connect(self.search_customer)
        h_cust.addWidget(self.txt_cust_code)
        h_cust.addWidget(btn_find_cust)
        c1_layout.addLayout(h_cust, 1, 0)

        c1_layout.addWidget(QLabel("وضعیت پرونده"), 2, 5)
        self.combo_status = QComboBox()
        self.combo_status.addItems(["🟡 در حال ثبت", "🟢 تکمیل شده", "🔴 لغو شده"])
        c1_layout.addWidget(self.combo_status, 3, 5)

        c1_layout.addWidget(QLabel("اینکوترمز *"), 2, 4)
        self.combo_inco = QComboBox()
        self.combo_inco.addItems(["CIF", "FOB", "CFR", "EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP"])
        c1_layout.addWidget(self.combo_inco, 3, 4)

        c1_layout.addWidget(QLabel("وسیله حمل *"), 2, 3)
        self.combo_vehicle = QComboBox()
        self.combo_vehicle.addItems(["کشتی کانتینری", "کامیون چادری", "هواپیمای باری", "قطار باری"])
        c1_layout.addWidget(self.combo_vehicle, 3, 3)

        c1_layout.addWidget(QLabel("رویه حمل *"), 2, 2)
        self.combo_shipping_term = QComboBox()
        self.combo_shipping_term.addItems(["FCL", "LCL", "Break Bulk"])
        c1_layout.addWidget(self.combo_shipping_term, 3, 2)

        c1_layout.addWidget(QLabel("نوع حمل *"), 2, 1)
        self.combo_trans_mode = QComboBox()
        self.combo_trans_mode.addItems(["دریایی", "زمینی", "هوایی", "ریلی", "ترکیبی"])
        c1_layout.addWidget(self.combo_trans_mode, 3, 1)

        c1_layout.addWidget(QLabel("نوع عملیات *"), 2, 0)
        self.combo_op_type = QComboBox()
        self.combo_op_type.addItems(["صادرات", "واردات", "ترانزیت داخلی", "ترانزیت خارجی"])
        c1_layout.addWidget(self.combo_op_type, 3, 0)

        scroll_layout.addWidget(card_main)

        # --- بلاک ۲: اطلاعات کالا ---
        card_cargo = QFrame()
        card_cargo.setProperty("class", "card")
        c2_layout = QGridLayout(card_cargo)
        c2_layout.setContentsMargins(12, 12, 12, 12)
        c2_layout.setSpacing(10)

        c2_layout.addWidget(QLabel("<b>📦 اطلاعات کالا</b>"), 0, 0, 1, 6)

        c2_layout.addWidget(QLabel("شرح تجاری"), 1, 5)
        self.txt_lupolen = QLineEdit("Lupolen")
        c2_layout.addWidget(self.txt_lupolen, 2, 5)

        c2_layout.addWidget(QLabel("شرح کالا (فارسی) *"), 1, 3, 1, 2)
        self.txt_cargo_fa = QLineEdit("پلی اتیلن سبک خطی")
        c2_layout.addWidget(self.txt_cargo_fa, 2, 3, 1, 2)

        c2_layout.addWidget(QLabel("نام انگلیسی"), 1, 1, 1, 2)
        self.txt_cargo_en = QLineEdit("Linear Low Density Polyethylene")
        c2_layout.addWidget(self.txt_cargo_en, 2, 1, 1, 2)

        c2_layout.addWidget(QLabel("کد تعرفه (HS Code) *"), 1, 0)
        self.txt_hs = QLineEdit("3901.20.90")
        c2_layout.addWidget(self.txt_hs, 2, 0)

        c2_layout.addWidget(QLabel("حجم تقریبی (CBM)"), 3, 5)
        self.txt_cbm_approx = QLineEdit("30.00")
        c2_layout.addWidget(self.txt_cbm_approx, 4, 5)

        c2_layout.addWidget(QLabel("نوع بسته‌بندی *"), 3, 4)
        self.combo_pack = QComboBox()
        self.combo_pack.addItems(["کانتینر", "کارتن", "پالت", "بشکه", "کیسه"])
        c2_layout.addWidget(self.combo_pack, 4, 4)

        c2_layout.addWidget(QLabel("کد IMO Class *"), 3, 3)
        self.combo_imo = QComboBox()
        self.combo_imo.addItems(["3", "1", "2", "4", "5", "6", "8", "9"])
        c2_layout.addWidget(self.combo_imo, 4, 3)

        c2_layout.addWidget(QLabel("وزن تقریبی (Net) *"), 3, 2)
        self.txt_net_wt = QLineEdit("250,000")
        c2_layout.addWidget(self.txt_net_wt, 4, 2)

        c2_layout.addWidget(QLabel("واحد اندازه‌گیری"), 3, 1)
        self.txt_qty = QLineEdit("25,000")
        c2_layout.addWidget(self.txt_qty, 4, 1)

        c2_layout.addWidget(QLabel("ارز / ارزش فاکتور"), 3, 0)
        h_val = QHBoxLayout()
        self.combo_curr = QComboBox()
        self.combo_curr.addItems(["USD", "EUR", "AED", "CNY"])
        self.txt_val = QLineEdit("50,000")
        h_val.addWidget(self.combo_curr)
        h_val.addWidget(self.txt_val)
        c2_layout.addLayout(h_val, 4, 0)

        h_calc_bar = QHBoxLayout()
        self.chk_license = QCheckBox("نیاز به مجوز")
        self.chk_license.setChecked(True)
        btn_calc_cbm = QPushButton("📦 محاسبه CBM کالا")
        btn_calc_cbm.setFixedHeight(28)
        btn_calc_cbm.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 5px;")
        btn_calc_air = QPushButton("✈️ محاسبه وزن حجمی (هوایی)")
        btn_calc_air.setFixedHeight(28)
        btn_calc_air.setStyleSheet("background-color: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 5px;")
        
        h_calc_bar.addWidget(self.chk_license)
        h_calc_bar.addStretch()
        h_calc_bar.addWidget(btn_calc_cbm)
        h_calc_bar.addWidget(btn_calc_air)
        c2_layout.addLayout(h_calc_bar, 5, 0, 1, 6)

        scroll_layout.addWidget(card_cargo)

        # --- بلاک ۳: جدول ابعاد و محاسبات و چک‌باکس‌های خدمات ---
        card_dims = QFrame()
        card_dims.setProperty("class", "card")
        c3_layout = QVBoxLayout(card_dims)
        c3_layout.setContentsMargins(12, 12, 12, 12)
        c3_layout.setSpacing(10)

        h_dim_top = QHBoxLayout()
        h_dim_top.addWidget(QLabel("<b>📐 ابعاد و محاسبات</b>"))
        h_dim_top.addStretch()
        btn_del_row = QPushButton("🗑️ حذف انتخاب شده")
        btn_del_row.setStyleSheet("background-color: #FEE2E2; color: #EF4444; border: 1px solid #FECACA; border-radius: 4px; padding: 4px 8px;")
        btn_del_row.clicked.connect(self.delete_table_row)
        btn_add_row = QPushButton("➕ افزودن ردیف")
        btn_add_row.setStyleSheet("background-color: #EFF6FF; color: #2563EB; border: 1px solid #BFDBFE; border-radius: 4px; padding: 4px 8px;")
        btn_add_row.clicked.connect(self.add_table_row)
        h_dim_top.addWidget(btn_del_row)
        h_dim_top.addWidget(btn_add_row)
        c3_layout.addLayout(h_dim_top)

        h_grid_and_services = QHBoxLayout()

        self.table_dims = QTableWidget(2, 11)
        headers = ["ردیف", "نوع بسته‌بندی", "طول (cm)", "عرض (cm)", "ارتفاع (cm)", "تعداد", "واحد", "CBM تک", "CBM کل", "وزن حجمی زمینی", "وزن حجمی هوایی"]
        self.table_dims.setHorizontalHeaderLabels(headers)
        self.table_dims.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_dims.setFixedHeight(115)
        
        sample_rows = [
            ["1", "کارتن", "50", "20", "10", "10", "عدد", "0.0100", "0.100", "33.33", "166.70"],
            ["2", "کارتن", "70", "40", "40", "5", "عدد", "0.1120", "0.560", "186.67", "933.35"]
        ]
        for r_idx, row_vals in enumerate(sample_rows):
            for c_idx, val in enumerate(row_vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.table_dims.setItem(r_idx, c_idx, item)

        h_grid_and_services.addWidget(self.table_dims, stretch=7)

        # پنل خدمات لجستیکی
        service_frame = QFrame()
        service_frame.setStyleSheet("background-color: #F8FAFC; border-radius: 6px; padding: 6px;")
        srv_layout = QGridLayout(service_frame)
        srv_layout.setSpacing(6)
        
        services = [
            ("پیکاپ از مبدا", True),
            ("تحویل در مقصد", True),
            ("ترخیص واردات", True),
            ("ترخیص صادرات", False),
            ("بیمه بار", True),
            ("بازرسی کالا", False),
            ("برندینگ", True),
            ("لیبل‌گذاری", True),
            ("حمل تحت Carnet", False),
            ("حمل تحت TIR", False),
            ("حمل یخچالی", False),
            ("حمل کالای خطرناک", True),
            ("استکبل (Stackable)", False),
            ("غیر استکبل", True)
        ]
        
        for idx, (s_name, checked) in enumerate(services):
            cb = QCheckBox(s_name)
            cb.setChecked(checked)
            srv_layout.addWidget(cb, idx // 2, idx % 2)

        h_grid_and_services.addWidget(service_frame, stretch=3)
        c3_layout.addLayout(h_grid_and_services)

        h_summary_boxes = QHBoxLayout()
        lbl_formula = QLabel("<span style='color:#64748B;'>* فرمول محاسبه وزن حجمی هوایی: (طول × عرض × ارتفاع) ÷ 6000</span>")
        h_summary_boxes.addWidget(lbl_formula)
        h_summary_boxes.addStretch()

        self.lbl_sum_cbm = QLabel("CBM کلی کالا\n<b>0.660 m³</b>")
        self.lbl_sum_cbm.setStyleSheet("background-color: #ECFDF5; color: #059669; border: 1px solid #A7F3D0; border-radius: 5px; padding: 6px 15px; text-align: center;")
        self.lbl_sum_air = QLabel("وزن حجمی هوایی\n<b>1,100.05 kg</b>")
        self.lbl_sum_air.setStyleSheet("background-color: #EFF6FF; color: #2563EB; border: 1px solid #BFDBFE; border-radius: 5px; padding: 6px 15px; text-align: center;")
        
        h_summary_boxes.addWidget(self.lbl_sum_cbm)
        h_summary_boxes.addWidget(self.lbl_sum_air)
        c3_layout.addLayout(h_summary_boxes)

        scroll_layout.addWidget(card_dims)

        # --- بلاک ۴: بخش‌های سه‌گانه پایین ---
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(12)

        # ۴.۱ کالای خطرناک (ADR)
        card_adr = QFrame()
        card_adr.setProperty("class", "card")
        adr_layout = QVBoxLayout(card_adr)
        adr_layout.addWidget(QLabel("<b>⚠️ مجوزهای کالای خطرناک (ADR)</b>"))
        
        adr_grid = QGridLayout()
        adr_grid.addWidget(QLabel("کلاس IMO"), 0, 1)
        adr_grid.addWidget(QLabel("گروه بسته‌بندی"), 0, 0)
        c_imo_adr = QComboBox()
        c_imo_adr.addItems(["3", "1", "2", "4", "5"])
        c_pkg_adr = QComboBox()
        c_pkg_adr.addItems(["II", "I", "III"])
        adr_grid.addWidget(c_imo_adr, 1, 1)
        adr_grid.addWidget(c_pkg_adr, 1, 0)

        adr_grid.addWidget(QLabel("شرح فنی"), 2, 0, 1, 2)
        txt_tech = QLineEdit("FLAMMABLE LIQUID")
        adr_grid.addWidget(txt_tech, 3, 0, 1, 2)

        adr_grid.addWidget(QLabel("شماره UN"), 4, 1)
        adr_grid.addWidget(QLabel("نام حمل صحیح"), 4, 0)
        adr_grid.addWidget(QLineEdit("1263"), 5, 1)
        adr_grid.addWidget(QLineEdit("PAINT / FLAMMABLE"), 5, 0)
        adr_layout.addLayout(adr_grid)

        btn_msds = QPushButton("📥 دریافت فایل MSDS")
        btn_msds.setStyleSheet("background-color: #F0FDF4; color: #16A34A; border: 1px solid #BBF7D0; border-radius: 5px; padding: 6px;")
        adr_layout.addWidget(btn_msds)
        bottom_layout.addWidget(card_adr, stretch=3)

        # ۴.۲ قیمت هدف مشتری
        card_price = QFrame()
        card_price.setProperty("class", "card")
        pr_layout = QVBoxLayout(card_price)
        pr_layout.addWidget(QLabel("<b>🎯 قیمت هدف مشتری</b>"))
        
        pr_grid = QGridLayout()
        pr_grid.addWidget(QLabel("مبلغ هدف *"), 0, 1)
        pr_grid.addWidget(QLabel("ارز *"), 0, 0)
        pr_grid.addWidget(QLineEdit("1,000"), 1, 1)
        c_pcurr = QComboBox()
        c_pcurr.addItems(["USD", "EUR", "IRR"])
        pr_grid.addWidget(c_pcurr, 1, 0)
        pr_layout.addLayout(pr_grid)

        pr_layout.addWidget(QLabel("شرح / منبع قیمت"))
        txt_pr_desc = QLineEdit("قیمت از شرکت لاین تایید شد.")
        pr_layout.addWidget(txt_pr_desc)
        pr_layout.addStretch()
        bottom_layout.addWidget(card_price, stretch=3)

        # ۴.۳ پیوست اسناد
        card_docs = QFrame()
        card_docs.setProperty("class", "card")
        doc_layout = QVBoxLayout(card_docs)
        doc_layout.addWidget(QLabel("<b>📎 پیوست اسناد</b>"))

        h_badges = QHBoxLayout()
        for doc_badge in ["ثبت سفارش", "Proforma", "Packing List", "Invoice"]:
            b = QPushButton(f"✓ {doc_badge}\nآپلود شد")
            b.setStyleSheet("background-color: #F0FDF4; color: #16A34A; border: 1px solid #BBF7D0; border-radius: 5px; font-size: 10px; padding: 4px;")
            h_badges.addWidget(b)
        doc_layout.addLayout(h_badges)

        t_docs = QTableWidget(3, 5)
        t_docs.setHorizontalHeaderLabels(["نام سند", "نام فایل", "تاریخ بارگذاری", "حجم", "عملیات"])
        t_docs.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        t_docs.setFixedHeight(85)
        doc_samples = [
            ["مجوز MSDS", "MSDS_1263.pdf", "1404/04/28 10:45", "1.2 MB", "👁️ 🗑️"],
            ["Certificate of Origin", "CO_Invoice.pdf", "1404/04/28 10:46", "890 KB", "👁️ 🗑️"],
            ["بارنامه (B/L)", "BL_Draft.pdf", "1404/04/28 10:47", "1.4 MB", "👁️ 🗑️"]
        ]
        for r, ds in enumerate(doc_samples):
            for c, val in enumerate(ds):
                it = QTableWidgetItem(val)
                it.setTextAlignment(Qt.AlignCenter)
                t_docs.setItem(r, c, it)
        doc_layout.addWidget(t_docs)
        bottom_layout.addWidget(card_docs, stretch=4)

        scroll_layout.addLayout(bottom_layout)
        scroll.setWidget(scroll_content)
        main_content_area.addWidget(scroll, stretch=8)

        # ---------------------------------------------------------
        # ۴. پنل سمت چپ: خلاصه پرونده (Live Summary)
        # ---------------------------------------------------------
        summary_panel = QFrame()
        summary_panel.setFixedWidth(230)
        summary_panel.setStyleSheet("background-color: #FFFFFF; border-radius: 8px; border: 1px solid #E2E8F0;")
        sp_layout = QVBoxLayout(summary_panel)
        sp_layout.setContentsMargins(12, 12, 12, 12)
        sp_layout.setSpacing(10)

        sp_layout.addWidget(QLabel("<b>ℹ️ خلاصه پرونده</b>"))

        self.lbl_sum_file = QLabel("شماره پرونده:\n<b>SF-1404-00387</b>")
        self.lbl_sum_inq = QLabel("شماره استعلام:\n<b>INQ-1404-0128</b>")
        self.lbl_sum_cust = QLabel("مشتری:\n<b>شرکت پیشرو تجارت پارس</b>")
        self.lbl_sum_op = QLabel("نوع عملیات:\n<b>صادرات</b>")
        self.lbl_sum_term = QLabel("نوع حمل:\n<b>دریایی (FCL)</b>")
        self.lbl_sum_route = QLabel("مبدا / مقصد:\n<b>بندرعباس - آنتورپ</b>")
        self.lbl_sum_agent = QLabel("مسئول پرونده:\n<b>علی محمدی</b>")
        self.lbl_sum_date = QLabel("تاریخ ایجاد:\n<b>1404/04/28 - 11:35</b>")
        self.lbl_sum_stat = QLabel("وضعیت:\n<span style='color:#EAB308;'>● در حال ثبت</span>")

        for lbl in [self.lbl_sum_file, self.lbl_sum_inq, self.lbl_sum_cust, self.lbl_sum_op, 
                    self.lbl_sum_term, self.lbl_sum_route, self.lbl_sum_agent, self.lbl_sum_date, self.lbl_sum_stat]:
            lbl.setStyleSheet("color: #475569; font-size: 11px; line-height: 140%;")
            sp_layout.addWidget(lbl)

        sp_layout.addStretch()
        main_content_area.addWidget(summary_panel, stretch=2)

        ws_layout.addLayout(main_content_area)
        root_layout.addWidget(workspace)

    # ---------------------------------------------------------
    # متدهای عملیاتی و ایونت‌ها
    # ---------------------------------------------------------
    def search_customer(self):
        code = self.txt_cust_code.text().strip()
        data = self.viewmodel.find_customer(code)
        if data:
            self.txt_cust_name.setText(data["name"])
            self.txt_owner.setText(data["owner"])
            self.lbl_sum_cust.setText(f"مشتری:\n<b>{data['name']}</b>")
            QMessageBox.information(self, "مستردیتا", f"مشتری شناسایی شد: {data['name']}")
        else:
            QMessageBox.warning(self, "خطا", "کد مشتری در سیستم یافت نشد.")

    def add_table_row(self):
        r = self.table_dims.rowCount()
        self.table_dims.insertRow(r)
        defaults = [str(r + 1), "کارتن", "50", "30", "20", "1", "عدد", "0.030", "0.030", "10.00", "5.00"]
        for c, val in enumerate(defaults):
            it = QTableWidgetItem(val)
            it.setTextAlignment(Qt.AlignCenter)
            self.table_dims.setItem(r, c, it)

    def delete_table_row(self):
        cur = self.table_dims.currentRow()
        if cur >= 0:
            self.table_dims.removeRow(cur)

    def save_case(self):
        payload = {
            "file_number": "SF-1404-00387",
            "customer_name": self.txt_cust_name.text(),
            "customer_code": self.txt_cust_code.text(),
            "origin_dest": "بندرعباس - آنتورپ"
        }
        success, msg = self.viewmodel.submit_record(payload)
        if success:
            QMessageBox.information(self, "موفقیت", msg)
        else:
            QMessageBox.warning(self, "خطا", msg)
