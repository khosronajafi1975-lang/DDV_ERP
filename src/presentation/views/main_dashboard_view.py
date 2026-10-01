# filename: src/presentation/views/main_dashboard_view.py
"""
Main Dashboard View for DDVala ERP.
Faithful implementation of Dashboard Design matching UI Reference specifications.
Pure PySide6 implementation with native painting for charts (Zero external deps).
"""

from __future__ import annotations
import math
from typing import List, Tuple

from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QFont, QPainter, QColor, QPen, QBrush, QPainterPath
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QFrame, QScrollArea, QPushButton, QSizePolicy
)


# =====================================================================
# ۱. کامپوننت‌های اختصاصی چارت (رسم بومی با QPainter بدون نیاز به کتابخانه جانبی)
# =====================================================================

class DonutChartWidget(QWidget):
    """رسم نمودار دونات وضعیت پرونده‌ها با QPainter بومی"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(180, 180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        # داده‌های وضعیت پرونده‌ها مطابق تصویر
        self.data = [
            ("جدید", 214, QColor("#38bdf8")),          # آبی روشن
            ("در حال بررسی", 156, QColor("#fbbf24")),   # زرد/نارنجی
            ("در حال اجرا", 412, QColor("#3b82f6")),    # آبی پررنگ
            ("در انتظار اسناد", 128, QColor("#a855f7")),# بنفش
            ("در انتظار پرداخت", 98, QColor("#ec4899")), # صورتی
            ("تکمیل شده", 184, QColor("#10b981")),     # سبز
            ("بسته شده", 56, QColor("#ef4444")),       # قرمز
        ]
        self.total_count = sum(val for _, val, _ in self.data)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        size = min(rect.width(), rect.height()) - 20
        if size <= 0:
            return

        center_x = rect.width() / 2.0
        center_y = rect.height() / 2.0
        donut_rect = QRectF(center_x - size / 2.0, center_y - size / 2.0, size, size)

        start_angle = 90 * 16  # شروع از بالا
        for label, val, color in self.data:
            span_angle = int(-(val / self.total_count) * 360 * 16)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawPie(donut_rect, start_angle, span_angle)
            start_angle += span_angle

        # ایجاد حفره وسط برای حالت دونات
        hole_size = size * 0.62
        hole_rect = QRectF(center_x - hole_size / 2.0, center_y - hole_size / 2.0, hole_size, hole_size)
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawEllipse(hole_rect)

        # متن وسط دونات
        painter.setPen(QColor("#1e293b"))
        painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.25, hole_size, 25),
                         Qt.AlignmentFlag.AlignCenter, f"{self.total_count:,}")

        painter.setPen(QColor("#64748b"))
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(QRectF(hole_rect.x(), hole_rect.y() + hole_size * 0.52, hole_size, 20),
                         Qt.AlignmentFlag.AlignCenter, "پرونده")


class LineChartWidget(QWidget):
    """رسم نمودار روند درآمد و هزینه با QPainter بومی"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.months = ["آذر", "دی", "بهمن", "اسفند", "فروردین", "اردیبهشت"]
        self.income = [180, 420, 680, 850, 1100, 1245]
        self.expense = [120, 310, 520, 670, 780, 896]
        self.max_val = 1400

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        pad_left = 60
        pad_right = 25
        pad_top = 20
        pad_bottom = 30

        chart_w = rect.width() - pad_left - pad_right
        chart_h = rect.height() - pad_top - pad_bottom

        if chart_w <= 0 or chart_h <= 0:
            return

        # خطوط شبکه افقی و مقادیر محور Y
        painter.setFont(QFont("Segoe UI", 8))
        grid_steps = [0, 200, 400, 600, 800, 1000, 1200, 1400]
        for val in grid_steps:
            y = pad_top + chart_h - (val / self.max_val * chart_h)
            painter.setPen(QPen(QColor("#e2e8f0"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(pad_left, int(y), rect.width() - pad_right, int(y))
            
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(5, int(y + 4), pad_left - 10, 15, Qt.AlignmentFlag.AlignRight, f"{val:,}")

        # نقاط محور X و لیبل ماه‌ها
        n = len(self.months)
        x_points = []
        for i in range(n):
            x = pad_left + (i / (n - 1)) * chart_w
            x_points.append(x)
            painter.setPen(QColor("#64748b"))
            painter.drawText(int(x - 30), rect.height() - pad_bottom + 8, 60, 20, Qt.AlignmentFlag.AlignCenter, self.months[i])

        # رسم منحنی هزینه (قرمز / نارنجی)
        self._draw_trend_line(painter, x_points, self.expense, chart_h, pad_top, QColor("#ef4444"))

        # رسم منحنی درآمد (سبز)
        self._draw_trend_line(painter, x_points, self.income, chart_h, pad_top, QColor("#10b981"))

    def _draw_trend_line(self, painter: QPainter, x_pts: List[float], data: List[int], chart_h: float, pad_top: float, color: QColor):
        path = QPainterPath()
        points = []
        for i, val in enumerate(data):
            y = pad_top + chart_h - (val / self.max_val * chart_h)
            points.append(QPointF(x_pts[i], y))

        path.moveTo(points[0])
        for p in points[1:]:
            path.lineTo(p)

        pen = QPen(color, 2.5)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        # رسم گره‌ها (نقاط دایره‌ای روی خط)
        painter.setBrush(QBrush(QColor("#ffffff")))
        for p in points:
            painter.setPen(QPen(color, 2))
            painter.drawEllipse(p, 4, 4)


# =====================================================================
# ۲. کلاس اصلی داشبورد (MainDashboardView)
# =====================================================================

class MainDashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setStyleSheet("background-color: #f1f5f9;")
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # اسکرول اصلی داشبورد برای رزولوشن‌های مختلف
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setContentsMargins(20, 16, 20, 24)
        self.content_layout.setSpacing(18)

        # ساخت ردیف‌های مختلف داشبورد
        self._build_header_row()
        self._build_kpi_cards_row()
        self._build_middle_row()
        self._build_bottom_mini_cards_row()
        self._build_footer()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _build_header_row(self):
        """پیام خوش‌آمدگویی بالای داشبورد"""
        header_widget = QWidget()
        h_layout = QHBoxLayout(header_widget)
        h_layout.setContentsMargins(0, 0, 0, 0)

        right_box = QVBoxLayout()
        right_box.setSpacing(2)
        
        welcome_lbl = QLabel("خوش آمدید، مدیر سیستم")
        welcome_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        welcome_lbl.setStyleSheet("color: #1e293b;")

        last_login_lbl = QLabel("آخرین ورود: ۱۴۰۳/۰۳/۲۸ ۱۰:۳۰")
        last_login_lbl.setFont(QFont("Segoe UI", 8))
        last_login_lbl.setStyleSheet("color: #64748b;")

        right_box.addWidget(welcome_lbl)
        right_box.addWidget(last_login_lbl)

        h_layout.addLayout(right_box)
        h_layout.addStretch()
        self.content_layout.addWidget(header_widget)

    def _build_kpi_cards_row(self):
        """۵ کارت آماری رنگی بالای صفحه"""
        grid = QGridLayout()
        grid.setSpacing(12)

        cards_data = [
            {
                "title": "تعداد پرونده‌ها", "value": "1,248", "sub": "▲ ۲.۳٪ | نسبت به ماه قبل",
                "bg_start": "#0284c7", "bg_end": "#0369a1", "icon": "📁"
            },
            {
                "title": "درآمد کل (ریال)", "value": "1,245.8", "unit": "میلیارد", "sub": "▲ ۱۸.۷٪ | نسبت به ماه قبل",
                "bg_start": "#16a34a", "bg_end": "#15803d", "icon": "💲"
            },
            {
                "title": "هزینه کل (ریال)", "value": "896.4", "unit": "میلیارد", "sub": "▲ ۶.۲٪ | نسبت به ماه قبل",
                "bg_start": "#ea580c", "bg_end": "#c2410c", "icon": "➖"
            },
            {
                "title": "سود خالص (ریال)", "value": "349.4", "unit": "میلیارد", "sub": "▲ ۲۴.۸٪ | نسبت به ماه قبل",
                "bg_start": "#7c3aed", "bg_end": "#6d28d9", "icon": "📈"
            },
            {
                "title": "نرخ دلار (تومان)", "value": "59,850", "sub": "▲ ۱.۲٪ | نسبت به روز قبل",
                "bg_start": "#0d9488", "bg_end": "#0f766e", "icon": "💵"
            },
        ]

        for col, data in enumerate(cards_data):
            card = QFrame()
            card.setFixedHeight(120)
            card.setStyleSheet(f"""
                QFrame {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {data['bg_start']}, stop:1 {data['bg_end']});
                    border-radius: 12px;
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(14, 12, 14, 12)
            card_layout.setSpacing(4)

            # سطر بالای کارت (عنوان و آیکون)
            top_h = QHBoxLayout()
            title_l = QLabel(data["title"])
            title_l.setStyleSheet("color: rgba(255, 255, 255, 0.9); font-size: 11px; font-weight: 500;")
            
            icon_badge = QLabel(data["icon"])
            icon_badge.setStyleSheet("background: rgba(255, 255, 255, 0.2); border-radius: 14px; padding: 4px; font-size: 13px; color: white;")
            icon_badge.setFixedSize(28, 28)
            icon_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

            top_h.addWidget(title_l)
            top_h.addStretch()
            top_h.addWidget(icon_badge)
            card_layout.addLayout(top_h)

            # مقدار عددی
            val_h = QHBoxLayout()
            val_l = QLabel(data["value"])
            val_l.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            val_l.setStyleSheet("color: #ffffff;")
            val_h.addWidget(val_l)

            if "unit" in data:
                unit_l = QLabel(data["unit"])
                unit_l.setStyleSheet("color: rgba(255, 255, 255, 0.85); font-size: 10px; margin-top: 6px;")
                val_h.addWidget(unit_l)
            val_h.addStretch()
            card_layout.addLayout(val_h)

            card_layout.addStretch()

            # زیرنویس درصد تغییرات
            sub_l = QLabel(data["sub"])
            sub_l.setStyleSheet("color: rgba(255, 255, 255, 0.75); font-size: 9px;")
            card_layout.addWidget(sub_l)

            grid.addWidget(card, 0, col)

        self.content_layout.addLayout(grid)

    def _build_middle_row(self):
        """ردیف میانی شامل ۳ پنل: آخرین فعالیت‌ها، وضعیت پرونده‌ها، نمودار درآمد/هزینه"""
        h_layout = QHBoxLayout()
        h_layout.setSpacing(14)

        # ۱. آخرین فعالیت‌ها (سمت راست)
        activities_card = self._create_white_card("آخرین فعالیت‌ها", "مشاهده همه فعالیت‌ها")
        act_layout = activities_card.layout()
        
        events = [
            ("📁", "پرونده جدید شماره ۱۴۰۳/۰۳/۲۸-۱۴۰۳ ایجاد شد", "۱۰:۱۵"),
            ("🚚", "حمل جدید برای پرونده ۱۴۰۳/۰۳/۲۷-۱۱۲۲ ثبت شد", "۲ ساعت قبل"),
            ("📑", "فاکتور شماره ۱۴۰۳/۰۳/۲۵۶ صادر شد", "۳ ساعت قبل"),
            ("💲", "پرداخت به مبلغ ۲,۵۰۰,۰۰۰,۰۰۰ ریال ثبت شد", "۴ ساعت قبل"),
            ("📍", "موقعیت جدید برای حمل TRK-1403-221 ثبت شد", "۵ ساعت قبل"),
        ]
        for icon, text, time_str in events:
            row = QHBoxLayout()
            i_lbl = QLabel(icon)
            i_lbl.setStyleSheet("font-size: 14px;")
            t_lbl = QLabel(text)
            t_lbl.setStyleSheet("color: #334155; font-size: 11px;")
            time_lbl = QLabel(time_str)
            time_lbl.setStyleSheet("color: #94a3b8; font-size: 9px;")
            row.addWidget(i_lbl)
            row.addSpacing(6)
            row.addWidget(t_lbl)
            row.addStretch()
            row.addWidget(time_lbl)
            act_layout.addLayout(row)
        
        act_layout.addStretch()
        h_layout.addWidget(activities_card, 3)

        # ۲. وضعیت پرونده‌ها (دونات چارت + لجند)
        donut_card = self._create_white_card("وضعیت پرونده‌ها", "مشاهده همه پرونده‌ها")
        dc_layout = donut_card.layout()

        donut_content = QHBoxLayout()
        donut_widget = DonutChartWidget()
        donut_content.addWidget(donut_widget, 1)

        legend_layout = QVBoxLayout()
        legend_layout.setSpacing(4)
        for label, val, color in donut_widget.data:
            l_row = QHBoxLayout()
            dot = QLabel("■")
            dot.setStyleSheet(f"color: {color.name()}; font-size: 12px;")
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #475569; font-size: 10px;")
            v_lbl = QLabel(f"{val}")
            v_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            v_lbl.setStyleSheet("color: #1e293b;")
            l_row.addWidget(dot)
            l_row.addWidget(lbl)
            l_row.addStretch()
            l_row.addWidget(v_lbl)
            legend_layout.addLayout(l_row)

        donut_content.addLayout(legend_layout, 1)
        dc_layout.addLayout(donut_content)
        dc_layout.addStretch()
        h_layout.addWidget(donut_card, 3)

        # ۳. نمودار درآمد و هزینه
        trend_card = self._create_white_card("نمودار درآمد و هزینه", None, header_extra="۶ ماه اخیر ⌵")
        tc_layout = trend_card.layout()

        # لجند بالای نمودار
        legend_h = QHBoxLayout()
        legend_h.addStretch()
        l_inc = QLabel("— درآمد")
        l_inc.setStyleSheet("color: #10b981; font-weight: bold; font-size: 10px;")
        l_exp = QLabel("— هزینه")
        l_exp.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 10px; margin-right: 12px;")
        legend_h.addWidget(l_inc)
        legend_h.addWidget(l_exp)
        tc_layout.addLayout(legend_h)

        line_chart = LineChartWidget()
        tc_layout.addWidget(line_chart)
        h_layout.addWidget(trend_card, 4)

        self.content_layout.addLayout(h_layout)

    def _build_bottom_mini_cards_row(self):
        """ردیف پایینی شامل ۵ مینی‌کارت وضعیت"""
        grid = QGridLayout()
        grid.setSpacing(12)

        # ۱. اعلانات مهم
        c1 = self._create_mini_table_card("🔔 اعلانات مهم", "مشاهده همه اعلان‌ها", [
            ("وظایف من", "12", "#ef4444"),
            ("اسناد در انتظار", "7", "#ef4444"),
            ("پرداخت‌های معوق", "5", "#ef4444"),
            ("حمل‌های تاخیر دار", "3", "#ef4444"),
        ], is_badge=True)
        grid.addWidget(c1, 0, 0)

        # ۲. صندوق‌ها
        c2 = self._create_mini_table_card("🏦 صندوق‌ها", "مشاهده همه صندوق‌ها", [
            ("صندوق ریالی", "18,450,000,000", "#334155"),
            ("صندوق ارزی", "285,650 USD", "#334155"),
            ("صندوق یورو", "125,300 EUR", "#334155"),
            ("صندوق درهم", "92,150 AED", "#334155"),
        ])
        grid.addWidget(c2, 0, 1)

        # ۳. وضعیت اسناد
        c3 = self._create_mini_table_card("📑 وضعیت اسناد", "مشاهده همه اسناد", [
            ("اسناد کامل", "312", "#10b981"),
            ("اسناد ناقص", "128", "#f59e0b"),
            ("در انتظار دریافت", "85", "#3b82f6"),
            ("منقضی شده", "12", "#ef4444"),
        ], is_badge_num=True)
        grid.addWidget(c3, 0, 2)

        # ۴. وضعیت ترخیص
        c4 = self._create_mini_table_card("🏛️ وضعیت ترخیص", "مشاهده همه اظهارنامه‌ها", [
            ("در حال ترخیص", "42", "#f59e0b"),
            ("در انتظار مدارک", "18", "#f59e0b"),
            ("ترخیص شده", "97", "#10b981"),
            ("رد شده", "3", "#ef4444"),
        ], is_badge_num=True)
        grid.addWidget(c4, 0, 3)

        # ۵. وضعیت حمل‌ها
        c5 = self._create_mini_table_card("🚚 وضعیت حمل‌ها", "مشاهده همه حمل‌ها", [
            ("حمل دریایی", "78", "#3b82f6"),
            ("حمل در انتظار", "23", "#f59e0b"),
            ("حمل تکمیل شده", "156", "#10b981"),
            ("حمل لغو شده", "5", "#ef4444"),
        ], is_badge_num=True)
        grid.addWidget(c5, 0, 4)

        self.content_layout.addLayout(grid)

    def _create_white_card(self, title: str, footer_link: str | None = None, header_extra: str | None = None) -> QFrame:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # هدر کارت
        h_box = QHBoxLayout()
        t_lbl = QLabel(title)
        t_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        t_lbl.setStyleSheet("color: #1e293b; border: none;")
        h_box.addWidget(t_lbl)
        h_box.addStretch()

        if header_extra:
            he_lbl = QLabel(header_extra)
            he_lbl.setStyleSheet("color: #64748b; font-size: 9px; background: #f1f5f9; padding: 2px 6px; border-radius: 4px;")
            h_box.addWidget(he_lbl)

        layout.addLayout(h_box)

        # فوتر کارت در صورت وجود لینک
        if footer_link:
            f_box = QHBoxLayout()
            f_box.addStretch()
            link_btn = QPushButton(f"⟨ {footer_link}")
            link_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            link_btn.setStyleSheet("""
                QPushButton {
                    border: none;
                    background: transparent;
                    color: #2563eb;
                    font-size: 9px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    color: #1d4ed8;
                    text-decoration: underline;
                }
            """)
            f_box.addWidget(link_btn)
            layout.addLayout(f_box)

        return card

    def _create_mini_table_card(self, title: str, footer_link: str, items: List[Tuple[str, str, str]], is_badge: bool = False, is_badge_num: bool = False) -> QFrame:
        card = self._create_white_card(title, footer_link)
        layout = card.layout()

        # درج آیتم‌ها قبل از لینک فوتر
        for label, val, color in items:
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #475569; font-size: 10px; border: none;")
            row.addWidget(lbl)
            row.addStretch()

            if is_badge:
                val_badge = QLabel(val)
                val_badge.setStyleSheet(f"""
                    background-color: {color};
                    color: white;
                    font-size: 9px;
                    font-weight: bold;
                    border-radius: 8px;
                    padding: 1px 7px;
                """)
                row.addWidget(val_badge)
            elif is_badge_num:
                val_badge = QLabel(val)
                val_badge.setStyleSheet(f"""
                    background-color: #f1f5f9;
                    color: {color};
                    font-size: 9px;
                    font-weight: bold;
                    border-radius: 4px;
                    padding: 2px 6px;
                """)
                row.addWidget(val_badge)
            else:
                val_lbl = QLabel(val)
                val_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                val_lbl.setStyleSheet(f"color: {color}; border: none;")
                row.addWidget(val_lbl)

            layout.insertLayout(layout.count() - 1, row)

        return card

    def _build_footer(self):
        footer_layout = QHBoxLayout()
        ver_lbl = QLabel("D.D.Vala ERP - Version 1.0.0")
        ver_lbl.setStyleSheet("color: #94a3b8; font-size: 9px;")
        copy_lbl = QLabel("کلیه حقوق محفوظ است © ۱۴۰۳")
        copy_lbl.setStyleSheet("color: #94a3b8; font-size: 9px;")
        
        footer_layout.addWidget(ver_lbl)
        footer_layout.addStretch()
        footer_layout.addWidget(copy_lbl)
        self.content_layout.addLayout(footer_layout)
