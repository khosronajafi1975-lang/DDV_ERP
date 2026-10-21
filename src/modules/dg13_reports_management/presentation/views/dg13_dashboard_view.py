# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG13: Reports Management Dashboard View
طراحی کاملاً منطبق و دقیق با تصویر مرجع DG-13 (چیدمان راست‌چین RTL)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton
)
from PySide6.QtCore import Qt


class KpiMetricCard(QFrame):
    """کارت‌های شاخص KPI بالای صفحه (۵ عدد)"""
    def __init__(self, title: str, main_val: str, sub_val: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(95)
        self.setObjectName("kpiMetricCard")

        layout = QHBoxLayout(self)
        layout.setDirection(QHBoxLayout.RightToLeft)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        vbox = QVBoxLayout()
        vbox.setSpacing(3)
        vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignRight)
        lbl_title.setStyleSheet("font-size: 11px; color: #475569; font-weight: 600;")
        vbox.addWidget(lbl_title)

        lbl_val = QLabel(main_val)
        lbl_val.setAlignment(Qt.AlignRight)
        lbl_val.setStyleSheet("font-size: 16px; font-weight: 800; color: #0F172A;")
        vbox.addWidget(lbl_val)

        if sub_val:
            lbl_sub = QLabel(sub_val)
            lbl_sub.setAlignment(Qt.AlignRight)
            lbl_sub.setStyleSheet("font-size: 11px; color: #64748B; font-weight: 600;")
            vbox.addWidget(lbl_sub)

        layout.addLayout(vbox, stretch=1)

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setFixedSize(40, 40)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("""
            background-color: #F8FAFC;
            color: #2563EB;
            font-size: 20px;
            border-radius: 8px;
            border: 1px solid #E2E8F0;
        """)
        layout.addWidget(lbl_icon)

        self.setStyleSheet("""
            #kpiMetricCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)


class ActionBottomCard(QFrame):
    """کارت‌های ابزار سریع پایین صفحه (۷ کارت)"""
    def __init__(self, title: str, subtitle: str, icon_symbol: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(105)
        self.setObjectName("actionBottomCard")
        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignCenter)

        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setAlignment(Qt.AlignCenter)
        lbl_icon.setStyleSheet("font-size: 24px; color: #1D4ED8; background: transparent;")
        layout.addWidget(lbl_icon)

        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet("font-size: 12px; font-weight: 800; color: #0F172A; background: transparent;")
        layout.addWidget(lbl_title)

        lbl_sub = QLabel(subtitle)
        lbl_sub.setAlignment(Qt.AlignCenter)
        lbl_sub.setStyleSheet("font-size: 10px; color: #64748B; background: transparent;")
        layout.addWidget(lbl_sub)

        self.setStyleSheet("""
            #actionBottomCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
            #actionBottomCard:hover {
                border: 1px solid #3B82F6;
                background-color: #F8FAFC;
            }
        """)


class DG13ReportsView(QWidget):
    """ویو کامل داشبورد مدیریت گزارش‌ها DG-13"""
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
        layout.setContentsMargins(28, 20, 28, 28)
        layout.setSpacing(16)

        # ==================== ۱. هدر و اعلان ====================
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setDirection(QHBoxLayout.RightToLeft)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(20)

        # آیکون سمت راست هدر
        icon_box = QFrame()
        icon_box.setFixedSize(70, 70)
        icon_box.setStyleSheet("""
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
        """)
        ib_layout = QVBoxLayout(icon_box)
        ib_layout.setContentsMargins(0, 0, 0, 0)
        lbl_report_icon = QLabel("📑📊")
        lbl_report_icon.setAlignment(Qt.AlignCenter)
        lbl_report_icon.setStyleSheet("font-size: 28px; color: #1D4ED8;")
        ib_layout.addWidget(lbl_report_icon)
        header_layout.addWidget(icon_box)

        # عناوین وسط هدر
        center_vbox = QVBoxLayout()
        center_vbox.setSpacing(4)
        center_vbox.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_title = QLabel("مدیریت گزارش‌ها - DG13")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: #0F172A;")

        lbl_nav = QLabel("داشبورد   ›   مدیریت گزارش‌ها   🏠")
        lbl_nav.setStyleSheet("font-size: 11px; color: #64748B; font-weight: 600;")

        center_vbox.addWidget(lbl_title)
        center_vbox.addWidget(lbl_nav)

        # نوار اعلان آبی اطلاعات
        info_strip = QFrame()
        info_strip.setStyleSheet("""
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 8px;
        """)
        info_strip_layout = QHBoxLayout(info_strip)
        info_strip_layout.setDirection(QHBoxLayout.RightToLeft)
        info_strip_layout.setContentsMargins(12, 6, 12, 6)
        info_strip_layout.setSpacing(8)

        lbl_i = QLabel("ℹ️")
        lbl_i.setStyleSheet("font-size: 14px; background: transparent;")
        lbl_info_text = QLabel("طراحی، تولید و مدیریت گزارش‌های تحلیلی، مالی، عملیاتی، نظارتی و سفارشی در قالب‌های استاندارد.")
        lbl_info_text.setStyleSheet("font-size: 11px; color: #1E3A8A; font-weight: 600; background: transparent;")

        info_strip_layout.addWidget(lbl_i)
        info_strip_layout.addWidget(lbl_info_text, stretch=1)
        center_vbox.addWidget(info_strip)

        header_layout.addLayout(center_vbox, stretch=1)

        # بنر گرافیکی سیستم مانیتورینگ سمت چپ هدر
        left_graphic = QFrame()
        left_graphic.setFixedSize(270, 115)
        left_graphic.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #EFF6FF, stop:1 #DBEAFE);
            border: 1px solid #BFDBFE;
            border-radius: 14px;
        """)
        lg_layout = QVBoxLayout(left_graphic)
        lg_layout.setAlignment(Qt.AlignCenter)
        lg_layout.setSpacing(4)
        lg_icon = QLabel("🖥️ 📊 📈 📋")
        lg_icon.setAlignment(Qt.AlignCenter)
        lg_icon.setStyleSheet("font-size: 26px; background: transparent;")
        lg_text = QLabel("BI & Advanced Analytics")
        lg_text.setAlignment(Qt.AlignCenter)
        lg_text.setStyleSheet("font-size: 11px; font-weight: 800; color: #1E40AF; background: transparent;")
        lg_layout.addWidget(lg_icon)
        lg_layout.addWidget(lg_text)
        header_layout.addWidget(left_graphic)

        layout.addWidget(header_container)

        # ==================== ۲. کارت‌های KPI بالا (۵ کارت افقی) ====================
        kpi_layout = QHBoxLayout()
        kpi_layout.setDirection(QHBoxLayout.RightToLeft)
        kpi_layout.setSpacing(12)

        kpis = [
            ("تعداد گزارش‌های اجرا شده", "22", "امروز", "📥"),
            ("آخرین به‌روزرسانی داده‌ها", "1404/04/20", "10:15", "⌛"),
            ("گزارش‌های زمان‌بندی شده", "34", "گزارش", "📅"),
            ("گزارش‌های سفارشی", "48", "گزارش", "👤"),
            ("گزارش‌های استاندارد", "126", "گزارش", "📋"),
        ]

        for title, main_v, sub_v, icn in kpis:
            card = KpiMetricCard(title, main_v, sub_v, icn)
            kpi_layout.addWidget(card, stretch=1)

        layout.addLayout(kpi_layout)

        # ==================== ۳. بدنه اصلی ۳ ستونه ====================
        body_layout = QHBoxLayout()
        body_layout.setDirection(QHBoxLayout.RightToLeft)
        body_layout.setSpacing(14)

        # -------- ستون ۱ (راست): گزارش‌های زمان‌بندی شده --------
        col_scheduled = QFrame()
        col_scheduled.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        cs_layout = QVBoxLayout(col_scheduled)
        cs_layout.setContentsMargins(14, 14, 14, 14)
        cs_layout.setSpacing(10)

        # هدر ستون
        cs_head = QHBoxLayout()
        cs_head.setDirection(QHBoxLayout.RightToLeft)
        lbl_cs_title = QLabel("گزارش‌های زمان‌بندی شده")
        lbl_cs_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #0F172A;")
        lbl_cs_link = QLabel("مشاهده همه")
        lbl_cs_link.setStyleSheet("font-size: 11px; color: #2563EB; font-weight: 700; cursor: pointer;")
        cs_head.addWidget(lbl_cs_title)
        cs_head.addStretch()
        cs_head.addWidget(lbl_cs_link)
        cs_layout.addLayout(cs_head)

        # لیست ۴ تایی زمان‌بندی
        scheduled_items = [
            ("گزارش سود و زیان ماهانه", "ماهیانه - روز ۵ هر ماه", "PDF"),
            ("گزارش عملکرد ناوگان", "هفتگی - روزهای شنبه", "Excel"),
            ("گزارش بدهکاران و بستانکاران", "ماهیانه - روز ۱۰ هر ماه", "PDF"),
            ("گزارش ترخیص در جریان", "روزانه - ساعت ۰۸:۰۰", "Excel"),
        ]

        for tit, timing, badge in scheduled_items:
            item_frame = QFrame()
            item_frame.setStyleSheet("background-color: #F8FAFC; border: 1px solid #F1F5F9; border-radius: 8px;")
            if_layout = QHBoxLayout(item_frame)
            if_layout.setDirection(QHBoxLayout.RightToLeft)
            if_layout.setContentsMargins(8, 8, 8, 8)
            if_layout.setSpacing(8)

            icon_sch = QLabel("📅")
            icon_sch.setFixedSize(30, 30)
            icon_sch.setAlignment(Qt.AlignCenter)
            icon_sch.setStyleSheet("font-size: 16px; background-color: #EFF6FF; border-radius: 6px;")

            t_vbox = QVBoxLayout()
            t_vbox.setSpacing(2)
            l_t = QLabel(tit)
            l_t.setStyleSheet("font-size: 11px; font-weight: 700; color: #0F172A;")
            l_tm = QLabel(timing)
            l_tm.setStyleSheet("font-size: 10px; color: #64748B;")
            t_vbox.addWidget(l_t)
            t_vbox.addWidget(l_tm)

            badge_lbl = QLabel(badge)
            b_bg = "#FEE2E2" if badge == "PDF" else "#DCFCE7"
            b_fg = "#DC2626" if badge == "PDF" else "#16A34A"
            badge_lbl.setStyleSheet(f"background-color: {b_bg}; color: {b_fg}; font-size: 9px; font-weight: 800; border-radius: 4px; padding: 2px 6px;")

            if_layout.addWidget(icon_sch)
            if_layout.addLayout(t_vbox, stretch=1)
            if_layout.addWidget(badge_lbl)
            cs_layout.addWidget(item_frame)

        cs_layout.addStretch()

        # دکمه فوتر
        btn_manage_sched = QLabel("⚙️  مدیریت زمان‌بندی گزارش‌ها")
        btn_manage_sched.setAlignment(Qt.AlignCenter)
        btn_manage_sched.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; padding: 6px;")
        cs_layout.addWidget(btn_manage_sched)

        body_layout.addWidget(col_scheduled, stretch=3)

        # -------- ستون ۲ (وسط): آخرین گزارش‌های اجرا شده --------
        col_recent = QFrame()
        col_recent.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        cr_layout = QVBoxLayout(col_recent)
        cr_layout.setContentsMargins(14, 14, 14, 14)
        cr_layout.setSpacing(10)

        lbl_cr_title = QLabel("آخرین گزارش‌های اجرا شده")
        lbl_cr_title.setAlignment(Qt.AlignCenter)
        lbl_cr_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #0F172A;")
        cr_layout.addWidget(lbl_cr_title)

        # جدول گزارش‌ها
        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["وضعیت", "تاریخ اجرا", "نحوه اجرا", "دسته‌بندی", "عنوان گزارش"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setFrameShape(QFrame.NoFrame)
        table.setShowGrid(False)
        table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #64748B;
                font-weight: 700;
                font-size: 11px;
                border: none;
                border-bottom: 1px solid #E2E8F0;
                padding: 6px;
            }
            QTableWidget::item {
                border-bottom: 1px solid #F1F5F9;
                padding: 6px;
            }
        """)

        recent_data = [
            ("سود و زیان شرکت (ماهانه)", "مالی", "PDF", "خروجی PDF", "1404/04/20 10:15"),
            ("گزارش عملکرد حمل و نقل", "عملیاتی", "Excel", "خروجی Excel", "1404/04/20 09:45"),
            ("موجودی کالا در انبارها", "انبار و کالا", "Online", "نمایش آنلاین", "1404/04/20 09:30"),
            ("گزارش فاکتورهای فروش", "مالی", "PDF", "خروجی PDF", "1404/04/20 08:50"),
            ("گزارش ترخیص پایان یافته", "گمرکی", "Excel", "خروجی Excel", "1404/04/20 08:20"),
        ]

        for r, (tit, cat, m_type, m_txt, dt) in enumerate(recent_data):
            # عنوان گزارش
            it_tit = QTableWidgetItem(tit)
            it_tit.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            table.setItem(r, 4, it_tit)

            # دسته‌بندی
            it_cat = QTableWidgetItem(cat)
            it_cat.setTextAlignment(Qt.AlignCenter)
            table.setItem(r, 3, it_cat)

            # نحوه اجرا
            it_m = QTableWidgetItem(f"{'📕' if m_type=='PDF' else ('📗' if m_type=='Excel' else '👁️')} {m_txt}")
            it_m.setTextAlignment(Qt.AlignCenter)
            table.setItem(r, 2, it_m)

            # تاریخ اجرا
            it_dt = QTableWidgetItem(dt)
            it_dt.setTextAlignment(Qt.AlignCenter)
            table.setItem(r, 1, it_dt)

            # وضعیت (تیک سبز)
            it_st = QTableWidgetItem("🟢")
            it_st.setTextAlignment(Qt.AlignCenter)
            table.setItem(r, 0, it_st)

        cr_layout.addWidget(table)

        lbl_cr_more = QLabel("‹  مشاهده همه گزارش‌های اخیر")
        lbl_cr_more.setAlignment(Qt.AlignCenter)
        lbl_cr_more.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; padding: 6px;")
        cr_layout.addWidget(lbl_cr_more)

        body_layout.addWidget(col_recent, stretch=5)

        # -------- ستون ۳ (چپ): دسته‌بندی گزارش‌ها --------
        col_cats = QFrame()
        col_cats.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;")
        cc_layout = QVBoxLayout(col_cats)
        cc_layout.setContentsMargins(14, 14, 14, 14)
        cc_layout.setSpacing(8)

        lbl_cc_title = QLabel("دسته‌بندی گزارش‌ها")
        lbl_cc_title.setAlignment(Qt.AlignCenter)
        lbl_cc_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #0F172A;")
        cc_layout.addWidget(lbl_cc_title)

        categories = [
            ("گزارش‌های مالی و حسابداری", "28", "📑"),
            ("گزارش‌های عملیاتی حمل و نقل", "32", "🚛"),
            ("گزارش‌های مشتریان و فروش", "18", "👤"),
            ("گزارش‌های گمرکی و ترخیص", "14", "⚙️"),
            ("گزارش‌های ناوگان و رانندگان", "12", "🚚"),
            ("گزارش‌های اسناد و مکاتبات", "10", "📄"),
            ("گزارش‌های انبار و کالا", "6", "📦"),
            ("گزارش‌های مدیریتی و KPI", "6", "📊"),
        ]

        for cat_name, cnt, icn in categories:
            row = QHBoxLayout()
            row.setDirection(QHBoxLayout.RightToLeft)
            row.setSpacing(6)

            lbl_cat_icon = QLabel(icn)
            lbl_cat_icon.setStyleSheet("font-size: 14px;")

            lbl_cat_name = QLabel(cat_name)
            lbl_cat_name.setStyleSheet("font-size: 11px; font-weight: 600; color: #334155;")

            lbl_cnt_badge = QLabel(cnt)
            lbl_cnt_badge.setFixedSize(26, 20)
            lbl_cnt_badge.setAlignment(Qt.AlignCenter)
            lbl_cnt_badge.setStyleSheet("""
                background-color: #EFF6FF;
                color: #1D4ED8;
                font-size: 10px;
                font-weight: 800;
                border-radius: 4px;
            """)

            row.addWidget(lbl_cat_icon)
            row.addWidget(lbl_cat_name, stretch=1)
            row.addWidget(lbl_cnt_badge)
            cc_layout.addLayout(row)

        cc_layout.addStretch()

        lbl_cc_more = QLabel("‹  مشاهده همه دسته‌بندی‌ها")
        lbl_cc_more.setAlignment(Qt.AlignCenter)
        lbl_cc_more.setStyleSheet("font-size: 11px; font-weight: 700; color: #2563EB; padding: 6px;")
        cc_layout.addWidget(lbl_cc_more)

        body_layout.addWidget(col_cats, stretch=3)

        layout.addLayout(body_layout)

        # ==================== ۴. نوار ابزار پایین (۷ کارت اقدام) ====================
        actions_layout = QHBoxLayout()
        actions_layout.setDirection(QHBoxLayout.RightToLeft)
        actions_layout.setSpacing(12)

        actions_list = [
            ("دریافت گزارش‌ها", "دانلود گزارش‌های آماده", "📥"),
            ("اشتراک‌گذاری", "ارسال و اشتراک گزارش", "🔗"),
            ("خروجی گزارش‌ها", "فرمت‌های مختلف خروجی", "📤"),
            ("زمان‌بندی گزارش", "تعریف زمان‌بندی اجرا", "🕒"),
            ("ویرایش گزارش", "ویرایش گزارش موجود", "✏️"),
            ("گزارش سفارشی", "طراحی گزارش دلخواه", "📑"),
            ("گزارش جدید", "ایجاد گزارش جدید", "➕"),
        ]

        for tit, sub, icn in actions_list:
            card = ActionBottomCard(tit, sub, icn)
            actions_layout.addWidget(card, stretch=1)

        layout.addLayout(actions_layout)
        layout.addStretch()

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)


# نام مستعار استاندارد
ReportsDashboardView = DG13ReportsView
