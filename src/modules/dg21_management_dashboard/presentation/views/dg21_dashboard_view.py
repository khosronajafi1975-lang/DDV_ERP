# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - DG-21: داشبورد فرماندهی (Executive Command Dashboard)
طراحی دقیق و منطبق با تصویر مرجع بدون سایدبار جانبی
"""
from __future__ import annotations
from typing import List, Tuple
from datetime import datetime

from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QBrush
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea, QSizePolicy
)

# ---------------------------------------------------------------------------
# کامپوننت‌های رندر گرافیکی نمودارها (منطبق با تم تصویر)
# ---------------------------------------------------------------------------
class CommandDonutChart(QWidget):
    """نمودار دونات ۵ بخشی وضعیت عملیات حمل با حفره سفید مرکزی"""
    def __init__(self, items: List[Tuple[str, int, str]], total_count: int = 128, parent=None):
        super().__init__(parent)
        self.items = items
        self.total_count = total_count
        self.setMinimumSize(170, 170)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        size = min(rect.width(), rect.height()) - 10
        chart_rect = QRectF((rect.width() - size) / 2, (rect.height() - size) / 2, size, size)
        
        total_val = sum(item[1] for item in self.items)
        if total_val == 0:
            total_val = 1
            
        start_angle = 90.0 * 16
        for label, val, color_hex in self.items:
            span_angle = -(val / total_val) * 360.0 * 16
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(color_hex))
            painter.drawPie(chart_rect, int(start_angle), int(span_angle))
            start_angle += span_angle
            
        # دایره سفید مرکزی
        hole_size = size * 0.58
        hole_rect = QRectF((rect.width() - hole_size) / 2, (rect.height() - hole_size) / 2, hole_size, hole_size)
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(hole_rect)
        
        # متن کل در مرکز دونات
        painter.setPen(QColor("#64748b"))
        font_sub = QFont("Shabnam", 9)
        painter.setFont(font_sub)
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.22, hole_rect.width(), 16), Qt.AlignCenter, "کل")

        painter.setPen(QColor("#0f172a"))
        font_main = QFont("Shabnam", 14)
        font_main.setBold(True)
        painter.setFont(font_main)
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.48, hole_rect.width(), 24), Qt.AlignCenter, str(self.total_count))


class CommandTrendLineChart(QWidget):
    """نمودار خطی دوگانه درآمد ناخالص و سود خالص ۶ ماه اخیر"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.months = ["آذر", "دی", "بهمن", "اسفند", "فروردین", "اردیبهشت"]
        self.revenue_pts = [32, 45, 48, 55, 63, 72]  # بر حسب میلیارد ریال
        self.profit_pts = [18, 25, 29, 32, 36, 42]
        self.setMinimumSize(380, 190)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        
        left_pad = 45
        right_pad = 20
        top_pad = 20
        bottom_pad = 35
        
        # خطوط شبکه افقی و لیبل‌های مقیاس
        y_labels = ["۰", "۱۵B", "۳۰B", "۴۵B", "۶۰B", "۷۵B"]
        painter.setPen(QPen(QColor("#e2e8f0"), 1, Qt.SolidLine))
        font_lbl = QFont("Shabnam", 8)
        painter.setFont(font_lbl)
        
        step_y = (h - top_pad - bottom_pad) / 5
        for i, lbl in enumerate(y_labels):
            y_pos = h - bottom_pad - (i * step_y)
            painter.drawLine(left_pad, int(y_pos), w - right_pad, int(y_pos))
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(QRectF(5, y_pos - 8, 35, 16), Qt.AlignRight | Qt.AlignVCenter, lbl)
            painter.setPen(QPen(QColor("#f1f5f9"), 1, Qt.SolidLine))

        # لیبل ماه‌ها
        step_x = (w - left_pad - right_pad) / (len(self.months) - 1)
        for i, month in enumerate(self.months):
            x_pos = left_pad + (i * step_x)
            painter.setPen(QColor("#64748b"))
            painter.drawText(QRectF(x_pos - 25, h - bottom_pad + 8, 50, 18), Qt.AlignCenter, month)

        # رسم خطوط نمودار
        def draw_series(data, line_color, point_fill):
            points = []
            for i, val in enumerate(data):
                px = left_pad + i * step_x
                py = (h - bottom_pad) - (val / 75.0) * (h - top_pad - bottom_pad)
                points.append(QPointF(px, py))
            
            painter.setPen(QPen(QColor(line_color), 2.5))
            for i in range(len(points) - 1):
                painter.drawLine(points[i], points[i+1])
                
            for pt in points:
                painter.setBrush(QColor(point_fill))
                painter.setPen(QPen(QColor(line_color), 2))
                painter.drawEllipse(pt, 3.5, 3.5)

        draw_series(self.revenue_pts, "#0284c7", "#ffffff")  # خط آبی درآمد
        draw_series(self.profit_pts, "#10b981", "#ffffff")   # خط سبز سود


