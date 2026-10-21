# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG14: Business Intelligence (BI) Management Dashboard View
طراحی کاملاً منطبق و دقیق با تصویر مرجع DG-14 (چیدمان راست‌چین RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QProgressBar
)
from PySide6.QtCore import Qt


class BiKpiCard(QFrame):
    """کارت‌های شاخص KPI بالای صفحه (۶ عدد)"""
    def __init__(self, title: str, main_val: str, unit: str, trend: str, is_positive: bool, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(105)
        self.setObjectName("biKpiCard")

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        vbox = QVBoxLayout()
        vbox.setSpacing(2)
        vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; color: #475569; font-weight: 600;")
        vbox.addWidget(lbl_title)

        lbl_val = QLabel(main_val)
        lbl_val.setAlignment(Qt.AlignRight)
        lbl_val.setStyleSheet("font-size: 15px; font-weight: 800; color: #0F172A;")
        vbox.addWidget(lbl_val)

        if unit:
            lbl_unit = QLabel(unit)
            lbl_unit.setAlignment(Qt.AlignRight)
            lbl_unit.setStyleSheet("font-size: 10px; color: #64748B; font-weight: 600;")
            vbox.addWidget(lbl_unit)

        trend_color = "#16A34A" if is_positive else "#DC2626"
        lbl_trend = QLabel(trend)
        lbl_trend.setAlignment(Qt.AlignRight)
        lbl_trend.setStyleSheet(f"font-size: 10px; color: {trend_color}; font-weight: 700;")
        vbox.addWidget(lbl_trend)

        layout.addLayout(vbox, stretch=1)

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setFixedSize(38, 38)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("""
            background-color: #F8FAFC;
            color: #2563EB;
            font-size: 18px;
            border-radius: 8px;
            border: 1px solid #E2E8F0;
        """)
        layout.addWidget(lbl_icon)

        self.setStyleSheet("""
            #biKpiCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)


class BiActionCard(QFrame):
    """کارت‌های ابزار سریع پایین صفحه"""
    def __init__(self, title: str, subtitle: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(100)
        self.setObjectName("biActionCard")
        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignCenter)

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("font-size: 22px; color: #1D4ED8; background: transparent;")
        layout.addWidget(lbl_icon)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet("font-size: 11px; font-weight: 800; color: #0F172A; background: transparent;")
        layout.addWidget(lbl_title)

        lbl_sub = QLabel(subtitle)
        lbl_sub.setAlignment(Qt.AlignCenter)
        lbl_sub.setStyleSheet("font-size: 9px; color: #64748B; background: transparent;")
        layout.addWidget(lbl_sub)

        self.setStyleSheet("""
            #biActionCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
            #biActionCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class DG14BIView(QWidget):
    """ویو کامل داشبورد مدیریت هوش تجاری DG-14"""
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.setLayoutDirection(Qt.RightToLeft)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: #F8FAFC;")

        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(14)

        # ==================== ۱. هدر و فیلتر زمان ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(16)

        # سمت راست هدر: عنوان و مسیر
        center_vbox = QVBoxLayout()
        center_vbox.setSpacing(4)
        center_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        title_row = QHBoxLayout()
        title_row.setDirection(QHBoxLayout.RightToLeft)
        title_row.setSpacing(10)

        lbl_title = QLabel("مدیریت هوش تجاری - DG14")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #0F172A;")
        
        badge_bi = QLabel("مدیریت هوش تجاری (BI)")
        badge_bi.setStyleSheet("background-color: #EFF6FF; color: #1D4ED8; font-size: 10px; font-weight: 700; padding: 2px 8px; border-radius: 4px;")

        title_row.addWidget(lbl_title)
        title_row.addWidget(badge_bi)
        title_row.addStretch()

        lbl_nav = QLabel("داشبورد   ›   مدیریت هوش تجاری   🏠")
        lbl_nav.setStyleSheet("font-size: 11px; color: #64748B; font-weight: 600;")

        center_vbox.addLayout(title_row)
        center_vbox.addWidget(lbl_nav)

        # نوار اعلان اطلاعاتی
        info_strip = QFrame()
        info_strip.setStyleSheet("background-color: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px;")
        isl = QHBoxLayout(info_strip)
        isl.setDirection(QHBoxLayout.RightToLeft)
        isl.setContentsMargins(10, 5, 10, 5)
        isl.setSpacing(6)
        lbl_i = QLabel("ℹ️")
        lbl_inf = QLabel("تحلیل داده‌های کلیدی کسب و کار، شناسایی روندها، پیش‌بینی شاخص‌ها و ارائه بینش‌های مدیریتی.")
        lbl_inf.setStyleSheet("font-size: 10px; color: #1E3A8A; font-weight: 600; background: transparent;")
        isl.addWidget(lbl_i)
        isl.addWidget(lbl_inf, stretch=1)
        center_vbox.addWidget(info_strip)

        header_layout.addLayout(center_vbox, stretch=1)

        # وسط هدر: فیلتر بازه زمانی
        date_filter_box = QFrame()
        date_filter_box.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px;")
        df_layout = QVBoxLayout(date_filter_box)
        df_layout.setContentsMargins(12, 8, 12, 8)
        df_layout.setSpacing(2)

        lbl_df_title = QLabel("دوره تحلیل")
        lbl_df_title.setStyleSheet("font-size: 10px; color: #64748B; font-weight: 600;")
        
        lbl_df_val = QLabel("📅  1404/01/01 - 1404/04/20  ▼")
        lbl_df_val.setStyleSheet("font-size: 11px; font-weight: 800; color: #0F172A;")

        lbl_df_sub = QLabel("مقایسه با دوره قبل: 1403/12/11 - 1403/11/03")
        lbl_df_sub.setStyleSheet("font-size: 9px; color: #94A3B8;")

        df_layout.addWidget(lbl_df_title)
        df_layout.addWidget(lbl_df_val)
        df_layout.addWidget(lbl_df_sub)
        header_layout.addWidget(date_filter_box)

        # سمت چپ هدر: آیکون گرافیکی BI
        left_icon_box = QFrame()
        left_icon_box.setFixedSize(90, 80)
        left_icon_box.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        lib_l = QVBoxLayout(left_icon_box)
        lib_l.setAlignment(Qt.AlignCenter)
        lbl_ic_bi = QLabel("📈")
        lbl_ic_bi.setStyleSheet("font-size: 32px; background: transparent;")
        lib_l.addWidget(lbl_ic_bi)
        header_layout.addWidget(left_icon_box)

        layout.addWidget(header_container)

        # ==================== ۲. کارت‌های KPI بالا (۶ کارت) ====================
        kpi_layout = QHBoxLayout()
        kpi_layout.setDirection(QHBoxLayout.RightToLeft)
        kpi_layout.setSpacing(10)

        kpis = [
            ("کل درآمد", "245,780,650,000", "ریال", "↑ 12.3% نسبت به دوره قبل", True, "💰"),
            ("کل هزینه‌ها", "167,450,320,000", "ریال", "↑ 8.7% نسبت به دوره قبل", False, "📊"),
            ("سود خالص", "78,330,330,000", "ریال", "↑ 18.2% نسبت به دوره قبل", True, "📈"),
            ("تعداد پرونده‌های فعال", "1,256", "پرونده", "↑ 9.1% نسبت به دوره قبل", True, "📁"),
            ("نرخ موفقیت", "87", "درصد", "↑ 6.2% نسبت به دوره قبل", True, "🎯"),
            ("مشتریان فعال", "356", "مشتری", "↑ 7.3% نسبت به دوره قبل", True, "👤"),
        ]

        for title, val, unit, trend, is_pos, icn in kpis:
            card = BiKpiCard(title, val, unit, trend, is_pos, icn)
            kpi_layout.addWidget(card, stretch=1)

        layout.addLayout(kpi_layout)

        # ==================== ۳. ردیف اول نمودارها (۴ بخش) ====================
        row1_layout = QHBoxLayout()
        row1_layout.setDirection(QHBoxLayout.RightToLeft)
        row1_layout.setSpacing(12)

        # بخش ۱: درآمد به تفکیک نوع حمل
        c1 = QFrame()
        c1.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        c1_l = QVBoxLayout(c1)
        c1_l.setContentsMargins(12, 12, 12, 12)
        lbl_c1_tit = QLabel("درآمد به تفکیک نوع حمل")
        lbl_c1_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        c1_l.addWidget(lbl_c1_tit)
        
        chart_mock1 = QLabel("🍩 [نمودار دایره‌ای سهم درآمدی]\n- حمل دریایی: 38%\n- حمل زمینی: 27%\n- حمل هوایی: 20%\n- حمل ریلی: 10%\n- حمل لنجی: 5%")
        chart_mock1.setStyleSheet("font-size: 10px; color: #475569; background: #F8FAFC; border-radius: 8px; padding: 10px;")
        c1_l.addWidget(chart_mock1)
        
        l_m1 = QLabel("‹  مشاهده گزارش کامل")
        l_m1.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        c1_l.addWidget(l_m1)
        row1_layout.addWidget(c1, stretch=3)

        # بخش ۲: روند درآمد و هزینه (ماهیانه)
        c2 = QFrame()
        c2.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        c2_l = QVBoxLayout(c2)
        c2_l.setContentsMargins(12, 12, 12, 12)
        lbl_c2_tit = QLabel("روند درآمد و هزینه (ماهیانه)")
        lbl_c2_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        c2_l.addWidget(lbl_c2_tit)

        chart_mock2 = QLabel("📈 [نمودار خطی روند چندماهه درآمد و هزینه]")
        chart_mock2.setAlignment(Qt.AlignCenter)
        chart_mock2.setStyleSheet("font-size: 10px; color: #475569; background: #F8FAFC; border-radius: 8px; padding: 20px;")
        c2_l.addWidget(chart_mock2)

        l_m2 = QLabel("‹  مشاهده گزارش کامل")
        l_m2.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        c2_l.addWidget(l_m2)
        row1_layout.addWidget(c2, stretch=4)

        # بخش ۳: سود خالص (ماهیانه)
        c3 = QFrame()
        c3.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        c3_l = QVBoxLayout(c3)
        c3_l.setContentsMargins(12, 12, 12, 12)
        lbl_c3_tit = QLabel("سود خالص (ماهیانه)")
        lbl_c3_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        c3_l.addWidget(lbl_c3_tit)

        chart_mock3 = QLabel("📊 [نمودار میله‌ای سود خالص دوره‌ای]")
        chart_mock3.setAlignment(Qt.AlignCenter)
        chart_mock3.setStyleSheet("font-size: 10px; color: #475569; background: #F8FAFC; border-radius: 8px; padding: 20px;")
        c3_l.addWidget(chart_mock3)

        l_m3 = QLabel("‹  مشاهده گزارش کامل")
        l_m3.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        c3_l.addWidget(l_m3)
        row1_layout.addWidget(c3, stretch=4)

        # بخش ۴: بهترین مشتریان
        c4 = QFrame()
        c4.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        c4_l = QVBoxLayout(c4)
        c4_l.setContentsMargins(12, 12, 12, 12)
        lbl_c4_tit = QLabel("بهترین مشتریان (بر اساس درآمد)")
        lbl_c4_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        c4_l.addWidget(lbl_c4_tit)

        customers = [
            ("1", "شرکت پیشگامان تجارت", "32,580,650,000 ریال"),
            ("2", "صنایع پتروشیمی خلیج فارس", "28,450,320,000 ریال"),
            ("3", "آریا ترابر بین الملل", "22,150,420,000 ریال"),
            ("4", "نگین تجارت", "18,780,330,000 ریال"),
            ("5", "همگامان صنعت شرق", "15,620,160,000 ریال"),
        ]

        for rank, cname, camt in customers:
            rbox = QHBoxLayout()
            rbox.setDirection(QHBoxLayout.RightToLeft)
            rbox.setSpacing(6)
            lbl_rnk = QLabel(rank)
            lbl_rnk.setFixedSize(18, 18)
            lbl_rnk.setAlignment(Qt.AlignCenter)
            lbl_rnk.setStyleSheet("background: #EFF6FF; color: #2563EB; font-size: 9px; font-weight: 800; border-radius: 4px;")
            lbl_nam = QLabel(cname)
            lbl_nam.setStyleSheet("font-size: 10px; font-weight: 600; color: #334155;")
            lbl_val = QLabel(camt)
            lbl_val.setStyleSheet("font-size: 10px; font-weight: 700; color: #0F172A;")

            rbox.addWidget(lbl_rnk)
            rbox.addWidget(lbl_nam, stretch=1)
            rbox.addWidget(lbl_val)
            c4_l.addLayout(rbox)

        l_m4 = QLabel("‹  مشاهده همه")
        l_m4.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        c4_l.addWidget(l_m4)
        row1_layout.addWidget(c4, stretch=3)

        layout.addLayout(row1_layout)

        # ==================== ۴. ردیف دوم تحلیل‌ها ====================
        row2_layout = QHBoxLayout()
        row2_layout.setDirection(QHBoxLayout.RightToLeft)
        row2_layout.setSpacing(12)

        # نرخ تبدیل استعلام
        rc1 = QFrame()
        rc1.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        rc1_l = QVBoxLayout(rc1)
        rc1_l.setContentsMargins(12, 12, 12, 12)
        
        lbl_rc1_tit = QLabel("نرخ تبدیل استعلام به پرونده")
        lbl_rc1_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        rc1_l.addWidget(lbl_rc1_tit)
        
        lbl_rc1_body = QLabel("🎯 [موج گراف گِیج: 64%]\n↑ 5% نسبت به دوره قبل")
        lbl_rc1_body.setStyleSheet("font-size: 10px; color: #475569; background: #F8FAFC; border-radius: 8px; padding: 15px;")
        rc1_l.addWidget(lbl_rc1_body)
        
        lbl_rc1_more = QLabel("‹  مشاهده تحلیل کامل")
        lbl_rc1_more.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        rc1_l.addWidget(lbl_rc1_more)
        row2_layout.addWidget(rc1, stretch=3)

        # وضعیت پرونده‌ها
        rc2 = QFrame()
        rc2.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        rc2_l = QVBoxLayout(rc2)
        rc2_l.setContentsMargins(12, 12, 12, 12)
        
        lbl_rc2_tit = QLabel("وضعیت پرونده‌ها")
        lbl_rc2_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        rc2_l.addWidget(lbl_rc2_tit)

        lbl_rc2_body = QLabel("🍩 [دونات وضعیت]\n- سفارش شده: 342\n- در حال اجرا: 456\n- تحویل گردیده: 312\n- مختومه: 98\n- کنسل شده: 48")
        lbl_rc2_body.setStyleSheet("font-size: 10px; color: #475569; background: #F8FAFC; border-radius: 8px; padding: 10px;")
        rc2_l.addWidget(lbl_rc2_body)

        lbl_rc2_more = QLabel("‹  مشاهده جزئیات")
        lbl_rc2_more.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        rc2_l.addWidget(lbl_rc2_more)
        row2_layout.addWidget(rc2, stretch=3)

        # حاشیه سود به تفکیک نوع حمل
        rc3 = QFrame()
        rc3.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        rc3_l = QVBoxLayout(rc3)
        rc3_l.setContentsMargins(12, 12, 12, 12)
        
        lbl_rc3_tit = QLabel("حاشیه سود به تفکیک نوع حمل")
        lbl_rc3_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        rc3_l.addWidget(lbl_rc3_tit)
        
        margins = [("حمل هوایی", 18.7), ("حمل دریایی", 15.3), ("حمل زمینی", 12.6), ("حمل ریلی", 10.2), ("حمل لنجی", 8.1)]
        for mname, mval in margins:
            mbox = QHBoxLayout()
            mbox.setDirection(QHBoxLayout.RightToLeft)
            lbl_mn = QLabel(mname)
            lbl_mn.setStyleSheet("font-size: 10px; color: #334155;")
            mbox.addWidget(lbl_mn, stretch=1)
            
            pb = QProgressBar()
            pb.setRange(0, 25)
            pb.setValue(int(mval))
            pb.setTextVisible(False)
            pb.setFixedHeight(6)
            pb.setStyleSheet("QProgressBar {background: #F1F5F9; border-radius: 3px;} QProgressBar::chunk {background: #2563EB; border-radius: 3px;}")
            mbox.addWidget(pb, stretch=2)
            
            lbl_mv = QLabel(f"{mval}%")
            lbl_mv.setStyleSheet("font-size: 10px; font-weight: 700;")
            mbox.addWidget(lbl_mv)
            rc3_l.addLayout(mbox)

        lbl_rc3_more = QLabel("‹  مشاهده گزارش کامل")
        lbl_rc3_more.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        rc3_l.addWidget(lbl_rc3_more)
        row2_layout.addWidget(rc3, stretch=4)

        # شاخص‌های کلیدی کسب و کار (KPI)
        rc4 = QFrame()
        rc4.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        rc4_l = QVBoxLayout(rc4)
        rc4_l.setContentsMargins(12, 12, 12, 12)
        
        lbl_rc4_tit = QLabel("شاخص‌های کلیدی کسب و کار (KPI)")
        lbl_rc4_tit.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A;")
        rc4_l.addWidget(lbl_rc4_tit)

        kpis_sub = [
            ("میانگین مدت زمان انجام پرونده", "8.6 روز", "↑ 1.2%"),
            ("میانگین درآمد هر پرونده", "196,200,000 ریال", "↑ 11.4%"),
            ("نرخ بازگشت مشتریان", "64%", "↑ 6%"),
            ("نرخ خطا در اسناد", "2.3%", "↓ 0.8%"),
            ("رضایت مشتریان", "4.6 از 5", "↑ 0.3"),
        ]
        for kt, kv, kp in kpis_sub:
            kbox = QHBoxLayout()
            kbox.setDirection(QHBoxLayout.RightToLeft)
            lbl_kt = QLabel(kt)
            lbl_kt.setStyleSheet("font-size: 10px; color: #475569;")
            kbox.addWidget(lbl_kt, stretch=2)

            lbl_kv = QLabel(kv)
            lbl_kv.setStyleSheet("font-size: 10px; font-weight: 700; color: #0F172A;")
            kbox.addWidget(lbl_kv, stretch=1)

            lbl_kp = QLabel(kp)
            lbl_kp.setStyleSheet("font-size: 10px; font-weight: 700; color: #16A34A;" if "↑" in kp else "font-size: 10px; font-weight: 700; color: #DC2626;")
            kbox.addWidget(lbl_kp)
            rc4_l.addLayout(kbox)

        lbl_rc4_more = QLabel("‹  مشاهده همه KPI ها")
        lbl_rc4_more.setStyleSheet("font-size: 10px; font-weight: 700; color: #2563EB;")
        rc4_l.addWidget(lbl_rc4_more)
        row2_layout.addWidget(rc4, stretch=4)

        layout.addLayout(row2_layout)

        # ==================== ۵. نوار ابزار اکشن‌های پایین صفحه ====================
        actions_layout = QHBoxLayout()
        actions_layout.setDirection(QHBoxLayout.RightToLeft)
        actions_layout.setSpacing(10)

        actions = [
            ("گزارش‌ساز هوشمند", "ایجاد گزارش سفارشی", "📊"),
            ("تحلیل پیش‌بینی", "پیش‌بینی روندها و نتایج", "📈"),
            ("مقایسه دوره‌ها", "تحلیل مقایسه‌ای دوره‌ها", "📅"),
            ("تحلیل سناریو", "شبیه‌سازی سناریوهای مختلف", "🔀"),
            ("نقشه‌های تحلیلی", "تحلیل جغرافیایی داده‌ها", "🗺️"),
            ("دریافت خروجی", "Excel - PDF - PowerPoint", "📤"),
            ("تنظیمات BI", "تنظیم شاخص‌ها و داشبوردها", "⚙️"),
        ]

        for tit, sub, icn in actions:
            card = BiActionCard(tit, sub, icn)
            actions_layout.addWidget(card, stretch=1)

        layout.addLayout(actions_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام مستعار استاندارد
BIManagementDashboardView = DG14BIView
