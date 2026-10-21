# -*- coding: utf-8 -*-
"""
DDV ERP - Integrated Management Dashboard (DG-MAIN)
Fully matched with UI design & official module list from 'کد اجرای داشبوردها2.pdf'
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QFrame, QScrollArea, QGridLayout, QLineEdit,
    QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPainter, QColor, QPen, QBrush

class DonutChartWidget(QWidget):
    """ویجت سفارشی رسم نمودار دایره‌ای وسط‌خالی وضعیت پرونده‌ها مطابق تصویر"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(180, 180)
        self.segments = [
            (QColor("#0284C7"), 214),  # جدید
            (QColor("#F59E0B"), 156),  # در حال بررسی
            (QColor("#3B82F6"), 412),  # در حال اجرا
            (QColor("#A855F7"), 128),  # در انتظار اسناد
            (QColor("#8B5CF6"), 98),   # در انتظار پرداخت
            (QColor("#10B981"), 184),  # تکمیل شده
            (QColor("#EF4444"), 56)    # بسته شده
        ]
        self.total = sum(s[1] for s in self.segments)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(15, 15, -15, -15)
        start_angle = 90 * 16
        
        for color, val in self.segments:
            span_angle = int((val / self.total) * 360 * 16)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawPie(rect, start_angle, span_angle)
            start_angle += span_angle
            
        # رسم دایره خالی سفید وسط دونات
        inner_rect = rect.adjusted(38, 38, -38, -38)
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawEllipse(inner_rect)
        
        # نوشتن متن مرکزی
        painter.setPen(QPen(QColor("#0F172A")))
        painter.setFont(QFont("Tahoma", 12, QFont.Bold))
        painter.drawText(inner_rect.adjusted(0, -10, 0, -10), Qt.AlignCenter, "1,248")
        painter.setFont(QFont("Tahoma", 8))
        painter.setPen(QPen(QColor("#64748B")))
        painter.drawText(inner_rect.adjusted(0, 16, 0, 16), Qt.AlignCenter, "پرونده")

