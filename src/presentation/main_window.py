# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - Main Window & Executive Dashboard
طراحی دقیق و منطبق بر تصویر مرجع (داشبورد اصلی -01-(3).webp)
شامل ۲۱ ماژول مصوب در سایدبار راست‌چین و ماژول DG21 با عنوان «داشبورد فرماندهی»
"""
from __future__ import annotations

import sys
from typing import Dict, Any, List, Tuple

from PySide6.QtCore import Qt, Signal, QRectF, QPointF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QBrush
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QStackedWidget,
    QLineEdit, QComboBox, QSizePolicy
)


class StatusDonutChart(QWidget):
    def __init__(self, items: List[Tuple[str, int, str]], total_count: int = 1248, parent=None):
        super().__init__(parent)
        self.items = items
        self.total_count = total_count
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect()
        size = min(rect.width(), rect.height()) - 16
        if size <= 20:
            return

        chart_rect = QRectF((rect.width() - size) / 2, (rect.height() - size) / 2, size, size)
        total_val = sum(item[1] for item in self.items) or 1

        start_angle = 90.0 * 16
        for _, val, color_hex in self.items:
            span_angle = -(val / total_val) * 360.0 * 16
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(color_hex))
            painter.drawPie(chart_rect, int(start_angle), int(span_angle))
            start_angle += span_angle

        hole_size = size * 0.58
        hole_rect = QRectF((rect.width() - hole_size) / 2, (rect.height() - hole_size) / 2, hole_size, hole_size)
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(hole_rect)

        font_num = QFont("Shabnam", 12)
        font_num.setBold(True)
        painter.setFont(font_num)
        painter.setPen(QColor("#0f172a"))
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.25, hole_rect.width(), 20), Qt.AlignCenter, f"{self.total_count:,}")

        font_lbl = QFont("Shabnam", 9)
        painter.setFont(font_lbl)
        painter.setPen(QColor("#64748b"))
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.55, hole_rect.width(), 16), Qt.AlignCenter, "پرونده")


class RevenueExpenseLineChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.months = ["آذر", "دی", "بهمن", "اسفند", "فروردین", "اردیبهشت"]
        self.revenue_pts = [190, 480, 720, 890, 1100, 1280]
        self.expense_pts = [140, 320, 460, 610, 720, 896]
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        left_pad, right_pad = 20, 45
        top_pad, bottom_pad = 15, 25

        plot_w = w - left_pad - right_pad
        plot_h = h - top_pad - bottom_pad
        if plot_w <= 10 or plot_h <= 10:
            return

        y_ticks = [0, 200, 400, 600, 800, 1000, 1200, 1400]
        font_axis = QFont("Shabnam", 8)
        painter.setFont(font_axis)

        for val in y_ticks:
            y_pos = top_pad + plot_h - (val / 1400.0) * plot_h
            painter.setPen(QPen(QColor("#edf2f7"), 1, Qt.SolidLine))
            painter.drawLine(left_pad, int(y_pos), w - right_pad, int(y_pos))
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(QRectF(w - right_pad + 6, y_pos - 8, 35, 16), Qt.AlignLeft | Qt.AlignVCenter, str(val))

        step_x = plot_w / (len(self.months) - 1)
        for i, month in enumerate(self.months):
            x_pos = left_pad + (len(self.months) - 1 - i) * step_x
            painter.setPen(QColor("#64748b"))
            painter.drawText(QRectF(x_pos - 25, h - bottom_pad + 5, 50, 18), Qt.AlignCenter, month)

        def draw_line(series, color_hex):
            pts = []
            for i, val in enumerate(series):
                x = left_pad + (len(series) - 1 - i) * step_x
                y = top_pad + plot_h - (val / 1400.0) * plot_h
                pts.append(QPointF(x, y))

            painter.setPen(QPen(QColor(color_hex), 2))
            for i in range(len(pts) - 1):
                painter.drawLine(pts[i], pts[i + 1])

            for p in pts:
                painter.setBrush(QColor("#ffffff"))
                painter.setPen(QPen(QColor(color_hex), 2))
                painter.drawEllipse(p, 3.5, 3.5)

        draw_line(self.revenue_pts, "#22c55e")
        draw_line(self.expense_pts, "#ef4444")


class ExecutiveDashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 16)
        root.setSpacing(12)

        top_bar = QHBoxLayout()
        welcome_vbox = QVBoxLayout()
        lbl_welcome = QLabel("خوش آمدید، مدیر سیستم")
        lbl_welcome.setStyleSheet("font-size: 15px; font-weight: bold; color: #0f172a;")
        lbl_last_login = QLabel("آخرین ورود: ۱۴۰۳/۰۳/۲۸  ۱۰:۳۰")
        lbl_last_login.setStyleSheet("font-size: 11px; color: #64748b;")
        welcome_vbox.addWidget(lbl_welcome)
        welcome_vbox.addWidget(lbl_last_login)
        top_bar.addLayout(welcome_vbox)

        top_bar.addStretch()

        search_box = QFrame()
        search_box.setStyleSheet("background: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 2px 10px;")
        sb_lay = QHBoxLayout(search_box)
        sb_lay.setContentsMargins(4, 2, 4, 2)
        lbl_s_icon = QLabel("🔍")
        lbl_s_icon.setStyleSheet("border:none; color: #94a3b8; font-size: 12px;")
        txt_search = QLineEdit()
        txt_search.setPlaceholderText("جستجو در سیستم...")
        txt_search.setStyleSheet("border: none; background: transparent; font-size: 12px; min-width: 160px;")
        sb_lay.addWidget(txt_search)
        sb_lay.addWidget(lbl_s_icon)
        top_bar.addWidget(search_box)

        top_bar.addWidget(self.create_icon_badge_button("🔔", "5", "#ef4444"))
        top_bar.addWidget(self.create_icon_badge_button("✉️", "3", "#0284c7"))

        btn_lang = QPushButton("🌐")
        btn_lang.setFixedSize(36, 36)
        btn_lang.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 8px; background: white; font-size: 14px;")
        top_bar.addWidget(btn_lang)

        user_frame = QFrame()
        user_frame.setStyleSheet("background: white; border: 1px solid #e2e8f0; border-radius: 8px; padding: 2px 8px;")
        u_lay = QHBoxLayout(user_frame)
        u_lay.setContentsMargins(4, 2, 4, 2)
        u_avatar = QLabel("👤")
        u_avatar.setFixedSize(24, 24)
        u_avatar.setAlignment(Qt.AlignCenter)
        u_avatar.setStyleSheet("background: #e2e8f0; border-radius: 12px;")
        u_name = QLabel("مدیر سیستم ˅")
        u_name.setStyleSheet("font-size: 12px; font-weight: bold; color: #1e293b;")
        u_lay.addWidget(u_avatar)
        u_lay.addWidget(u_name)
        top_bar.addWidget(user_frame)

        btn_apps = QPushButton("⊞")
        btn_apps.setFixedSize(36, 36)
        btn_apps.setStyleSheet("background: #0284c7; color: white; border-radius: 8px; font-size: 18px; border: none;")
        top_bar.addWidget(btn_apps)

        root.addLayout(top_bar)

        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        kpi_layout.addWidget(self.create_gradient_kpi_card("تعداد پرونده‌ها", "1,248", "▲ ۲.۳ ٪ نسبت به ماه قبل", "📁", "#0284c7", "#0369a1"))
        kpi_layout.addWidget(self.create_gradient_kpi_card("درآمد کل (ریال)", "1,245.8", "▲ ۱۸.۷ ٪ نسبت به ماه قبل", "$", "#10b981", "#059669", "میلیارد"))
        kpi_layout.addWidget(self.create_gradient_kpi_card("هزینه کل (ریال)", "896.4", "▲ ۶.۲ ٪ نسبت به ماه قبل", "—", "#f97316", "#ea580c", "میلیارد"))
        kpi_layout.addWidget(self.create_gradient_kpi_card("سود خالص (ریال)", "349.4", "▲ ۲۴.۸ ٪ نسبت به ماه قبل", "📈", "#8b5cf6", "#6d28d9", "میلیارد"))
        kpi_layout.addWidget(self.create_gradient_kpi_card("نرخ دلار (تومان)", "59,850", "▲ ۱.۲ ٪ نسبت به روز قبل", "💵", "#06b6d4", "#0891b2"))
        root.addLayout(kpi_layout)

        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(12)
        mid_layout.addWidget(self.build_revenue_chart_card(), stretch=38)
        mid_layout.addWidget(self.build_shipment_status_card(), stretch=34)
        mid_layout.addWidget(self.build_activities_card(), stretch=28)
        root.addLayout(mid_layout, stretch=1)

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(12)
        bottom_layout.addWidget(self.build_alerts_widget(), stretch=1)
        bottom_layout.addWidget(self.build_treasury_widget(), stretch=1)
        bottom_layout.addWidget(self.build_docs_widget(), stretch=1)
        bottom_layout.addWidget(self.build_customs_widget(), stretch=1)
        bottom_layout.addWidget(self.build_shipments_widget(), stretch=1)
        root.addLayout(bottom_layout)

    def create_icon_badge_button(self, icon: str, badge: str, badge_color: str) -> QWidget:
        box = QWidget()
        box.setFixedSize(38, 38)
        btn = QPushButton(icon, box)
        btn.setGeometry(0, 0, 36, 36)
        btn.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 8px; background: white; font-size: 14px;")

        lbl_b = QLabel(badge, box)
        lbl_b.setGeometry(20, 0, 16, 16)
        lbl_b.setAlignment(Qt.AlignCenter)
        lbl_b.setStyleSheet(f"background-color: {badge_color}; color: white; border-radius: 8px; font-size: 9px; font-weight: bold;")
        return box

    def create_gradient_kpi_card(self, title: str, value: str, subtitle: str, icon: str,
                                 grad_start: str, grad_end: str, unit: str = "") -> QFrame:
        card = QFrame()
        card.setFixedHeight(100)
        card.setStyleSheet(f"QFrame {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {grad_start}, stop:1 {grad_end}); border-radius: 12px; }}")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        top_h = QHBoxLayout()
        lbl_t = QLabel(title)
        lbl_t.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 11px;")
        lbl_ic = QLabel(icon)
        lbl_ic.setFixedSize(28, 28)
        lbl_ic.setAlignment(Qt.AlignCenter)
        lbl_ic.setStyleSheet("background: rgba(255, 255, 255, 0.2); border-radius: 14px; color: white; font-size: 12px; font-weight: bold;")
        top_h.addWidget(lbl_t)
        top_h.addStretch()
        top_h.addWidget(lbl_ic)
        lay.addLayout(top_h)

        val_h = QHBoxLayout()
        lbl_v = QLabel(value)
        lbl_v.setStyleSheet("color: #ffffff; font-size: 19px; font-weight: bold;")
        val_h.addWidget(lbl_v)
        if unit:
            lbl_u = QLabel(unit)
            lbl_u.setStyleSheet("color: rgba(255, 255, 255, 0.85); font-size: 10px; margin-top: 5px;")
            val_h.addWidget(lbl_u)
        val_h.addStretch()
        lay.addLayout(val_h)

        lbl_s = QLabel(subtitle)
        lbl_s.setStyleSheet("color: rgba(255, 255, 255, 0.8); font-size: 9px;")
        lay.addWidget(lbl_s)
        return card

    def build_revenue_chart_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 12, 14, 12)

        header = QHBoxLayout()
        lbl_title = QLabel("نمودار درآمد و هزینه")
        lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #0f172a;")
        header.addWidget(lbl_title)
        header.addStretch()

        l_rev = QLabel("━ درآمد")
        l_rev.setStyleSheet("color: #22c55e; font-size: 11px; font-weight: bold;")
        l_exp = QLabel("━ هزینه")
        l_exp.setStyleSheet("color: #ef4444; font-size: 11px; font-weight: bold; margin-right: 8px;")
        header.addWidget(l_rev)
        header.addWidget(l_exp)

        cb = QComboBox()
        cb.addItems(["۶ ماه اخیر", "سال جاری"])
        cb.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 6px; padding: 2px 8px; font-size: 10px; background: white;")
        header.addWidget(cb)
        lay.addLayout(header)

        unit_lbl = QLabel("میلیارد ریال")
        unit_lbl.setStyleSheet("color: #94a3b8; font-size: 9px;")
        lay.addWidget(unit_lbl)

        chart = RevenueExpenseLineChart()
        lay.addWidget(chart, stretch=1)
        return card

    def build_shipment_status_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 12, 14, 10)

        lbl_title = QLabel("وضعیت پرونده‌ها")
        lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #0f172a;")
        lay.addWidget(lbl_title)

        body = QHBoxLayout()
        donut_items = [
            ("جدید", 214, "#38bdf8"),
            ("در حال بررسی", 156, "#facc15"),
            ("در حال اجرا", 412, "#f97316"),
            ("در انتظار اسناد", 128, "#0284c7"),
            ("در انتظار پرداخت", 98, "#a855f7"),
            ("تکمیل شده", 184, "#22c55e"),
            ("بسته شده", 56, "#b91c1c")
        ]

        chart = StatusDonutChart(donut_items, total_count=1248)
        body.addWidget(chart, stretch=5)

        v_legend = QVBoxLayout()
        v_legend.setSpacing(4)
        for label, val, color in donut_items:
            row = QHBoxLayout()
            dot = QLabel("■")
            dot.setStyleSheet(f"color: {color}; font-size: 11px;")
            l = QLabel(label)
            l.setStyleSheet("color: #64748b; font-size: 10px;")
            v = QLabel(str(val))
            v.setStyleSheet("color: #0f172a; font-size: 11px; font-weight: bold;")
            row.addWidget(dot)
            row.addWidget(l)
            row.addStretch()
            row.addWidget(v)
            v_legend.addLayout(row)

        body.addLayout(v_legend, stretch=4)
        lay.addLayout(body, stretch=1)

        btn_more = QPushButton("مشاهده همه پرونده‌ها >")
        btn_more.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 11px; font-weight: bold;")
        lay.addWidget(btn_more, alignment=Qt.AlignCenter)
        return card

    def build_activities_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 12, 14, 10)
        lay.setSpacing(8)

        lbl_title = QLabel("آخرین فعالیت‌ها")
        lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #0f172a;")
        lay.addWidget(lbl_title)

        acts = [
            ("📁", "#0284c7", "پرونده جدید شماره ۱۴۰۳/۰۳/۲۸-۱۴۰۳ ایجاد شد", "۱۰:۱۵"),
            ("🚚", "#f97316", "حمل جدید برای پرونده ۱۱۲۲ ثبت شد", "۲ ساعت قبل"),
            ("📄", "#38bdf8", "فاکتور شماره ۱۴۰۳/۰۳/۲۵۶ صادر شد", "۳ ساعت قبل"),
            ("💰", "#22c55e", "پرداخت به مبلغ ۲,۵۰۰,۰۰۰,۰۰۰ ریال ثبت شد", "۴ ساعت قبل"),
            ("📍", "#a855f7", "موقعیت جدید برای حمل TRK-221 ثبت شد", "۵ ساعت قبل")
        ]

        for icon, col, desc, tm in acts:
            row = QHBoxLayout()
            ic_lbl = QLabel(icon)
            ic_lbl.setStyleSheet(f"font-size: 13px; color: {col};")
            d_lbl = QLabel(desc)
            d_lbl.setStyleSheet("color: #334155; font-size: 10px;")
            t_lbl = QLabel(tm)
            t_lbl.setStyleSheet("color: #94a3b8; font-size: 9px;")
            row.addWidget(ic_lbl)
            row.addWidget(d_lbl)
            row.addStretch()
            row.addWidget(t_lbl)
            lay.addLayout(row)

        lay.addStretch()
        btn_more = QPushButton("مشاهده همه فعالیت‌ها >")
        btn_more.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 11px; font-weight: bold;")
        lay.addWidget(btn_more, alignment=Qt.AlignCenter)
        return card

    def build_alerts_widget(self) -> QFrame:
        card = self.create_mini_panel_base("اعلان‌های مهم", "🔔", "مشاهده همه اعلان‌ها >")
        lay = card.layout()
        items = [
            ("وظایف من", "۱۲", "#ef4444"),
            ("اسناد در انتظار", "۷", "#f97316"),
            ("پرداخت‌های معوق", "۵", "#dc2626"),
            ("حمل‌های تاخیر دار", "۳", "#b91c1c")
        ]
        for title, count, bg in items:
            row = QHBoxLayout()
            t = QLabel(title)
            t.setStyleSheet("color: #475569; font-size: 11px;")
            b = QLabel(count)
            b.setAlignment(Qt.AlignCenter)
            b.setFixedSize(22, 18)
            b.setStyleSheet(f"background: {bg}; color: white; border-radius: 9px; font-size: 10px; font-weight: bold;")
            row.addWidget(t)
            row.addStretch()
            row.addWidget(b)
            lay.insertLayout(lay.count() - 2, row)
        return card

    def build_treasury_widget(self) -> QFrame:
        card = self.create_mini_panel_base("صندوق‌ها", "🏦", "مشاهده همه صندوق‌ها >")
        lay = card.layout()
        items = [
            ("صندوق ریالی", "18,450,000,000"),
            ("صندوق ارزی", "285,650 USD"),
            ("صندوق یورو", "125,300 EUR"),
            ("صندوق درهم", "92,150 AED")
        ]
        for title, val in items:
            row = QHBoxLayout()
            t = QLabel(title)
            t.setStyleSheet("color: #475569; font-size: 11px;")
            v = QLabel(val)
            v.setStyleSheet("color: #0f172a; font-size: 11px; font-weight: bold;")
            row.addWidget(t)
            row.addStretch()
            row.addWidget(v)
            lay.insertLayout(lay.count() - 2, row)
        return card

    def build_docs_widget(self) -> QFrame:
        card = self.create_mini_panel_base("وضعیت اسناد", "📄", "مشاهده همه اسناد >")
        lay = card.layout()
        items = [
            ("اسناد کامل", "312", "#dcfce7", "#15803d"),
            ("اسناد ناقص", "128", "#fef3c7", "#b45309"),
            ("در انتظار دریافت", "85", "#e0f2fe", "#0369a1"),
            ("منقضی شده", "12", "#fee2e2", "#b91c1c")
        ]
        for title, count, bg, fg in items:
            row = QHBoxLayout()
            t = QLabel(title)
            t.setStyleSheet("color: #475569; font-size: 11px;")
            b = QLabel(count)
            b.setAlignment(Qt.AlignCenter)
            b.setFixedSize(30, 18)
            b.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 4px; font-size: 10px; font-weight: bold;")
            row.addWidget(t)
            row.addStretch()
            row.addWidget(b)
            lay.insertLayout(lay.count() - 2, row)
        return card

    def build_customs_widget(self) -> QFrame:
        card = self.create_mini_panel_base("وضعیت ترخیص", "👮", "مشاهده همه اظهارنامه‌ها >")
        lay = card.layout()
        items = [
            ("در حال ترخیص", "42", "#fef3c7", "#b45309"),
            ("در انتظار مدارک", "18", "#fef3c7", "#b45309"),
            ("ترخیص شده", "97", "#dcfce7", "#15803d"),
            ("رد شده", "3", "#fee2e2", "#b91c1c")
        ]
        for title, count, bg, fg in items:
            row = QHBoxLayout()
            t = QLabel(title)
            t.setStyleSheet("color: #475569; font-size: 11px;")
            b = QLabel(count)
            b.setAlignment(Qt.AlignCenter)
            b.setFixedSize(26, 18)
            b.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 4px; font-size: 10px; font-weight: bold;")
            row.addWidget(t)
            row.addStretch()
            row.addWidget(b)
            lay.insertLayout(lay.count() - 2, row)
        return card

    def build_shipments_widget(self) -> QFrame:
        card = self.create_mini_panel_base("وضعیت حمل‌ها", "🚚", "مشاهده همه حمل‌ها >")
        lay = card.layout()
        items = [
            ("حمل دریایی", "78", "#e0f2fe", "#0369a1"),
            ("حمل در انتظار", "23", "#fef3c7", "#b45309"),
            ("حمل تکمیل شده", "156", "#dcfce7", "#15803d"),
            ("حمل لغو شده", "5", "#fee2e2", "#b91c1c")
        ]
        for title, count, bg, fg in items:
            row = QHBoxLayout()
            t = QLabel(title)
            t.setStyleSheet("color: #475569; font-size: 11px;")
            b = QLabel(count)
            b.setAlignment(Qt.AlignCenter)
            b.setFixedSize(28, 18)
            b.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 4px; font-size: 10px; font-weight: bold;")
            row.addWidget(t)
            row.addStretch()
            row.addWidget(b)
            lay.insertLayout(lay.count() - 2, row)
        return card

    def create_mini_panel_base(self, title: str, icon: str, link_text: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        th = QHBoxLayout()
        t = QLabel(title)
        t.setStyleSheet("font-size: 12px; font-weight: bold; color: #0f172a;")
        ic = QLabel(icon)
        th.addWidget(t)
        th.addStretch()
        th.addWidget(ic)
        lay.addLayout(th)

        lay.addStretch()
        btn = QPushButton(link_text)
        btn.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 10px; font-weight: bold;")
        lay.addWidget(btn, alignment=Qt.AlignCenter)
        return card


OFFICIAL_MODULES = [
    ("DG-MAIN", "داشبورد اصلی", "src.presentation.main_window", "ExecutiveDashboardView"),
    ("DG01", "مدیریت پرونده‌ها", "src.modules.dg01_shipment_management.views.main_view", "ShipmentManagementView"),
    ("DG02", "مدیریت ارتباط با مشتریان (CRM)", "src.modules.dg02_crm.views.customer_view", "CustomerView"),
    ("DG03", "مدیریت شرکا و نمایندگان", "src.modules.dg03_partners.views.partner_view", "PartnerView"),
    ("DG04", "مدیریت حمل‌ونقل", "src.modules.dg04_transport.views.transport_view", "TransportView"),
    ("DG05", "مدیریت کالا", "src.modules.dg05_goods.views.goods_view", "GoodsView"),
    ("DG06", "مدیریت ناوگان", "src.modules.dg06_fleet.views.fleet_view", "FleetView"),
    ("DG07", "مدیریت رانندگان", "src.modules.dg07_drivers.views.driver_view", "DriverView"),
    ("DG08", "مدیریت گمرک و ترخیص", "src.modules.dg08_customs.views.customs_view", "CustomsView"),
    ("DG09", "مدیریت اسناد", "src.modules.dg09_documents.views.document_view", "DocumentView"),
    ("DG10", "مدیریت مالی و حسابداری", "src.modules.dg10_finance.views.finance_view", "FinanceView"),
    ("DG11", "مدیریت خزانه‌داری", "src.modules.dg11_treasury.views.treasury_view", "TreasuryView"),
    ("DG12", "مدیریت بانک و ارز", "src.modules.dg12_banking.views.banking_view", "BankingView"),
    ("DG13", "مدیریت رهگیری (Tracking)", "src.modules.dg13_reports.views.report_view", "ReportView"),
    ("DG14", "مدیریت اعلان‌ها و وظایف", "src.modules.dg14_bi.views.bi_view", "BiView"),
    ("DG15", "مدیریت گزارشات و BI", "src.modules.dg15_tracking.views.tracking_view", "TrackingView"),
    ("DG16", "مدیریت تنظیمات سیستم", "src.modules.dg16_notifications.views.notification_view", "NotificationView"),
    ("DG17", "مدیریت ارتباطات خارجی", "src.modules.dg17_search.views.search_view", "SearchView"),
    ("DG18", "مدیریت پشتیبان‌گیری", "src.modules.dg18_permissions.views.permission_view", "PermissionView"),
    ("DG19", "مدیریت دسترسی‌ها", "src.modules.dg19_settings.views.setting_view", "SettingView"),
    ("DG20", "مدیریت جستجوگرها", "src.modules.dg20_integration.views.integration_view", "IntegrationView"),
    ("DG21", "داشبورد فرماندهی", "src.modules.dg21_dashboard.views.dashboard_view", "DashboardManagementView"),
]


class SystemSidebar(QFrame):
    module_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        self.setObjectName("systemSidebar")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QFrame#systemSidebar {
                background-color: #0b1a30;
                border: none;
            }
        """)
        self.buttons: Dict[str, QPushButton] = {}
        self.setup_ui()

    def setup_ui(self):
        vbox = QVBoxLayout(self)
        vbox.setContentsMargins(12, 16, 12, 12)
        vbox.setSpacing(6)

        brand_box = QHBoxLayout()
        brand_box.setSpacing(10)

        logo_icon = QLabel("🌐")
        logo_icon.setStyleSheet("font-size: 26px; color: #eab308; background: transparent;")

        brand_text = QVBoxLayout()
        brand_text.setSpacing(2)

        b_title = QLabel("D.D.Vala")
        b_title.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        b_title.setStyleSheet("color: #ffffff; font-size: 18px; font-weight: bold; letter-spacing: 1px; background: transparent;")

        b_sub = QLabel("حمل و نقل بین‌المللی")
        b_sub.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        b_sub.setStyleSheet("color: #94a3b8; font-size: 11px; background: transparent;")

        brand_text.addWidget(b_title)
        brand_text.addWidget(b_sub)

        # چیدمان راست‌به‌چپ سربرگ برند
        brand_box.addWidget(logo_icon)
        brand_box.addLayout(brand_text)
        brand_box.addStretch()

        vbox.addLayout(brand_box)
        vbox.addSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setLayoutDirection(Qt.RightToLeft)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QWidget#qt_scrollarea_viewport { background: transparent; }
            QScrollBar:vertical { width: 4px; background: transparent; }
            QScrollBar::handle:vertical { background: #334155; border-radius: 2px; }
        """)

        container = QWidget()
        container.setLayoutDirection(Qt.RightToLeft)
        container.setStyleSheet("background: transparent;")

        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(0, 0, 0, 0)
        c_layout.setSpacing(3)

        for code, title, _, _ in OFFICIAL_MODULES:
            btn = QPushButton(title)
            btn.setCheckable(True)
            btn.setLayoutDirection(Qt.RightToLeft)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #ffffff;
                    text-align: right;
                    padding-right: 16px;
                    padding-left: 10px;
                    padding-top: 9px;
                    padding-bottom: 9px;
                    border-radius: 8px;
                    font-size: 13px;
                    font-weight: 500;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #1e293b;
                    color: #ffffff;
                }
                QPushButton:checked {
                    background-color: #0284c7;
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
            btn.clicked.connect(lambda checked=False, c=code: self.handle_click(c))
            c_layout.addWidget(btn)
            self.buttons[code] = btn

        scroll.setWidget(container)
        vbox.addWidget(scroll)

        if "DG-MAIN" in self.buttons:
            self.buttons["DG-MAIN"].setChecked(True)

    def handle_click(self, code: str):
        for module_code, btn in self.buttons.items():
            btn.setChecked(module_code == code)
        self.module_selected.emit(code)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("D.D.Vala ERP - سامانه جامع حمل و نقل بین‌المللی")
        self.setMinimumSize(1200, 720)

        self.stacked_widget = QStackedWidget()
        self.loaded_views: Dict[str, QWidget] = {}

        self.setup_layout()

    def setup_layout(self):
        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet("background-color: #f0f4f9;")

        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = SystemSidebar()
        self.sidebar.module_selected.connect(self.navigate_to_module)
        root_layout.addWidget(self.sidebar)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: #f0f4f9; } QScrollBar:vertical { width: 6px; background: transparent; } QScrollBar::handle:vertical { background: #cbd5e1; border-radius: 3px; }")
        scroll_area.setWidget(self.stacked_widget)
        root_layout.addWidget(scroll_area, stretch=1)

        dashboard = ExecutiveDashboardView()
        self.stacked_widget.addWidget(dashboard)
        self.loaded_views["DG-MAIN"] = dashboard

    def navigate_to_module(self, code: str):
        if code == "DG-MAIN":
            self.stacked_widget.setCurrentWidget(self.loaded_views["DG-MAIN"])
            return

        if code in self.loaded_views:
            self.stacked_widget.setCurrentWidget(self.loaded_views[code])
            return

        target_info = next((m for m in OFFICIAL_MODULES if m[0] == code), None)
        if not target_info:
            return

        _, title, module_path, class_name = target_info
        try:
            mod = __import__(module_path, fromlist=[class_name])
            view_cls = getattr(mod, class_name)
            loaded_widget = view_cls()
        except Exception:
            loaded_widget = self.create_placeholder_view(code, title)

        self.stacked_widget.addWidget(loaded_widget)
        self.loaded_views[code] = loaded_widget
        self.stacked_widget.setCurrentWidget(loaded_widget)

    def create_placeholder_view(self, code: str, title: str) -> QWidget:
        panel = QFrame()
        panel.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; margin: 30px;")
        vbox

