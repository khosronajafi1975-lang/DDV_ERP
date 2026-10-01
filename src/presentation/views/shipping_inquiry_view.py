# -*- coding: utf-8 -*-
"""
DDV_ERP - Shipping Inquiry & File Registration View (DG01)
طراحی شده بر اساس الگوی رسمی نگار ترابر زرین
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QCheckBox, QFrame, QScrollArea, QDateEdit, QTextEdit, QSizePolicy,
    QAbstractItemView
)
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont, QColor, QIcon


class SectionCard(QFrame):
    """کارت کانتینر استاندارد با حاشیه، سایه ملایم و هدر مشخص"""
    def __init__(self, title: str, icon_text: str = "📄", parent=None):
        super().__init__(parent)
        self.setObjectName("SectionCard")
        self.setStyleSheet("""
            #SectionCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-bottom: 12px;
            }
        """)
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(16, 14, 16, 16)
        self.main_layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        self.title_lbl = QLabel(f"{icon_text}  {title}")
        self.title_lbl.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #1E293B;
        """)
        header_layout.addWidget(self.title_lbl)
        header_layout.addStretch()
        
        self.main_layout.addLayout(header_layout)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("color: #F1F5F9; background-color: #F1F5F9; max-height: 1px;")
        self.main_layout.addWidget(divider)

    def add_layout(self, layout):
        self.main_layout.addLayout(layout)