# ---------------------------------------------------------------------------
# ویجت اصلی ماژول DG-21: داشبورد فرماندهی
# ---------------------------------------------------------------------------
class DashboardManagementView(QWidget):
    """نمای رسمی داشبورد فرماندهی - کد DG-21"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        # اسکرول ارگونومیک برای پوشش مانیتورهای مختلف
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #f8fafc; }")
        
        container = QWidget()
        container.setStyleSheet("background-color: #f8fafc;")
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(24, 20, 24, 24)
        main_layout.setSpacing(20)

        # -------------------------------------------------------------------
        # ۱. هدر صفحه: عنوان، مسیر ناوبری و دکمه تاریخ
        # -------------------------------------------------------------------
        header_layout = QHBoxLayout()
        
        header_text_box = QVBoxLayout()
        title = QLabel("داشبورد فرماندهی")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #0f172a;")
        breadcrumb = QLabel("خانه  /  داشبورد")
        breadcrumb.setStyleSheet("font-size: 12px; color: #64748b; margin-top: 2px;")
        header_text_box.addWidget(title)
        header_text_box.addWidget(breadcrumb)
        
        header_layout.addLayout(header_text_box)
        header_layout.addStretch()

        btn_date = QPushButton("📅 سه‌شنبه ۲ خرداد ۱۴۰۴")
        btn_date.setStyleSheet("""
            QPushButton {
                background-color: #0284c7; color: white; border-radius: 8px;
                padding: 8px 18px; font-weight: bold; font-size: 12px; border: none;
            }
            QPushButton:hover { background-color: #0369a1; }
        """)
        header_layout.addWidget(btn_date)
        main_layout.addLayout(header_layout)

        # -------------------------------------------------------------------
        # ۲. کارت‌های شاخص‌های کلیدی عملکرد (KPI Cards)
        # -------------------------------------------------------------------
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(16)

        kpi_grid.addWidget(self.build_kpi_card(
            title="عملیات حمل", value="۱۲۸", unit="عملیات",
            growth="↗ +۴.۲٪ نسبت به ماه قبل", is_positive=True,
            icon_text="🛡️", icon_bg="#ede9fe", icon_fg="#7c3aed"
        ), 0, 0)

        kpi_grid.addWidget(self.build_kpi_card(
            title="سود خالص", value="۲۶,۳۷۰,۰۰۰,۰۰۰", unit="ریال",
            growth="↗ +۱۸.۴٪ نسبت به ماه قبل", is_positive=True,
            icon_text="⇄", icon_bg="#e0f2fe", icon_fg="#0284c7"
        ), 0, 1)

        kpi_grid.addWidget(self.build_kpi_card(
            title="هزینه کل", value="۳۲,۱۲۰,۰۰۰,۰۰۰", unit="ریال",
            growth="↗ +۴.۱٪ نسبت به ماه قبل", is_positive=False,
            icon_text="⏱️", icon_bg="#fee2e2", icon_fg="#ef4444"
        ), 0, 2)

        kpi_grid.addWidget(self.build_kpi_card(
            title="درآمد کل", value="۵۸,۴۹۰,۰۰۰,۰۰۰", unit="ریال",
            growth="↗ +۱۲.۵٪ نسبت به ماه قبل", is_positive=True,
            icon_text="$", icon_bg="#dcfce7", icon_fg="#10b981"
        ), 0, 3)

        main_layout.addLayout(kpi_grid)

        # -------------------------------------------------------------------
        # ۳. ردیف میانی: خلاصه امروز، نمودار درآمد/سود و وضعیت حمل
        # -------------------------------------------------------------------
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(16)

        # خلاصه عملیات امروز (سمت راست در چینش RTL)
        mid_layout.addWidget(self.build_today_summary_card(), stretch=2)

        # نمودار درآمد و سود (وسط)
        mid_layout.addWidget(self.build_trend_chart_card(), stretch=4)

        # وضعیت عملیات حمل - دونات (سمت چپ)
        mid_layout.addWidget(self.build_donut_card(), stretch=3)

        main_layout.addLayout(mid_layout)

        # -------------------------------------------------------------------
        # ۴. ردیف پایینی: هشدارها، آخرین عملیات حمل و آخرین فعالیت‌ها
        # -------------------------------------------------------------------
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(16)

        # هشدارها و یادآوری‌ها
        bottom_layout.addWidget(self.build_alerts_card(), stretch=3)

        # جدول آخرین عملیات حمل
        bottom_layout.addWidget(self.build_recent_shipments_card(), stretch=4)

        # تایم‌لاین آخرین فعالیت‌ها
        bottom_layout.addWidget(self.build_recent_activities_card(), stretch=3)

        main_layout.addLayout(bottom_layout)

        container.setLayout(main_layout)
        scroll.setWidget(container)
        root_layout.addWidget(scroll)

    # -----------------------------------------------------------------------
    # سازنده‌های کارت‌ها و بخش‌های مختلف
    # -----------------------------------------------------------------------
    def build_kpi_card(self, title: str, value: str, unit: str, growth: str, is_positive: bool,
                       icon_text: str, icon_bg: str, icon_fg: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 14px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        top_h = QHBoxLayout()
        icon_lbl = QLabel(icon_text)
        icon_lbl.setFixedSize(42, 42)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet(f"""
            background-color: {icon_bg};
            color: {icon_fg};
            border-radius: 10px;
            font-size: 18px;
            font-weight: bold;
        """)

        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("font-size: 13px; color: #64748b; font-weight: 500;")
        top_h.addWidget(t_lbl)
        top_h.addStretch()
        top_h.addWidget(icon_lbl)
        layout.addLayout(top_h)

        val_h = QHBoxLayout()
        v_lbl = QLabel(value)
        v_lbl.setStyleSheet("font-size: 22px; font-weight: bold; color: #0f172a;")
        u_lbl = QLabel(unit)
        u_lbl.setStyleSheet("font-size: 11px; color: #94a3b8; margin-top: 6px;")
        val_h.addWidget(v_lbl)
        val_h.addSpacing(4)
        val_h.addWidget(u_lbl)
        val_h.addStretch()
        layout.addLayout(val_h)

        growth_color = "#10b981" if is_positive else "#ef4444"
        g_lbl = QLabel(growth)
        g_lbl.setStyleSheet(f"font-size: 11px; color: {growth_color}; font-weight: 500;")
        layout.addWidget(g_lbl)

        return card

    def build_today_summary_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        t = QLabel("خلاصه عملیات امروز")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        layout.addWidget(t)

        items = [
            ("حمل‌های امروز", "۲۴", "🚚"),
            ("بارگیری‌های امروز", "۱۶", "📦"),
            ("تحویل‌های امروز", "۸", "📥"),
            ("مرزهای فعال", "۵", "📍"),
            ("پرونده‌های باز", "۳۸", "📄")
        ]

        for title, val, icon in items:
            row = QHBoxLayout()
            lbl_ic = QLabel(icon)
            lbl_ic.setStyleSheet("font-size: 14px; margin-left: 6px;")
            lbl_title = QLabel(title)
            lbl_title.setStyleSheet("font-size: 12px; color: #64748b;")
            lbl_val = QLabel(val)
            lbl_val.setStyleSheet("font-size: 13px; font-weight: bold; color: #0f172a;")
            
            row.addWidget(lbl_ic)
            row.addWidget(lbl_title)
            row.addStretch()
            row.addWidget(lbl_val)
            layout.addLayout(row)

        return card

    def build_trend_chart_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        
        top_h = QHBoxLayout()
        t = QLabel("نمودار درآمد و سود (۶ ماه اخیر)")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        top_h.addWidget(t)
        top_h.addStretch()

        legend_rev = QLabel("━ درآمد ناخالص")
        legend_rev.setStyleSheet("color: #0284c7; font-size: 11px; font-weight: bold; margin-left: 10px;")
        legend_profit = QLabel("━ سود خالص")
        legend_profit.setStyleSheet("color: #10b981; font-size: 11px; font-weight: bold;")
        top_h.addWidget(legend_rev)
        top_h.addWidget(legend_profit)
        layout.addLayout(top_h)

        chart = CommandTrendLineChart()
        layout.addWidget(chart)
        return card

    def build_donut_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)

        t = QLabel("وضعیت عملیات حمل")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        layout.addWidget(t)

        donut_items = [
            ("در مسیر", 42, "#0369a1"),
            ("بارگیری شده", 18, "#38bdf8"),
            ("انتظار بارگیری", 26, "#f59e0b"),
            ("تحویل شده", 31, "#10b981"),
            ("تأخیر دار", 11, "#ef4444")
        ]

        content_h = QHBoxLayout()
        legend_layout = QVBoxLayout()
        legend_layout.setSpacing(6)
        for label, count, color in donut_items:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 13px; margin-left: 4px;")
            l_lbl = QLabel(label)
            l_lbl.setStyleSheet("font-size: 11px; color: #64748b;")
            c_lbl = QLabel(str(count))
            c_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #0f172a;")
            row.addWidget(dot)
            row.addWidget(l_lbl)
            row.addStretch()
            row.addWidget(c_lbl)
            legend_layout.addLayout(row)

        donut = CommandDonutChart(donut_items, total_count=128)
        content_h.addWidget(donut)
        content_h.addLayout(legend_layout)
        layout.addLayout(content_h)

        return card

    def build_alerts_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        t = QLabel("هشدارها و یادآوری‌ها")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        layout.addWidget(t)

        alerts = [
            ("تاخیر در تحویل", "حمل شماره ۱۴۰۴-۰۲۹۵ با ۲ روز تاخیر", "!", "#fee2e2", "#ef4444"),
            ("اسناد ناقص", "پرونده شماره ۱۴۰۴-۰۳۱۰ ناقص است", "▲", "#fef3c7", "#f59e0b"),
            ("پرداخت معوق", "۳ فاکتور پرداخت نشده", "!", "#ffedd5", "#f97316"),
            ("بیمه در حال انقضا", "بیمه‌نامه کامیون شماره ۵۶۷۸ در ۵ روز", "i", "#e0f2fe", "#0284c7")
        ]

        for title, desc, icon, bg, fg in alerts:
            row = QHBoxLayout()
            ic = QLabel(icon)
            ic.setFixedSize(28, 28)
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet(f"background-color: {bg}; color: {fg}; border-radius: 14px; font-weight: bold;")
            
            box = QVBoxLayout()
            box.setSpacing(2)
            al_t = QLabel(title)
            al_t.setStyleSheet("font-size: 12px; font-weight: bold; color: #0f172a;")
            al_d = QLabel(desc)
            al_d.setStyleSheet("font-size: 10px; color: #64748b;")
            box.addWidget(al_t)
            box.addWidget(al_d)

            row.addLayout(box)
            row.addStretch()
            row.addWidget(ic)
            layout.addLayout(row)

        btn_more = QPushButton("مشاهده همه هشدارها")
        btn_more.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 11px; font-weight: bold; padding: 6px;")
        layout.addWidget(btn_more, alignment=Qt.AlignCenter)
        return card

    def build_recent_shipments_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)

        t = QLabel("آخرین عملیات حمل")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        layout.addWidget(t)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["شماره حمل", "مبدا", "مقصد", "وضعیت", "سود خالص", "عملیات"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setStyleSheet("""
            QTableWidget {
                border: none;
                gridline-color: transparent;
                background-color: #ffffff;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                color: #64748b;
                border: none;
                padding: 6px;
                font-weight: bold;
                font-size: 11px;
            }
        """)

        data = [
            ("۱۴۰۴-۰۳۲۵", "تهران", "دبی", "در مسیر", "۲,۸۷۰,۰۰۰,۰۰۰", "#e0f2fe", "#0284c7"),
            ("۱۴۰۴-۰۳۲۴", "تبریز", "استانبول", "بارگیری شده", "۱,۹۵۰,۰۰۰,۰۰۰", "#dcfce7", "#10b981"),
            ("۱۴۰۴-۰۳۲۳", "مشهد", "بغداد", "انتظار بارگیری", "۹۸۰,۰۰۰,۰۰۰", "#fef3c7", "#f59e0b"),
            ("۱۴۰۴-۰۳۲۲", "اهواز", "کویت", "در مسیر", "۱,۴۷۰,۰۰۰,۰۰۰", "#e0f2fe", "#0284c7"),
            ("۱۴۰۴-۰۳۲۱", "شیراز", "دبی", "تحویل شده", "۳,۶۱۰,۰۰۰,۰۰۰", "#dcfce7", "#10b981")
        ]

        table.setRowCount(len(data))
        for row, item in enumerate(data):
            table.setItem(row, 0, QTableWidgetItem(item[0]))
            table.setItem(row, 1, QTableWidgetItem(item[1]))
            table.setItem(row, 2, QTableWidgetItem(item[2]))
            
            # برچسب وضعیت با استایل بج (Badge)
            status_lbl = QLabel(item[3])
            status_lbl.setAlignment(Qt.AlignCenter)
            status_lbl.setStyleSheet(f"background-color: {item[5]}; color: {item[6]}; border-radius: 6px; padding: 2px 6px; font-size: 10px; font-weight: bold;")
            table.setCellWidget(row, 3, status_lbl)
            
            table.setItem(row, 4, QTableWidgetItem(item[4]))
            
            # آیکون عملیات
            action_btn = QPushButton("👁")
            action_btn.setFixedSize(24, 24)
            action_btn.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 12px; background: transparent; color: #0284c7;")
            table.setCellWidget(row, 5, action_btn)

        layout.addWidget(table)

        btn_more = QPushButton("مشاهده همه عملیات‌ها")
        btn_more.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 11px; font-weight: bold; padding: 6px;")
        layout.addWidget(btn_more, alignment=Qt.AlignCenter)
        return card

    def build_recent_activities_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        t = QLabel("آخرین فعالیت‌ها")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #0f172a;")
        layout.addWidget(t)

        activities = [
            ("ثبت حمل جدید", "حمل شماره ۱۴۰۴-۰۳۲۵ ثبت شد", "۱۰ دقیقه پیش", "📦"),
            ("بارگیری انجام شد", "حمل شماره ۱۴۰۴-۰۳۱۴ بارگیری شد", "۲۵ دقیقه پیش", "🚚"),
            ("اسناد تکمیل شد", "اسناد حمل شماره ۱۴۰۴-۰۲۹۸ تکمیل شد", "۴۵ دقیقه پیش", "📄"),
            ("پرداخت ثبت شد", "پرداخت مبلغ ۲,۵۰۰,۰۰۰,۰۰۰ ریال ثبت شد", "۱ ساعت پیش", "💳")
        ]

        for title, desc, time_ago, icon in activities:
            row = QHBoxLayout()
            ic = QLabel(icon)
            ic.setFixedSize(30, 30)
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet("background-color: #f1f5f9; border-radius: 15px; font-size: 14px;")
            
            box = QVBoxLayout()
            box.setSpacing(2)
            act_t = QLabel(title)
            act_t.setStyleSheet("font-size: 12px; font-weight: bold; color: #0f172a;")
            act_d = QLabel(desc)
            act_d.setStyleSheet("font-size: 10px; color: #64748b;")
            box.addWidget(act_t)
            box.addWidget(act_d)

            time_lbl = QLabel(time_ago)
            time_lbl.setStyleSheet("font-size: 10px; color: #94a3b8;")

            row.addLayout(box)
            row.addStretch()
            row.addWidget(time_lbl)
            row.addWidget(ic)
            layout.addLayout(row)

        btn_more = QPushButton("مشاهده همه فعالیت‌ها")
        btn_more.setStyleSheet("color: #0284c7; background: transparent; border: none; font-size: 11px; font-weight: bold; padding: 6px;")
        layout.addWidget(btn_more, alignment=Qt.AlignCenter)
        return card
