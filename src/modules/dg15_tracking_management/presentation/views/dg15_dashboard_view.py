# -*- coding: utf-8 -*-
"""
DG-15 Tracking Management Dashboard View
DDV ERP Industrial System - RTL Gold Standard
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
    QFrame, QPushButton, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QFont


class DonutChartWidget(QWidget):
    """ویجت اختصاصی رسم چارت دونات مدرن با تفکیک درصد و بخش مرکزی"""
    def __init__(self, segments, center_val="", center_sub="", parent=None):
        super().__init__(parent)
        self.segments = segments  # List of tuples: (percentage, QColor)
        self.center_val = center_val
        self.center_sub = center_sub
        self.setMinimumSize(130, 130)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        side = min(width, height) - 16
        rect = QRectF((width - side) / 2, (height - side) / 2, side, side)
        
        start_angle = 90 * 16
        hole_factor = 0.68
        
        for percent, color in self.segments:
            span_angle = int(-(percent / 100.0) * 360 * 16)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawPie(rect, start_angle, span_angle)
            start_angle += span_angle
            
        # رسم حفره داخلی دونات
        inner_side = side * hole_factor
        inner_rect = QRectF((width - inner_side) / 2, (height - inner_side) / 2, inner_side, inner_side)
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawEllipse(inner_rect)
        
        # متن مرکزی
        if self.center_val:
            painter.setPen(QColor("#1E293B"))
            val_font = QFont("Segoe UI", 13, QFont.Bold)
            painter.setFont(val_font)
            painter.drawText(inner_rect.adjusted(0, -10, 0, -10), Qt.AlignCenter, self.center_val)
            
        if self.center_sub:
            painter.setPen(QColor("#64748B"))
            sub_font = QFont("Segoe UI", 8)
            painter.setFont(sub_font)
            painter.drawText(inner_rect.adjusted(0, 16, 0, 16), Qt.AlignCenter, self.center_sub)


class HorizontalBarWidget(QWidget):
    """ویجت رسم نوارهای افقی آماری تاخیرات"""
    def __init__(self, items, parent=None):
        super().__init__(parent)
        self.items = items  # List of tuples: (label, percent_val, color_hex)
        self.setLayoutDirection(Qt.RightToLeft)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(8)
        
        for label, val, color in self.items:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(8)
            
            lbl = QLabel(label)
            lbl.setStyleSheet("color: #334155; font-size: 11px; font-weight: 500;")
            lbl.setFixedWidth(85)
            row_layout.addWidget(lbl)
            
            # نوار پیشرفت
            bar_container = QFrame()
            bar_container.setFixedHeight(10)
            bar_container.setStyleSheet("background-color: #F1F5F9; border-radius: 5px;")
            
            bar_fill_layout = QHBoxLayout(bar_container)
            bar_fill_layout.setContentsMargins(0, 0, 0, 0)
            bar_fill_layout.setSpacing(0)
            
            bar_fill = QFrame()
            bar_fill.setStyleSheet(f"background-color: {color}; border-radius: 5px;")
            bar_fill_layout.addWidget(bar_fill, val)
            
            spacer = QFrame()
            spacer.setStyleSheet("background: transparent;")
            bar_fill_layout.addWidget(spacer, 100 - val)
            
            row_layout.addWidget(bar_container, 1)
            
            val_lbl = QLabel(f"{val}%")
            val_lbl.setStyleSheet("color: #1E293B; font-size: 11px; font-weight: bold;")
            val_lbl.setFixedWidth(30)
            row_layout.addWidget(val_lbl)
            
            layout.addLayout(row_layout)


class DG15DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: #F8FAFC; }")

        container = QWidget()
        container.setLayoutDirection(Qt.RightToLeft)
        container.setStyleSheet("background-color: #F8FAFC;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 25)
        layout.setSpacing(16)

        # ۱. هدر اصلی داشبورد
        header_card = self.create_header()
        layout.addWidget(header_card)

        # ۲. نوار آبی راهنما / اطلاعیه
        info_bar = self.create_info_bar()
        layout.addWidget(info_bar)

        # ۳. ردیف ۶ کارت شاخص‌های کلیدی (KPI)
        kpi_row = self.create_kpi_row()
        layout.addLayout(kpi_row)

        # ۴. ردیف میانی: رویدادها | محموله‌ها در حال مسیر | نقشه زنده
        mid_row = self.create_mid_row()
        layout.addLayout(mid_row)

        # ۵. ردیف سوم: تحلیل‌ها و چارت‌های عملکردی
        analytics_row = self.create_analytics_row()
        layout.addLayout(analytics_row)

        # ۶. ردیف کارت‌های ابزار و عملیات پایین صفحه
        bottom_row = self.create_bottom_action_cards()
        layout.addLayout(bottom_row)

        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area)

    def apply_card_style(self, frame):
        frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)
        shadow = QGraphicsDropShadowEffect(frame)
        shadow.setBlurRadius(14)
        shadow.setColor(QColor(0, 0, 0, 8))
        shadow.setOffset(0, 3)
        frame.setGraphicsEffect(shadow)

    def create_header(self):
        header_card = QFrame()
        self.apply_card_style(header_card)
        h_layout = QHBoxLayout(header_card)
        h_layout.setContentsMargins(24, 18, 24, 18)

        # بخش سمت راست: عنوان و مسیر صفحه
        right_box = QVBoxLayout()
        right_box.setSpacing(4)
        
        title = QLabel("مدیریت رهگیری - DG15")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #0F172A; border: none;")
        right_box.addWidget(title)
        
        breadcrumb = QLabel("داشبورد   ›   مدیریت رهگیری")
        breadcrumb.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        right_box.addWidget(breadcrumb)
        
        h_layout.addLayout(right_box)
        h_layout.addStretch()

        # بخش سمت چپ: بنر آیکون رهگیری
        icon_box = QFrame()
        icon_box.setFixedSize(54, 54)
        icon_box.setStyleSheet("""
            QFrame {
                background-color: #EFF6FF;
                border: 1px solid #BFDBFE;
                border-radius: 12px;
            }
        """)
        ib_layout = QVBoxLayout(icon_box)
        ib_layout.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel("📍")
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 24px; border: none;")
        ib_layout.addWidget(icon_lbl)
        
        h_layout.addWidget(icon_box)
        return header_card

    def create_info_bar(self):
        bar = QFrame()
        bar.setFixedHeight(44)
        bar.setStyleSheet("""
            QFrame {
                background-color: #F0F7FF;
                border: 1px solid #BAE6FD;
                border-radius: 8px;
            }
        """)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(8)

        info_icon = QLabel("ℹ️")
        info_icon.setStyleSheet("font-size: 14px; border: none;")
        layout.addWidget(info_icon)

        text = QLabel("رهگیری لحظه‌ای محموله‌ها، وسایل نقلیه و کانتینرها در سراسر مسیر حمل و نقل")
        text.setStyleSheet("color: #0369A1; font-size: 12px; font-weight: 600; border: none;")
        layout.addWidget(text)
        layout.addStretch()
        return bar

    def create_kpi_card(self, title, count, subtitle, icon, icon_bg, icon_border):
        card = QFrame()
        card.setFixedHeight(105)
        self.apply_card_style(card)
        
        layout = QHBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # متن‌ها
        text_vbox = QVBoxLayout()
        text_vbox.setSpacing(2)
        text_vbox.setAlignment(Qt.AlignVCenter)
        
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("color: #475569; font-size: 11px; font-weight: 500; border: none;")
        text_vbox.addWidget(t_lbl)
        
        c_lbl = QLabel(str(count))
        c_lbl.setStyleSheet("color: #0F172A; font-size: 20px; font-weight: 800; border: none;")
        text_vbox.addWidget(c_lbl)
        
        s_lbl = QLabel(subtitle)
        s_lbl.setStyleSheet("color: #64748B; font-size: 10px; border: none;")
        text_vbox.addWidget(s_lbl)
        
        layout.addLayout(text_vbox)
        layout.addStretch()

        # باکس آیکون
        icon_box = QFrame()
        icon_box.setFixedSize(44, 44)
        icon_box.setStyleSheet(f"""
            QFrame {{
                background-color: {icon_bg};
                border: 1px solid {icon_border};
                border-radius: 22px;
            }}
        """)
        ib_layout = QVBoxLayout(icon_box)
        ib_layout.setContentsMargins(0, 0, 0, 0)
        i_lbl = QLabel(icon)
        i_lbl.setAlignment(Qt.AlignCenter)
        i_lbl.setStyleSheet("font-size: 18px; border: none;")
        ib_layout.addWidget(i_lbl)

        layout.addWidget(icon_box)
        return card

    def create_kpi_row(self):
        row = QHBoxLayout()
        row.setSpacing(12)

        # از راست به چپ دقیقاً بر اساس تصویر:
        cards_data = [
            ("تحویل امروز", "18", "محموله", "✓", "#DCFCE7", "#86EFAC"),
            ("تاخیر بحرانی", "8", "مورد", "⚠️", "#FEE2E2", "#FCA5A5"),
            ("توقف برنامه‌ریزی شده", "22", "توقف", "⏱️", "#E0F2FE", "#BAE6FD"),
            ("کانتینر فعال", "64", "کانتینر", "📦", "#F1F5F9", "#CBD5E1"),
            ("وسایل نقلیه فعال", "84", "دستگاه", "🚚", "#EFF6FF", "#BFDBFE"),
            ("محموله در مسیر", "126", "محموله", "🚛", "#F8FAFC", "#E2E8F0"),
        ]

        for item in cards_data:
            c = self.create_kpi_card(*item)
            row.addWidget(c)

        return row

    def create_mid_row(self):
        row = QHBoxLayout()
        row.setSpacing(14)

        # راست: آخرین رویدادهای رهگیری (وزن ۳)
        events_card = self.create_events_section()
        row.addWidget(events_card, 3)

        # وسط: محموله‌های در حال مسیر (وزن ۵)
        shipments_card = self.create_active_shipments_section()
        row.addWidget(shipments_card, 5)

        # چپ: نقشه رهگیری زنده (وزن ۴)
        map_card = self.create_live_map_section()
        row.addWidget(map_card, 4)

        return row

    def create_events_section(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(10)

        # هدر
        header = QHBoxLayout()
        t = QLabel("آخرین رویدادهای رهگیری")
        t.setStyleSheet("font-weight: 700; font-size: 13px; color: #1E293B; border: none;")
        header.addWidget(t)
        header.addStretch()
        
        btn = QPushButton("مشاهده همه")
        btn.setStyleSheet("color: #2563EB; font-size: 11px; background: transparent; border: none; font-weight: bold;")
        header.addWidget(btn)
        vbox.addLayout(header)

        # اقلام رویدادها
        events = [
            ("تحویل به مقصد", "تهران - ایران", "SHIP-1404-125", "10:15", "1404/04/20", "✓", "#DCFCE7", "#16A34A"),
            ("خروج از بندر مبدا", "شانگهای - چین", "SHIP-1404-089", "08:40", "1404/04/20", "⚓", "#DBEAFE", "#2563EB"),
            ("حرکت از مبدا", "دبی - امارات", "SHIP-1404-057", "06:25", "1404/04/20", "🚚", "#E0F2FE", "#0284C7"),
            ("در گمرک", "ساری - ترکیه", "SHIP-1404-083", "03:10", "1404/04/20", "🏢", "#FFEDD5", "#EA580C"),
            ("تاخیر در مسیر", "جاده قزوین - زنجان", "SHIP-1404-041", "01:45", "1404/04/20", "⚠️", "#FEE2E2", "#DC2626")
        ]

        for title, loc, ship_code, time_str, date_str, icon, bg, fg in events:
            item_frame = QFrame()
            item_frame.setStyleSheet("background-color: #F8FAFC; border: 1px solid #F1F5F9; border-radius: 8px;")
            i_layout = QHBoxLayout(item_frame)
            i_layout.setContentsMargins(8, 6, 8, 6)
            i_layout.setSpacing(8)

            # آیکون
            ic = QLabel(icon)
            ic.setFixedSize(26, 26)
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet(f"background-color: {bg}; color: {fg}; border-radius: 13px; font-size: 11px; border: none;")
            i_layout.addWidget(ic)

            # اطلاعات رویداد
            info_vbox = QVBoxLayout()
            info_vbox.setSpacing(1)
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #1E293B; border: none;")
            info_vbox.addWidget(t_lbl)
            
            sub_lbl = QLabel(f"{loc} • {ship_code}")
            sub_lbl.setStyleSheet("font-size: 9px; color: #64748B; border: none;")
            info_vbox.addWidget(sub_lbl)
            i_layout.addLayout(info_vbox)
            i_layout.addStretch()

            # زمان و تاریخ
            time_vbox = QVBoxLayout()
            time_vbox.setSpacing(1)
            time_vbox.setAlignment(Qt.AlignRight)
            tm = QLabel(time_str)
            tm.setStyleSheet("font-size: 10px; font-weight: bold; color: #334155; border: none;")
            time_vbox.addWidget(tm)
            dt = QLabel(date_str)
            dt.setStyleSheet("font-size: 9px; color: #94A3B8; border: none;")
            time_vbox.addWidget(dt)
            i_layout.addLayout(time_vbox)

            vbox.addWidget(item_frame)

        vbox.addStretch()
        
        more_btn = QPushButton("مشاهده همه رویدادها  ›")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; background: transparent; border: none; text-align: center;")
        vbox.addWidget(more_btn)
        return card

    def create_active_shipments_section(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(10)

        # هدر
        header = QHBoxLayout()
        t = QLabel("محموله‌های در حال مسیر")
        t.setStyleSheet("font-weight: 700; font-size: 13px; color: #1E293B; border: none;")
        header.addWidget(t)
        header.addStretch()
        
        btn = QPushButton("مشاهده همه")
        btn.setStyleSheet("color: #2563EB; font-size: 11px; background: transparent; border: none; font-weight: bold;")
        header.addWidget(btn)
        vbox.addLayout(header)

        # جدول محموله‌ها
        table = QTableWidget()
        table.setRowCount(5)
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["شماره حمل", "مبدا", "مقصد", "نوع حمل", "وضعیت", "ETA"])
        table.verticalHeader().setVisible(False)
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
                font-weight: bold;
                border: none;
                padding: 6px;
                font-size: 10px;
            }
        """)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        table_data = [
            ("SHIP-1404-125", "شانگهای - چین", "تهران - ایران", "🚢", "در مسیر", "#2563EB", "#EFF6FF", "1404/04/25\n10:30"),
            ("SHIP-1404-089", "دبی - امارات", "مسکو - روسیه", "🚚", "در مسیر", "#2563EB", "#EFF6FF", "1404/04/22\n18:00"),
            ("SHIP-1404-067", "استانبول - ترکیه", "تهران - ایران", "🚚", "توقف در گمرک", "#D97706", "#FEF3C7", "1404/04/21\n14:20"),
            ("SHIP-1404-063", "بندر عباس - ایران", "تفلیس - گرجستان", "🚚", "تاخیر", "#DC2626", "#FEE2E2", "1404/04/20\n09:15"),
            ("SHIP-1404-041", "نینگبو - چین", "دبی - امارات", "🚢", "در مسیر", "#2563EB", "#EFF6FF", "1404/04/24\n16:45")
        ]

        for row_idx, row in enumerate(table_data):
            code_item = QTableWidgetItem(row[0])
            code_item.setTextAlignment(Qt.AlignCenter)
            code_item.setForeground(QColor("#0F172A"))
            table.setItem(row_idx, 0, code_item)

            src_item = QTableWidgetItem(row[1])
            src_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row_idx, 1, src_item)

            dst_item = QTableWidgetItem(row[2])
            dst_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row_idx, 2, dst_item)

            type_item = QTableWidgetItem(row[3])
            type_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row_idx, 3, type_item)

            # بچ وضعیت
            status_container = QWidget()
            s_layout = QHBoxLayout(status_container)
            s_layout.setContentsMargins(2, 2, 2, 2)
            s_layout.setAlignment(Qt.AlignCenter)
            
            badge = QLabel(row[4])
            badge.setStyleSheet(f"""
                color: {row[5]};
                background-color: {row[6]};
                border-radius: 4px;
                padding: 3px 8px;
                font-size: 10px;
                font-weight: bold;
            """)
            s_layout.addWidget(badge)
            table.setCellWidget(row_idx, 4, status_container)

            eta_item = QTableWidgetItem(row[7])
            eta_item.setTextAlignment(Qt.AlignCenter)
            eta_item.setFont(QFont("Segoe UI", 9))
            table.setItem(row_idx, 5, eta_item)

        vbox.addWidget(table)
        
        more_btn = QPushButton("مشاهده همه محموله‌ها  ›")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; background: transparent; border: none; text-align: center;")
        vbox.addWidget(more_btn)
        return card

    def create_live_map_section(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(10)

        # عنوان
        title = QLabel("نقشه رهگیری زنده")
        title.setStyleSheet("font-weight: 700; font-size: 13px; color: #1E293B; border: none;")
        vbox.addWidget(title)

        # المان شماتیک نقشه و دکمه‌های زوم
        map_box = QFrame()
        map_box.setStyleSheet("""
            QFrame {
                background-color: #F8FAFC;
                border: 1px dashed #CBD5E1;
                border-radius: 8px;
            }
        """)
        m_layout = QVBoxLayout(map_box)
        m_layout.setContentsMargins(10, 10, 10, 10)
        
        # کنترل زوم
        zoom_frame = QFrame()
        zoom_frame.setFixedSize(26, 52)
        zoom_frame.setStyleSheet("background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 4px;")
        z_layout = QVBoxLayout(zoom_frame)
        z_layout.setContentsMargins(0, 0, 0, 0)
        z_layout.setSpacing(0)
        
        btn_plus = QPushButton("+")
        btn_plus.setStyleSheet("border: none; font-weight: bold; font-size: 12px; color: #475569;")
        btn_minus = QPushButton("-")
        btn_minus.setStyleSheet("border: none; font-weight: bold; font-size: 12px; color: #475569;")
        z_layout.addWidget(btn_plus)
        z_layout.addWidget(btn_minus)
        
        m_layout.addWidget(zoom_frame, 0, Qt.AlignLeft | Qt.AlignTop)
        
        # برچسب شماتیک وسط نقشه
        center_lbl = QLabel("🗺️ نمای زنده مسیرهای ترانزیتی فعال")
        center_lbl.setAlignment(Qt.AlignCenter)
        center_lbl.setStyleSheet("color: #94A3B8; font-size: 12px; border: none;")
        m_layout.addWidget(center_lbl, 1)

        vbox.addWidget(map_box, 1)

        # لژند (راهنمای رنگی نقشه)
        legend_row = QHBoxLayout()
        legend_row.setSpacing(10)

        legend_items = [
            ("تحویل", "#22C55E"),
            ("تاخیر", "#EF4444"),
            ("توقف", "#F97316"),
            ("در مسیر", "#3B82F6"),
            ("مبدا", "#10B981")
        ]

        for text, color in legend_items:
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 10px; border: none;")
            lbl = QLabel(text)
            lbl.setStyleSheet("font-size: 10px; color: #64748B; border: none;")
            legend_row.addWidget(dot)
            legend_row.addWidget(lbl)

        legend_row.addStretch()
        
        btn_all_routes = QPushButton("نمایش تمام مسیرها")
        btn_all_routes.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 10px;
                color: #334155;
            }
        """)
        legend_row.addWidget(btn_all_routes)

        vbox.addLayout(legend_row)
        return card

    def create_analytics_row(self):
        row = QHBoxLayout()
        row.setSpacing(14)

        # ۱. موقعیت لحظه‌ای وسایل نقلیه (راست)
        vehicles_card = self.create_vehicles_position_card()
        row.addWidget(vehicles_card, 3)

        # ۲. تاخیرات به تفکیک علت
        delays_card = self.create_delays_breakdown_card()
        row.addWidget(delays_card, 3)

        # ۳. میانگین زمان حمل
        avg_time_card = self.create_avg_time_card()
        row.addWidget(avg_time_card, 2)

        # ۴. عملکرد به موقع
        ontime_card = self.create_ontime_card()
        row.addWidget(ontime_card, 2)

        # ۵. وضعیت حمل و نقل (چپ)
        status_card = self.create_transport_status_card()
        row.addWidget(status_card, 3)

        return row

    def create_vehicles_position_card(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(10)

        t = QLabel("موقعیت لحظه‌ای وسایل نقلیه")
        t.setStyleSheet("font-weight: 700; font-size: 12px; color: #1E293B; border: none;")
        vbox.addWidget(t)

        h_layout = QHBoxLayout()
        
        # دونات وسط
        chart = DonutChartWidget([(64, QColor("#10B981")), (22, QColor("#F59E0B")), (10, QColor("#3B82F6")), (4, QColor("#94A3B8"))], "84", "دستگاه فعال")
        chart.setFixedSize(110, 110)
        h_layout.addWidget(chart)

        # لژند و آمار
        stats_vbox = QVBoxLayout()
        stats_vbox.setSpacing(4)
        items = [
            ("در حال حرکت", "54", "#10B981"),
            ("متوقف", "18", "#F59E0B"),
            ("توقف برنامه‌ریزی شده", "8", "#3B82F6"),
            ("آفلاین", "4", "#94A3B8"),
        ]
        for name, val, color in items:
            line = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 9px; border: none;")
            nl = QLabel(name)
            nl.setStyleSheet("font-size: 10px; color: #475569; border: none;")
            vl = QLabel(val)
            vl.setStyleSheet("font-size: 10px; font-weight: bold; color: #0F172A; border: none;")
            line.addWidget(dot)
            line.addWidget(nl)
            line.addStretch()
            line.addWidget(vl)
            stats_vbox.addLayout(line)

        h_layout.addLayout(stats_vbox)
        vbox.addLayout(h_layout)

        link_btn = QPushButton("مشاهده تمام وسایل نقلیه  ›")
        link_btn.setStyleSheet("color: #2563EB; font-size: 10px; background: transparent; border: none; text-align: center;")
        vbox.addWidget(link_btn)
        return card

    def create_delays_breakdown_card(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(8)

        t = QLabel("تاخیرات به تفکیک علت")
        t.setStyleSheet("font-weight: 700; font-size: 12px; color: #1E293B; border: none;")
        vbox.addWidget(t)

        bars = [
            ("شرایط جوی", 32, "#3B82F6"),
            ("ترافیک و جاده", 28, "#60A5FA"),
            ("گمرک", 20, "#93C5FD"),
            ("مشکلات عملیاتی", 12, "#BFDBFE"),
            ("سایر", 8, "#DBEAFE")
        ]
        bar_widget = HorizontalBarWidget(bars)
        vbox.addWidget(bar_widget)

        link_btn = QPushButton("مشاهده تحلیل کامل  ›")
        link_btn.setStyleSheet("color: #2563EB; font-size: 10px; background: transparent; border: none; text-align: center;")
        vbox.addWidget(link_btn)
        return card

    def create_avg_time_card(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(6)
        vbox.setAlignment(Qt.AlignCenter)

        t = QLabel("میانگین زمان حمل (روز)")
        t.setStyleSheet("font-weight: 700; font-size: 11px; color: #1E293B; border: none;")
        vbox.addWidget(t, 0, Qt.AlignCenter)

        val_row = QHBoxLayout()
        val_row.setAlignment(Qt.AlignCenter)
        
        ic = QLabel("🚚")
        ic.setStyleSheet("font-size: 26px; border: none; margin-left: 6px;")
        val_row.addWidget(ic)

        num = QLabel("12.6")
        num.setStyleSheet("font-size: 24px; font-weight: 800; color: #0F172A; border: none;")
        val_row.addWidget(num)
        
        unit = QLabel("روز")
        unit.setStyleSheet("font-size: 10px; color: #64748B; border: none; margin-top: 8px;")
        val_row.addWidget(unit)

        vbox.addLayout(val_row)

        badge = QLabel("↓ 1.2% نسبت به دوره قبل")
        badge.setStyleSheet("color: #DC2626; font-size: 10px; font-weight: 600; border: none;")
        vbox.addWidget(badge, 0, Qt.AlignCenter)
        return card

    def create_ontime_card(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(6)
        vbox.setAlignment(Qt.AlignCenter)

        t = QLabel("عملکرد به موقع")
        t.setStyleSheet("font-weight: 700; font-size: 11px; color: #1E293B; border: none;")
        vbox.addWidget(t, 0, Qt.AlignCenter)

        chart = DonutChartWidget([(87, QColor("#2563EB")), (13, QColor("#E2E8F0"))], "87%", "")
        chart.setFixedSize(85, 85)
        vbox.addWidget(chart, 0, Qt.AlignCenter)

        badge = QLabel("↑ 6% نسبت به دوره قبل")
        badge.setStyleSheet("color: #16A34A; font-size: 10px; font-weight: 600; border: none;")
        vbox.addWidget(badge, 0, Qt.AlignCenter)
        return card

    def create_transport_status_card(self):
        card = QFrame()
        self.apply_card_style(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(14, 14, 14, 14)
        vbox.setSpacing(8)

        t = QLabel("وضعیت حمل و نقل")
        t.setStyleSheet("font-weight: 700; font-size: 12px; color: #1E293B; border: none;")
        vbox.addWidget(t)

        h_layout = QHBoxLayout()
        chart = DonutChartWidget([(42, QColor("#10B981")), (36, QColor("#3B82F6")), (14, QColor("#F59E0B")), (8, QColor("#EF4444"))])
        chart.setFixedSize(95, 95)
        h_layout.addWidget(chart)

        stats_vbox = QVBoxLayout()
        stats_vbox.setSpacing(3)
        items = [
            ("تحویل شده", "42%", "#10B981"),
            ("در مسیر", "36%", "#3B82F6"),
            ("در توقف", "14%", "#F59E0B"),
            ("تاخیر", "8%", "#EF4444"),
        ]
        for name, val, color in items:
            line = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 9px; border: none;")
            nl = QLabel(name)
            nl.setStyleSheet("font-size: 10px; color: #475569; border: none;")
            vl = QLabel(val)
            vl.setStyleSheet("font-size: 10px; font-weight: bold; color: #0F172A; border: none;")
            line.addWidget(dot)
            line.addWidget(nl)
            line.addStretch()
            line.addWidget(vl)
            stats_vbox.addLayout(line)

        h_layout.addLayout(stats_vbox)
        vbox.addLayout(h_layout)
        return card

    def create_bottom_action_cards(self):
        row = QHBoxLayout()
        row.setSpacing(12)

        # ۷ کارت ابزار پایین صفحه از راست به چپ
        actions = [
            ("تنظیمات رهگیری", "تنظیمات و اعلان‌ها", "⚙️"),
            ("گزارش عملکرد", "گزارش‌های رهگیری", "📈"),
            ("هشدارها و تاخیرها", "مشاهده هشدارها", "🔔"),
            ("نقشه زنده", "نمایش مسیرها", "🗺️"),
            ("رهگیری کانتینر", "جستجوی کانتینر", "📦"),
            ("رهگیری وسیله نقلیه", "جستجوی وسیله نقلیه", "🚚"),
            ("رهگیری محموله", "جستجوی سریع محموله", "🔍")
        ]

        for title, sub, icon in actions:
            card = QFrame()
            card.setFixedHeight(95)
            self.apply_card_style(card)
            
            c_layout = QVBoxLayout(card)
            c_layout.setContentsMargins(10, 10, 10, 10)
            c_layout.setSpacing(4)
            c_layout.setAlignment(Qt.AlignCenter)

            ic = QLabel(icon)
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet("font-size: 20px; border: none;")
            c_layout.addWidget(ic)

            tl = QLabel(title)
            tl.setAlignment(Qt.AlignCenter)
            tl.setStyleSheet("font-size: 11px; font-weight: bold; color: #1E293B; border: none;")
            c_layout.addWidget(tl)

            sl = QLabel(sub)
            sl.setAlignment(Qt.AlignCenter)
            sl.setStyleSheet("font-size: 9px; color: #64748B; border: none;")
            c_layout.addWidget(sl)

            row.addWidget(card)

        return row