class LineChartWidget(QWidget):
    """ویجت رسم نمودار روند درآمد و هزینه مطابق با تصویر"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(160)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        
        # خطوط شبکه افقی
        painter.setPen(QPen(QColor("#F1F5F9"), 1))
        for y_step in range(20, h - 30, 25):
            painter.drawLine(40, y_step, w - 20, y_step)

        # محور زمان
        months = ["آذر", "دی", "بهمن", "اسفند", "فروردین", "اردیبهشت"]
        x_coords = [int(40 + i * (w - 70) / (len(months) - 1)) for i in range(len(months))]
        
        painter.setFont(QFont("Tahoma", 8))
        painter.setPen(QPen(QColor("#64748B")))
        for idx, m in enumerate(months):
            painter.drawText(x_coords[idx] - 15, h - 8, m)

        # نقاط داده: درآمد (سبز) و هزینه (قرمز)
        income_pts = [h - 45, h - 70, h - 85, h - 105, h - 125, h - 145]
        expense_pts = [h - 38, h - 55, h - 68, h - 80, h - 95, h - 110]

        # رسم خط سبز درآمد
        painter.setPen(QPen(QColor("#22C55E"), 2))
        for i in range(len(x_coords) - 1):
            painter.drawLine(x_coords[i], income_pts[i], x_coords[i+1], income_pts[i+1])
        painter.setBrush(QBrush(QColor("#22C55E")))
        for i in range(len(x_coords)):
            painter.drawEllipse(x_coords[i] - 3, income_pts[i] - 3, 6, 6)

        # رسم خط قرمز هزینه
        painter.setPen(QPen(QColor("#EF4444"), 2))
        for i in range(len(x_coords) - 1):
            painter.drawLine(x_coords[i], expense_pts[i], x_coords[i+1], expense_pts[i+1])
        painter.setBrush(QBrush(QColor("#EF4444")))
        for i in range(len(x_coords)):
            painter.drawEllipse(x_coords[i] - 3, expense_pts[i] - 3, 6, 6)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("D.D.Vala ERP - سیستم مدیریت یکپارچه حمل و نقل بین‌المللی")
        self.resize(1440, 920)
        self.setLayoutDirection(Qt.RightToLeft)

        # اعمال استایل جامع مطابق الگوی مدرن تصویر
        self.setStyleSheet("""
            QWidget {
                font-family: 'Tahoma', 'Segoe UI', Arial;
                background-color: #F8FAFC;
                color: #0F172A;
            }
            .sidebar {
                background-color: #0B192C;
                color: #FFFFFF;
                border: none;
            }
            .sidebar-btn {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                text-align: right;
                padding-right: 12px;
                padding-left: 10px;
                font-size: 11px;
                height: 34px;
                border-radius: 6px;
            }
            .sidebar-btn:hover {
                background-color: #1E293B;
                color: #F8FAFC;
            }
            .sidebar-btn-active {
                background-color: #1D4ED8;
                color: #FFFFFF;
                font-weight: bold;
                border-radius: 6px;
                text-align: right;
                padding-right: 12px;
                height: 36px;
                font-size: 11.5px;
            }
            .card {
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 1px solid #E2E8F0;
            }
            QScrollBar:vertical {
                border: none;
                background: #0B192C;
                width: 5px;
            }
            QScrollBar::handle:vertical {
                background: #334155;
                min-height: 20px;
                border-radius: 2px;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # -----------------------------------------------------------------
        # ۱. ساخت سایدبار با ترتیب دقیق فایل PDF مرجع
        # -----------------------------------------------------------------
        sidebar_frame = QFrame()
        sidebar_frame.setProperty("class", "sidebar")
        sidebar_frame.setFixedWidth(240)
        sb_layout = QVBoxLayout(sidebar_frame)
        sb_layout.setContentsMargins(10, 15, 10, 10)
        sb_layout.setSpacing(4)

        # سربرگ لوگو و برند D.D.Vala
        lbl_logo = QLabel("🌐 D.D.Vala")
        lbl_logo.setFont(QFont("Tahoma", 15, QFont.Bold))
        lbl_logo.setStyleSheet("color: #E2B93B; margin-top: 5px;")
        lbl_logo.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(lbl_logo)

        lbl_sublogo = QLabel("حمل و نقل بین‌المللی")
        lbl_sublogo.setFont(QFont("Tahoma", 8))
        lbl_sublogo.setStyleSheet("color: #94A3B8; margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid #1E293B;")
        lbl_sublogo.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(lbl_sublogo)

        # دکمه داشبورد اصلی (DG-MAIN) فعال
        btn_main = QPushButton("📊  داشبورد اصلی")
        btn_main.setProperty("class", "sidebar-btn-active")
        btn_main.setCursor(Qt.PointingHandCursor)
        sb_layout.addWidget(btn_main)

        # اسکرول سایدبار برای پوشش تمام سرفصل‌ها
        sb_scroll = QScrollArea()
        sb_scroll.setWidgetResizable(True)
        sb_scroll.setFrameShape(QFrame.NoFrame)
        sb_scroll.setStyleSheet("background-color: transparent;")
        
        sb_scroll_widget = QWidget()
        sb_scroll_widget.setStyleSheet("background-color: transparent;")
        sb_items_layout = QVBoxLayout(sb_scroll_widget)
        sb_items_layout.setContentsMargins(0, 5, 0, 0)
        sb_items_layout.setSpacing(2)

        # سرفصل‌های رسمی منطبق با «کد اجرای داشبوردها2.pdf»
        modules_list = [
            ("DG01", "📁  مدیریت ثبت پرونده", False),
            ("DG02", "👥  مدیریت ارتباط با مشتریان (CRM)", False),
            ("DG03", "🤝  مدیریت شرکا و نمایندگان", False),
            ("DG04", "🚚  مدیریت حمل‌ونقل", False),
            ("DG05", "📦  مدیریت کالا", False),
            ("DG06", "🚛  مدیریت ناوگان", False),
            ("DG07", "👨‍✈️  مدیریت رانندگان", False),
            ("DG08", "🛃  مدیریت گمرک و ترخیص", False),
            ("DG09", "📄  مدیریت اسناد و مکاتبات", False),
            ("DG10", "💰  مدیریت مالی و حسابداری", False),
            ("DG11", "🏛️  مدیریت خزانه‌داری", False),
            ("DG12", "💱  مدیریت بانک و ارز", False),
            ("DG13", "📈  مدیریت گزارش‌ها", False),
            ("DG14", "📊  مدیریت هوش تجاری", False),
            ("DG15", "📍  مدیریت رهگیری (Tracking)", False),
            ("DG16", "🔔  مدیریت اعلان‌ها و وظایف", True),  # نشانگر بج دار
            ("DG17", "🔎  مدیریت جستجوگرها", False),
            ("DG18", "🔒  مدیریت دسترسی‌ها", False),
            ("DG19", "⚙️  تنظیمات سیستم", False),
            ("DG20", "🔗  مدیریت ارتباطات خارجی", False),
            ("DG21", "🖥️  مدیریت داشبورد", False)
        ]

        for code, title, has_badge in modules_list:
            btn_row = QFrame()
            btn_row.setStyleSheet("background: transparent;")
            r_lay = QHBoxLayout(btn_row)
            r_lay.setContentsMargins(0, 0, 0, 0)
            
            btn = QPushButton(title)
            btn.setProperty("class", "sidebar-btn")
            btn.setCursor(Qt.PointingHandCursor)
            r_lay.addWidget(btn)

            if has_badge:
                badge = QLabel("12")
                badge.setFixedSize(18, 18)
                badge.setAlignment(Qt.AlignCenter)
                badge.setStyleSheet("background-color: #EF4444; color: white; border-radius: 9px; font-size: 9px; font-weight: bold;")
                r_lay.addWidget(badge)
            else:
                arrow = QLabel("‹")
                arrow.setStyleSheet("color: #475569; font-size: 13px;")
                r_lay.addWidget(arrow)

            sb_items_layout.addWidget(btn_row)

        sb_items_layout.addStretch()
        sb_scroll.setWidget(sb_scroll_widget)
        sb_layout.addWidget(sb_scroll)

        main_layout.addWidget(sidebar_frame)

        # -----------------------------------------------------------------
        # ۲. فضای کاری اصلی و محتوای داشبورد
        # -----------------------------------------------------------------
        workspace = QWidget()
        ws_layout = QVBoxLayout(workspace)
        ws_layout.setContentsMargins(0, 0, 0, 0)
        ws_layout.setSpacing(0)

        # نوار هدر بالای صفحه
        top_bar = QFrame()
        top_bar.setFixedHeight(50)
        top_bar.setStyleSheet("background-color: #FFFFFF; border-bottom: 1px solid #E2E8F0;")
        tb_layout = QHBoxLayout(top_bar)
        tb_layout.setContentsMargins(15, 0, 15, 0)

        # منو همبرگری و سرچ بار
        tb_layout.addWidget(QLabel("☰"))
        txt_search = QLineEdit()
        txt_search.setPlaceholderText("🔍 جستجو در سیستم...")
        txt_search.setFixedSize(260, 30)
        txt_search.setStyleSheet("background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 4px 10px; font-size: 11px;")
        tb_layout.addWidget(txt_search)

        tb_layout.addStretch()

        # پروفایل و اعلان‌های کاربر سمت چپ
        icon_notif = QLabel("🔔 <b>5</b>")
        icon_notif.setStyleSheet("color: #EF4444; font-size: 11px; margin-left: 10px;")
        icon_msg = QLabel("✉️ <b>3</b>")
        icon_msg.setStyleSheet("color: #0284C7; font-size: 11px; margin-left: 10px;")
        icon_lang = QLabel("🌐")
        
        user_info = QLabel("👤 <b>مدیر سیستم</b>  🟢")
        user_info.setStyleSheet("color: #0F172A; font-size: 11.5px; padding-left: 10px;")

        tb_layout.addWidget(icon_notif)
        tb_layout.addWidget(icon_msg)
        tb_layout.addWidget(icon_lang)
        tb_layout.addWidget(user_info)
        ws_layout.addWidget(top_bar)

        # بخش محتوای اسکرول‌پذیر اصلی
        scroll_content = QScrollArea()
        scroll_content.setWidgetResizable(True)
        scroll_content.setFrameShape(QFrame.NoFrame)
        dash_body = QWidget()
        dash_body_layout = QVBoxLayout(dash_body)
        dash_body_layout.setContentsMargins(15, 12, 15, 15)
        dash_body_layout.setSpacing(12)

        # پیام خوش‌آمدگویی
        w_greet = QHBoxLayout()
        lbl_welcome = QLabel("<b>خوش آمدید، مدیر سیستم</b>")
        lbl_welcome.setFont(QFont("Tahoma", 12))
        lbl_last_login = QLabel("آخرین ورود: 1403/03/28 - 10:30")
        lbl_last_login.setStyleSheet("color: #64748B; font-size: 10px;")
        w_greet.addWidget(lbl_welcome)
        w_greet.addStretch()
        w_greet.addWidget(lbl_last_login)
        dash_body_layout.addLayout(w_greet)

        # -------------------------------------------------------------
        # کارت‌های ۵‌گانه شاخص‌های کلیدی (KPI Cards)
        # -------------------------------------------------------------
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(10)

        kpis = [
            ("تعداد پرونده‌ها", "1,248", "▲ 2.3 % نسبت به ماه قبل", "#0284C7", "📁"),
            ("درآمد کل (ریال)", "1,245.8\nمیلیارد", "▲ 18.7 % نسبت به ماه قبل", "#16A34A", "💲"),
            ("هزینه کل (ریال)", "896.4\nمیلیارد", "▲ 6.2 % نسبت به ماه قبل", "#EA580C", "➖"),
            ("سود خالص (ریال)", "349.4\nمیلیارد", "▲ 24.8 % نسبت به ماه قبل", "#7C3AED", "📈"),
            ("نرخ دلار (تومان)", "59,850", "▲ 1.2 % نسبت به روز قبل", "#0891B2", "💵"),
        ]

        for title, val, diff, bg_color, icon_sym in kpis:
            card = QFrame()
            card.setFixedHeight(105)
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: {bg_color};
                    border-radius: 8px;
                    color: white;
                    padding: 8px;
                }}
            """)
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(8, 6, 8, 6)

            top_h = QHBoxLayout()
            lbl_t = QLabel(title)
            lbl_t.setStyleSheet("font-size: 10.5px; color: #FFFFFF;")
            lbl_ic = QLabel(icon_sym)
            lbl_ic.setStyleSheet("font-size: 14px; background: rgba(255,255,255,0.2); border-radius: 12px; padding: 2px 6px;")
            top_h.addWidget(lbl_t)
            top_h.addStretch()
            top_h.addWidget(lbl_ic)
            c_lay.addLayout(top_h)

            lbl_v = QLabel(val)
            lbl_v.setFont(QFont("Tahoma", 12, QFont.Bold))
            lbl_v.setAlignment(Qt.AlignCenter)
            c_lay.addWidget(lbl_v)

            lbl_d = QLabel(diff)
            lbl_d.setStyleSheet("font-size: 8.5px; color: rgba(255,255,255,0.85);")
            lbl_d.setAlignment(Qt.AlignCenter)
            c_lay.addWidget(lbl_d)

            kpi_layout.addWidget(card)

        dash_body_layout.addLayout(kpi_layout)

        # -------------------------------------------------------------
        # بخش میانی (۳ کارت نمودار و گزارشات زنده)
        # -------------------------------------------------------------
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(10)

        # ۱. آخرین فعالیت‌ها (سمت راست)
        card_acts = QFrame()
        card_acts.setProperty("class", "card")
        act_lay = QVBoxLayout(card_acts)
        act_lay.setContentsMargins(12, 12, 12, 12)
        act_lay.addWidget(QLabel("<b>📋 آخرین فعالیت‌ها</b>"))

        acts_data = [
            ("📁", "پرونده جدید شماره 1403/03/28-1403 ایجاد شد", "10:15"),
            ("🚚", "حمل جدید برای پرونده 1403/03/27-1122 ثبت شد", "2 ساعت قبل"),
            ("🧾", "فاکتور شماره 1403/03/256 صادر شد", "3 ساعت قبل"),
            ("💳", "پرداخت به مبلغ 2,500,000,000 ریال ثبت شد", "4 ساعت قبل"),
            ("📍", "موقعیت جدید برای حمل TRK-1403-221 ثبت شد", "5 ساعت قبل")
        ]
        for ic, text, time_str in acts_data:
            r = QHBoxLayout()
            r.addWidget(QLabel(ic))
            lbl_tx = QLabel(text)
            lbl_tx.setStyleSheet("font-size: 10px; color: #1E293B;")
            r.addWidget(lbl_tx)
            r.addStretch()
            lbl_tm = QLabel(time_str)
            lbl_tm.setStyleSheet("font-size: 9px; color: #94A3B8;")
            r.addWidget(lbl_tm)
            act_lay.addLayout(r)

        act_lay.addStretch()
        btn_all_acts = QPushButton("مشاهده همه فعالیت‌ها ›")
        btn_all_acts.setStyleSheet("color: #0284C7; border: none; text-align: left; font-size: 10px; font-weight: bold;")
        act_lay.addWidget(btn_all_acts)
        mid_layout.addWidget(card_acts, stretch=3)

        # ۲. وضعیت پرونده‌ها (وسط - نمودار دونات)
        card_donut = QFrame()
        card_donut.setProperty("class", "card")
        dn_lay = QVBoxLayout(card_donut)
        dn_lay.setContentsMargins(12, 12, 12, 12)
        dn_lay.addWidget(QLabel("<b>وضعیت پرونده‌ها</b>"))

        dn_content = QHBoxLayout()
        dn_content.addWidget(DonutChartWidget())
        
        # لجند و آمار
        legend_lay = QVBoxLayout()
        legend_lay.setSpacing(4)
        items_legend = [
            ("#0284C7", "جدید", "214"),
            ("#F59E0B", "در حال بررسی", "156"),
            ("#3B82F6", "در حال اجرا", "412"),
            ("#A855F7", "در انتظار اسناد", "128"),
            ("#8B5CF6", "در انتظار پرداخت", "98"),
            ("#10B981", "تکمیل شده", "184"),
            ("#EF4444", "بسته شده", "56")
        ]
        for col, title, cnt in items_legend:
            h = QHBoxLayout()
            dot = QLabel("■")
            dot.setStyleSheet(f"color: {col}; font-size: 12px;")
            h.addWidget(dot)
            h.addWidget(QLabel(title))
            h.addStretch()
            h.addWidget(QLabel(f"<b>{cnt}</b>"))
            legend_lay.addLayout(h)
        dn_content.addLayout(legend_lay)
        dn_lay.addLayout(dn_content)

        btn_all_files = QPushButton("مشاهده همه پرونده‌ها ›")
        btn_all_files.setStyleSheet("color: #0284C7; border: none; text-align: left; font-size: 10px; font-weight: bold;")
        dn_lay.addWidget(btn_all_files)
        mid_layout.addWidget(card_donut, stretch=3)

        # ۳. نمودار درآمد و هزینه (سمت چپ)
        card_trend = QFrame()
        card_trend.setProperty("class", "card")
        tr_lay = QVBoxLayout(card_trend)
        tr_lay.setContentsMargins(12, 12, 12, 12)
        
        tr_header = QHBoxLayout()
        tr_header.addWidget(QLabel("<b>نمودار درآمد و هزینه</b>"))
        tr_header.addStretch()
        tr_header.addWidget(QLabel("<span style='color:#10B981;'>— درآمد</span>  <span style='color:#EF4444;'>— هزینه</span>"))
        tr_lay.addLayout(tr_header)

        tr_lay.addWidget(LineChartWidget())
        mid_layout.addWidget(card_trend, stretch=4)

        dash_body_layout.addLayout(mid_layout)

        # -------------------------------------------------------------
        # بخش پایینی (۴ باکس وضعیت عملیاتی)
        # -------------------------------------------------------------
        bot_layout = QHBoxLayout()
        bot_layout.setSpacing(10)

        # وضعیت حمل‌ها
        c_ship = QFrame()
        c_ship.setProperty("class", "card")
        cs_lay = QVBoxLayout(c_ship)
        cs_lay.addWidget(QLabel("🚚 <b>وضعیت حمل‌ها</b>"))
        for s_title, s_val in [("حمل دریایی", "78"), ("حمل در انتظار", "23"), ("حمل تکمیل شده", "156"), ("حمل لغو شده", "5")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(s_title))
            row.addStretch()
            badge = QLabel(s_val)
            badge.setStyleSheet("background-color: #F1F5F9; border-radius: 4px; padding: 2px 8px; font-weight: bold;")
            row.addWidget(badge)
            cs_lay.addLayout(row)
        btn_s = QPushButton("مشاهده همه حمل‌ها ›")
        btn_s.setStyleSheet("color: #0284C7; border: none; font-size: 9.5px; text-align: left;")
        cs_lay.addWidget(btn_s)
        bot_layout.addWidget(c_ship)

        # وضعیت ترخیص
        c_cust = QFrame()
        c_cust.setProperty("class", "card")
        cc_lay = QVBoxLayout(c_cust)
        cc_lay.addWidget(QLabel("🛃 <b>وضعیت ترخیص</b>"))
        for c_title, c_val in [("در حال ترخیص", "42"), ("در انتظار مدارک", "18"), ("ترخیص شده", "97"), ("رد شده", "3")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(c_title))
            row.addStretch()
            badge = QLabel(c_val)
            badge.setStyleSheet("background-color: #F1F5F9; border-radius: 4px; padding: 2px 8px; font-weight: bold;")
            row.addWidget(badge)
            cc_lay.addLayout(row)
        btn_c = QPushButton("مشاهده همه اظهارنامه‌ها ›")
        btn_c.setStyleSheet("color: #0284C7; border: none; font-size: 9.5px; text-align: left;")
        cc_lay.addWidget(btn_c)
        bot_layout.addWidget(c_cust)

        # وضعیت اسناد
        c_doc = QFrame()
        c_doc.setProperty("class", "card")
        cd_lay = QVBoxLayout(c_doc)
        cd_lay.addWidget(QLabel("📄 <b>وضعیت اسناد</b>"))
        for d_title, d_val in [("اسناد کامل", "312"), ("اسناد ناقص", "128"), ("در انتظار دریافت", "85"), ("منقضی شده", "12")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(d_title))
            row.addStretch()
            badge = QLabel(d_val)
            badge.setStyleSheet("background-color: #F1F5F9; border-radius: 4px; padding: 2px 8px; font-weight: bold;")
            row.addWidget(badge)
            cd_lay.addLayout(row)
        btn_d = QPushButton("مشاهده همه اسناد ›")
        btn_d.setStyleSheet("color: #0284C7; border: none; font-size: 9.5px; text-align: left;")
        cd_lay.addWidget(btn_d)
        bot_layout.addWidget(c_doc)

        # وضعیت صندوق‌ها
        c_box = QFrame()
        c_box.setProperty("class", "card")
        cb_lay = QVBoxLayout(c_box)
        cb_lay.addWidget(QLabel("🏛️ <b>صندوق‌ها و ارزها</b>"))
        for b_title, b_val in [("صندوق ریالی", "18,450,000,000"), ("صندوق ارزی", "285,650 USD"), ("صندوق یورو", "125,300 EUR"), ("صندوق درهم", "92,150 AED")]:
            row = QHBoxLayout()
            row.addWidget(QLabel(b_title))
            row.addStretch()
            lbl_bval = QLabel(b_val)
            lbl_bval.setStyleSheet("font-weight: bold; font-size: 10px; color: #0F172A;")
            row.addWidget(lbl_bval)
            cb_lay.addLayout(row)
        btn_b = QPushButton("مشاهده همه صندوق‌ها ›")
        btn_b.setStyleSheet("color: #0284C7; border: none; font-size: 9.5px; text-align: left;")
        cb_lay.addWidget(btn_b)
        bot_layout.addWidget(c_box)

        dash_body_layout.addLayout(bot_layout)

        # فوتر سیستم
        footer_layout = QHBoxLayout()
        lbl_version = QLabel("D.D.Vala ERP - Version 1.0.0")
        lbl_version.setStyleSheet("color: #94A3B8; font-size: 9px;")
        lbl_copy = QLabel("کلیه حقوق محفوظ است ۱۴۰۳")
        lbl_copy.setStyleSheet("color: #94A3B8; font-size: 9px;")
        footer_layout.addWidget(lbl_version)
        footer_layout.addStretch()
        footer_layout.addWidget(lbl_copy)
        dash_body_layout.addLayout(footer_layout)

        scroll_content.setWidget(dash_body)
        ws_layout.addWidget(scroll_content)
        main_layout.addWidget(workspace)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