class ShippingInquiryView(QWidget):
    """ویو کامل ثبت استعلام و پرونده حمل بر اساس طرح داشبورد"""
    
    inquiry_saved = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()

    def _init_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # --- ۱. نوار ابزار و هدر بالای صفحه ---
        top_bar = self._build_top_bar()
        root_layout.addWidget(top_bar)

        # --- ۲. بدنه اصلی (اسکرول‌خور) شامل فرم و کارت خلاصه سمت راست ---
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("background-color: #F8FAFC;")

        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(16)

        # ستون سمت چپ: کارت‌های اطلاعاتی فرم (عرض بیشتر)
        form_column = QVBoxLayout()
        form_column.setSpacing(12)
        
        form_column.addWidget(self._build_general_info_card())
        form_column.addWidget(self._build_customer_card())
        form_column.addWidget(self._build_route_card())
        form_column.addWidget(self._build_cargo_info_card())
        form_column.addWidget(self._build_dimensions_table_card())
        form_column.addWidget(self._build_adr_card())
        form_column.addWidget(self._build_attachments_card())
        
        # ستون سمت راست: خلاصه پرونده (عرض ثابت / کمکی)
        summary_column = QVBoxLayout()
        summary_column.addWidget(self._build_summary_card())
        summary_column.addStretch()

        content_layout.addLayout(form_column, stretch=75)
        content_layout.addLayout(summary_column, stretch=25)

        scroll_area.setWidget(content_widget)
        root_layout.addWidget(scroll_area)

        # --- ۳. نوار پایین (Footer) دکمه‌های عملیاتی ---
        bottom_bar = self._build_bottom_bar()
        root_layout.addWidget(bottom_bar)

    # ----------------------------------------------------------------------
    # متدهای ساخت بخش‌های مختلف بر اساس تصاویر
    # ----------------------------------------------------------------------

    def _build_top_bar(self) -> QWidget:
        widget = QFrame()
        widget.setStyleSheet("background-color: #FFFFFF; border-bottom: 1px solid #E2E8F0; padding: 6px 16px;")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(12, 8, 12, 8)

        # سمت راست: عنوان و مسیر
        title_box = QVBoxLayout()
        title_lbl = QLabel("ثبت پرونده حمل (استعلام جدید)")
        title_lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #0F172A;")
        bread_lbl = QLabel("داشبورد  >  مدیریت پرونده‌ها  >  ثبت استعلام جدید")
        bread_lbl.setStyleSheet("font-size: 11px; color: #64748B;")
        title_box.addWidget(title_lbl)
        title_box.addWidget(bread_lbl)
        layout.addLayout(title_box)

        layout.addStretch()

        # سمت چپ: دکمه‌های ذخیره سریع هدر
        btn_save = QPushButton("💾  ذخیره")
        btn_save.setStyleSheet("""
            background-color: #2563EB; color: white; font-weight: bold;
            border-radius: 6px; padding: 8px 16px; font-size: 12px;
        """)
        
        btn_save_next = QPushButton("ذخیره و ادامه")
        btn_save_next.setStyleSheet("""
            background-color: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE;
            border-radius: 6px; padding: 8px 14px; font-size: 12px; font-weight: bold;
        """)

        layout.addWidget(btn_save_next)
        layout.addWidget(btn_save)
        return widget

    def _build_general_info_card(self) -> QWidget:
        card = SectionCard("اطلاعات اصلی و وضعیت پرونده", "📋")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        # ردیف ۱
        grid.addWidget(self._create_field_label("شماره پرونده"), 0, 0)
        txt_file_no = QLineEdit("SF-1404-00387")
        txt_file_no.setReadOnly(True)
        txt_file_no.setStyleSheet("background-color: #F1F5F9; color: #475569;")
        grid.addWidget(txt_file_no, 1, 0)

        grid.addWidget(self._create_field_label("شماره استعلام", required=True), 0, 1)
        grid.addWidget(QLineEdit("INQ-1404-0128"), 1, 1)

        grid.addWidget(self._create_field_label("تاریخ ایجاد"), 0, 2)
        grid.addWidget(QLineEdit(QDate.currentDate().toString("yyyy/MM/dd")), 1, 2)

        grid.addWidget(self._create_field_label("وضعیت پرونده"), 0, 3)
        cb_status = QComboBox()
        cb_status.addItems(["در حال استعلام", "پیش‌فاکتور صادر شده", "تأیید شده", "بایگانی"])
        grid.addWidget(cb_status, 1, 3)

        # ردیف ۲
        grid.addWidget(self._create_field_label("مسئول پرونده", required=True), 2, 0)
        cb_owner = QComboBox()
        cb_owner.addItems(["علی محمدی", "سارا احمدی", "خسرو نجفی"])
        grid.addWidget(cb_owner, 3, 0)

        grid.addWidget(self._create_field_label("کارشناس فروش"), 2, 1)
        cb_sales = QComboBox()
        cb_sales.addItems(["سارا احمدی", "علی محمدی"])
        grid.addWidget(cb_sales, 3, 1)

        grid.addWidget(self._create_field_label("مرحله پرونده"), 2, 2)
        cb_stage = QComboBox()
        cb_stage.addItems(["استعلام اولیه", "بررسی نرخ", "نهایی"])
        grid.addWidget(cb_stage, 3, 2)

        grid.addWidget(self._create_field_label("اولویت"), 2, 3)
        cb_prio = QComboBox()
        cb_prio.addItems(["عادی", "متوسط", "فوری (High)", "بحرانی"])
        grid.addWidget(cb_prio, 3, 3)

        card.add_layout(grid)
        return card

    def _build_customer_card(self) -> QWidget:
        card = SectionCard("اطلاعات مشتری و طرف‌های قرارداد", "👤")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        grid.addWidget(self._create_field_label("کد مشتری", required=True), 0, 0)
        grid.addWidget(QLineEdit("CUS-000245"), 1, 0)

        grid.addWidget(self._create_field_label("نام مشتری", required=True), 0, 1)
        grid.addWidget(QLineEdit("شرکت پیشرو تجارت پارس"), 1, 1)

        grid.addWidget(self._create_field_label("صاحب کالا"), 0, 2)
        grid.addWidget(QLineEdit("مشابه مشتری"), 1, 2)

        grid.addWidget(self._create_field_label("نوع عملیات"), 0, 3)
        cb_op = QComboBox()
        cb_op.addItems(["صادرات", "واردات", "ترانزیت خارجی", "ترانزیت داخلی"])
        grid.addWidget(cb_op, 1, 3)

        card.add_layout(grid)
        return card

    def _build_route_card(self) -> QWidget:
        card = SectionCard("اطلاعات حمل، مسیر و شرایط تجاری", "🚢")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        grid.addWidget(self._create_field_label("نوع حمل", required=True), 0, 0)
        cb_mode = QComboBox()
        cb_mode.addItems(["دریایی (Sea)", "هوایی (Air)", "زمینی (Road)", "ریلی (Rail)", "ترکیبی (Multimodal)"])
        grid.addWidget(cb_mode, 1, 0)

        grid.addWidget(self._create_field_label("رویه حمل"), 0, 1)
        cb_type = QComboBox()
        cb_type.addItems(["FCL (کانتینر دربست)", "LCL (خرده بار)", "فله (Bulk)"])
        grid.addWidget(cb_type, 1, 1)

        grid.addWidget(self._create_field_label("مبدأ حمل (کشور / شهر / بندر)", required=True), 0, 2)
        grid.addWidget(QLineEdit("شانگهای - چین (CNSHA)"), 1, 2)

        grid.addWidget(self._create_field_label("مقصد حمل (کشور / بندر)", required=True), 0, 3)
        grid.addWidget(QLineEdit("بندرعباس - ایران (IRBND)"), 1, 3)

        grid.addWidget(self._create_field_label("شرایط اینکوترمز (Incoterms)", required=True), 2, 0)
        cb_inco = QComboBox()
        cb_inco.addItems(["FOB", "CIF", "CFR", "EXW", "FCA", "DDP", "CPT"])
        grid.addWidget(cb_inco, 3, 0)

        grid.addWidget(self._create_field_label("وسیله حمل پیشنهادی"), 2, 1)
        grid.addWidget(QLineEdit("کشتی کانتینری"), 3, 1)

        card.add_layout(grid)
        return card

    def _build_cargo_info_card(self) -> QWidget:
        card = SectionCard("اطلاعات کالا و جزئیات هزینه‌ها", "📦")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        grid.addWidget(self._create_field_label("کد کالا (HS Code)"), 0, 0)
        grid.addWidget(QLineEdit("3901.20.90"), 1, 0)

        grid.addWidget(self._create_field_label("برند کالا"), 0, 1)
        grid.addWidget(QLineEdit("Lupolen"), 1, 1)

        grid.addWidget(self._create_field_label("نام انگلیسی کالا"), 0, 2)
        grid.addWidget(QLineEdit("Linear Low Density Polyethylene"), 1, 2)

        grid.addWidget(self._create_field_label("شرح کالا (فارسی)", required=True), 0, 3)
        grid.addWidget(QLineEdit("پلی اتیلن سبک خطی"), 1, 3)

        # چک‌باکس‌های خدمات و عملیات
        chk_layout = QHBoxLayout()
        chk_layout.addWidget(QCheckBox("فریت / کرایه حمل"))
        chk_layout.addWidget(QCheckBox("ترخیص گمرکی"))
        chk_layout.addWidget(QCheckBox("بیمه باربری"))
        chk_layout.addWidget(QCheckBox("هزینه‌های مبدا (Local)"))
        chk_layout.addWidget(QCheckBox("کالای خطرناک (ADR)"))
        chk_layout.addWidget(QCheckBox("نیاز به مجوز استاندارد"))
        chk_layout.addStretch()

        grid.addLayout(chk_layout, 2, 0, 1, 4)

        card.add_layout(grid)
        return card

    def _build_dimensions_table_card(self) -> QWidget:
        card = SectionCard("محاسبات ابعاد، تعداد و اوزان (Cargo Dimensions & CBM)", "📐")
        vbox = QVBoxLayout()

        table = QTableWidget(2, 9)
        table.setHorizontalHeaderLabels([
            "ردیف", "نوع بسته", "تعداد بسته", "طول (cm)", "عرض (cm)", "ارتفاع (cm)", "CBM هر واحد", "CBM کل", "وزن کل (kg)"
        ])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setAlternatingRowColors(True)
        table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #E2E8F0;
                gridline-color: #F1F5F9;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #475569;
                font-weight: bold;
                padding: 6px;
                border: 1px solid #E2E8F0;
            }
        """)

        # نمونه داده اولیه
        sample_data = [
            ("1", "کارتن", "50", "20", "20", "2.5", "0.0100", "0.1000", "25.00"),
            ("2", "پالت", "70", "40", "35", "8.0", "0.1120", "0.5600", "40.00"),
        ]
        for row, row_vals in enumerate(sample_data):
            for col, val in enumerate(row_vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                table.setItem(row, col, item)

        vbox.addWidget(table)

        # دکمه افزودن ردیف و باکس جمع کل
        bottom_row = QHBoxLayout()
        btn_add_row = QPushButton("+  افزودن ردیف ابعاد")
        btn_add_row.setStyleSheet("""
            background-color: #F1F5F9; color: #0F172A; border: 1px solid #CBD5E1;
            border-radius: 6px; padding: 6px 14px; font-size: 11px; font-weight: bold;
        """)
        bottom_row.addWidget(btn_add_row)
        bottom_row.addStretch()

        # نمایش کارت‌های خلاصه‌محاسبات زیر جدول
        lbl_cbm = QLabel("حجم کل (CBM): <b>0.6600 m³</b>")
        lbl_net_w = QLabel("وزن خالص: <b>25,000 kg</b>")
        lbl_vol_w = QLabel("وزن حجمی (هوایی): <b>35,200 kg</b>")
        lbl_cbm.setStyleSheet("background: #EFF6FF; padding: 6px 12px; border-radius: 6px; color: #1E40AF;")
        lbl_net_w.setStyleSheet("background: #F0FDF4; padding: 6px 12px; border-radius: 6px; color: #166534;")
        lbl_vol_w.setStyleSheet("background: #FEF3C7; padding: 6px 12px; border-radius: 6px; color: #92400E;")

        bottom_row.addWidget(lbl_cbm)
        bottom_row.addWidget(lbl_net_w)
        bottom_row.addWidget(lbl_vol_w)

        vbox.addLayout(bottom_row)
        card.add_layout(vbox)
        return card

    def _build_adr_card(self) -> QWidget:
        card = SectionCard("جزئیات کالاهای خطرناک (ADR / IMO Regulations)", "⚠️")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        grid.addWidget(self._create_field_label("کلاس IMO"), 0, 0)
        cb_imo = QComboBox()
        cb_imo.addItems(["Class 3 (Flammable Liquids)", "Class 8 (Corrosive)", "Class 9 (Miscellaneous)"])
        grid.addWidget(cb_imo, 1, 0)

        grid.addWidget(self._create_field_label("UN Number"), 0, 1)
        grid.addWidget(QLineEdit("1263"), 1, 1)

        grid.addWidget(self._create_field_label("گروه بسته‌بندی (PG)"), 0, 2)
        cb_pg = QComboBox()
        cb_pg.addItems(["PG I", "PG II", "PG III"])
        grid.addWidget(cb_pg, 1, 2)

        grid.addWidget(self._create_field_label("نام صحیح حمل (PSN)"), 0, 3)
        grid.addWidget(QLineEdit("PAINT / FLAMMABLE LIQUID"), 1, 3)

        card.add_layout(grid)
        return card

    def _build_attachments_card(self) -> QWidget:
        card = SectionCard("پیوست اسناد و مدارک پرونده", "📎")
        layout = QVBoxLayout()

        badges_layout = QHBoxLayout()
        for doc_type in ["📄 ثبت سفارش (PO)", "📋 اینویس (Invoice)", "📦 پکینگ لیست (PL)", "📑 پیش‌فاکتور (PI)", "🛡️ گواهی MSDS"]:
            btn_badge = QPushButton(f"+ {doc_type}")
            btn_badge.setStyleSheet("""
                background-color: #F8FAFC; border: 1px dashed #94A3B8; color: #334155;
                padding: 6px 10px; border-radius: 6px; font-size: 11px;
            """)
            badges_layout.addWidget(btn_badge)
        badges_layout.addStretch()

        layout.addLayout(badges_layout)
        card.add_layout(layout)
        return card

    def _build_summary_card(self) -> QWidget:
        """کارت ثابت خلاصه وضعیت سمت چپ یا راست (بر اساس تصاویر)"""
        frame = QFrame()
        frame.setObjectName("SummaryBox")
        frame.setStyleSheet("""
            #SummaryBox {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 10px;
                padding: 16px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)

        title = QLabel("📊  خلاصه پرونده")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B;")
        layout.addWidget(title)

        # استیکر وضعیت
        status_tag = QLabel("استعلام جاری: SF-1404-00387")
        status_tag.setAlignment(Qt.AlignCenter)
        status_tag.setStyleSheet("""
            background-color: #DBEAFE; color: #1E40AF; font-weight: bold;
            padding: 8px; border-radius: 6px; font-size: 12px;
        """)
        layout.addWidget(status_tag)

        # فیلدهای خلاصه
        fields = [
            ("مشتری:", "شرکت پیشرو تجارت پارس"),
            ("نوع حمل:", "دریایی (FCL)"),
            ("مبدأ:", "شانگهای - چین"),
            ("مقصد:", "بندرعباس - ایران"),
            ("وضعیت:", "🟡 در حال ثبت"),
            ("مسئول:", "علی محمدی"),
            ("تاریخ ایجاد:", "1404/04/28")
        ]

        for k, v in fields:
            row = QHBoxLayout()
            lbl_k = QLabel(k)
            lbl_k.setStyleSheet("color: #64748B; font-size: 11px;")
            lbl_v = QLabel(v)
            lbl_v.setStyleSheet("color: #0F172A; font-weight: bold; font-size: 11px;")
            row.addWidget(lbl_k)
            row.addStretch()
            row.addWidget(lbl_v)
            layout.addLayout(row)

        layout.addStretch()
        return frame

    def _build_bottom_bar(self) -> QWidget:
        widget = QFrame()
        widget.setStyleSheet("background-color: #FFFFFF; border-top: 1px solid #E2E8F0; padding: 10px 16px;")
        layout = QHBoxLayout(widget)

        help_lbl = QLabel("* موارد دارای ستاره قرمز الزامی است.")
        help_lbl.setStyleSheet("color: #EF4444; font-size: 11px;")
        layout.addWidget(help_lbl)

        layout.addStretch()

        btn_cancel = QPushButton("انصراف")
        btn_cancel.setStyleSheet("""
            background-color: #FFFFFF; color: #DC2626; border: 1px solid #FCA5A5;
            border-radius: 6px; padding: 8px 20px; font-weight: bold;
        """)

        btn_save_draft = QPushButton("ذخیره و جدید")
        btn_save_draft.setStyleSheet("""
            background-color: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE;
            border-radius: 6px; padding: 8px 20px; font-weight: bold;
        """)

        btn_save = QPushButton("💾  ذخیره پرونده")
        btn_save.setStyleSheet("""
            background-color: #2563EB; color: #FFFFFF; border-radius: 6px;
            padding: 8px 26px; font-weight: bold; font-size: 12px;
        """)

        layout.addWidget(btn_cancel)
        layout.addWidget(btn_save_draft)
        layout.addWidget(btn_save)
        return widget

    def _create_field_label(self, text: str, required: bool = False) -> QLabel:
        req_mark = "<span style='color:red;'> *</span>" if required else ""
        lbl = QLabel(f"{text}{req_mark}")
        lbl.setStyleSheet("font-size: 11px; font-weight: 500; color: #475569;")
        return lbl
