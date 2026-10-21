import sys
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QGridLayout, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView
)

# ویجت رسم نمودار روند پیگیری‌های ارتباطی
class CommunicationTrendChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(140)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        padding_x = 35
        padding_y = 20
        
        # رسم خطوط گرید افقی
        grid_pen = QPen(QColor("#E2E8F0"), 1, Qt.DashLine)
        painter.setPen(grid_pen)
        for i in range(4):
            y = int(padding_y + i * (h - 2 * padding_y) / 3)
            painter.drawLine(padding_x, y, w - padding_x, y)
            
        points = [
            (padding_x, h - 50),
            (padding_x + (w - 2 * padding_x) * 0.16, h - 80),
            (padding_x + (w - 2 * padding_x) * 0.33, h - 65),
            (padding_x + (w - 2 * padding_x) * 0.50, h - 95),
            (padding_x + (w - 2 * padding_x) * 0.66, h - 70),
            (padding_x + (w - 2 * padding_x) * 0.83, h - 85),
            (w - padding_x, h - 110)
        ]
        
        # رسم خط نمودار
        line_pen = QPen(QColor("#2563EB"), 2.5)
        painter.setPen(line_pen)
        for i in range(len(points) - 1):
            painter.drawLine(int(points[i][0]), int(points[i][1]), int(points[i+1][0]), int(points[i+1][1]))
            
        # رسم نقاط
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        for pt in points:
            painter.setPen(QPen(QColor("#1D4ED8"), 2))
            painter.drawEllipse(QPointF(pt[0], pt[1]), 4.5, 4.5)

# ویجت شبیه‌ساز نقشه تعاملی
class MiniWorldMapWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #F1F5F9; border-radius: 8px; border: 1px solid #E2E8F0;")
        self.setMinimumHeight(160)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # شبیه‌ساز قاره‌ها به صورت وکتور ملایم
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#E2E8F0"))
        painter.drawRoundedRect(int(w * 0.15), int(h * 0.2), int(w * 0.25), int(h * 0.55), 15, 15)
        painter.drawRoundedRect(int(w * 0.45), int(h * 0.15), int(w * 0.45), int(h * 0.65), 18, 18)
        
        # خطوط فرضی پرواز/ارتباطات
        curve_pen = QPen(QColor("#93C5FD"), 1.8, Qt.DashLine)
        painter.setPen(curve_pen)
        painter.drawLine(int(w * 0.22), int(h * 0.45), int(w * 0.52), int(h * 0.35))
        painter.drawLine(int(w * 0.52), int(h * 0.35), int(w * 0.72), int(h * 0.55))
        
        # رسم پین‌های موقعیت
        pins = [
            (int(w * 0.22), int(h * 0.45), "#1E40AF"),  # آبی: شریک استراتژیک
            (int(w * 0.52), int(h * 0.35), "#059669"),  # سبز: شریک تجاری
            (int(w * 0.72), int(h * 0.55), "#7C3AED"),  # بنفش: شریک عادی
            (int(w * 0.82), int(h * 0.70), "#F59E0B")   # زرد: در حال مذاکره
        ]
        for px, py, color in pins:
            painter.setBrush(QColor(color))
            painter.setPen(QPen(QColor("#FFFFFF"), 2))
            painter.drawEllipse(px, py, 11, 11)

class DG20ForeignRelationsDashboardView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DDV ERP - مدیریت ارتباطات خارجی (DG-20)")
        self.resize(1450, 960)
        self.setLayoutDirection(Qt.RightToLeft)
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #F8FAFC;")
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(14)
        
        # 1. هدر ماژول
        content_layout.addWidget(self.build_header())
        
        # نوار توضیحات
        content_layout.addWidget(self.build_desc_box())
        
        # 2. ردیف کارت‌های شاخص عملکرد (KPI) - ۶ کارت
        content_layout.addLayout(self.build_kpi_row())
        
        # 3. ردیف میانی: جداول (آخرین مکاتبات، جلسات پیش‌رو، شرکای کلیدی)
        content_layout.addLayout(self.build_tables_row())
        
        # 4. ردیف نمودارها (نقشه، دونات وضعیت قراردادها، پیگیری‌های ارتباطی)
        content_layout.addLayout(self.build_charts_row())
        
        # 5. نوار عملیات سریع در پایین
        content_layout.addWidget(self.build_quick_actions())
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setCentralWidget(central_widget)

    def build_header(self):
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 14px 18px;
            }
        """)
        header_layout = QHBoxLayout(header_frame)
        
        title_layout = QVBoxLayout()
        title_label = QLabel("مدیریت ارتباطات خارجی - DG20")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; border: none;")
        
        breadcrumb_label = QLabel("مدیریت ارتباطات خارجی   <   داشبورد   <   🏠")
        breadcrumb_label.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(breadcrumb_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        icon_lbl = QLabel("🌐")
        icon_lbl.setStyleSheet("font-size: 32px; background: #EFF6FF; color: #1D4ED8; padding: 10px 14px; border-radius: 12px; border: 1px solid #DBEAFE;")
        header_layout.addWidget(icon_lbl)
        
        return header_frame

    def build_desc_box(self):
        desc_box = QFrame()
        desc_box.setStyleSheet("background-color: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 8px 14px;")
        desc_lay = QHBoxLayout(desc_box)
        desc_lay.setContentsMargins(0, 0, 0, 0)
        
        info_icon = QLabel("ℹ️")
        info_icon.setStyleSheet("font-size: 14px; border: none; background: transparent;")
        desc_text = QLabel("مدیریت مشتریان و شرکای بین‌المللی، مکاتبات، جلسات، قراردادها و پیگیری‌های ارتباطی")
        desc_text.setStyleSheet("font-size: 12px; color: #1E40AF; border: none; background: transparent;")
        
        desc_lay.addWidget(info_icon)
        desc_lay.addWidget(desc_text)
        desc_lay.addStretch()
        return desc_box

    def build_kpi_row(self):
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        
        kpis = [
            ("بروزرسانی آخرین ارتباط", "1404/04/20", "10:25", "🕒"),
            ("کشورها", "72", "کشور", "🌐"),
            ("جلسات پیش رو", "8", "جلسه", "📅"),
            ("مکاتبات امروز", "12", "مورد", "✉️"),
            ("قراردادهای فعال", "56", "قرارداد", "🤝"),
            ("شرکای بین المللی", "134", "مجموع", "👥")
        ]
        
        for title, val, unit, icon in kpis:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    border-radius: 10px;
                    padding: 12px 14px;
                }
            """)
            c_lay = QHBoxLayout(card)
            
            icon_badge = QLabel(icon)
            icon_badge.setStyleSheet("font-size: 24px; border: none; padding: 4px;")
            c_lay.addWidget(icon_badge)
            
            v_lay = QVBoxLayout()
            v_lay.setSpacing(2)
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("font-size: 11px; color: #64748B; border: none;")
            
            num_lay = QHBoxLayout()
            num_lay.setSpacing(4)
            val_lbl = QLabel(val)
            val_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #0F172A; border: none;")
            unit_lbl = QLabel(unit)
            unit_lbl.setStyleSheet("font-size: 10px; color: #94A3B8; border: none;")
            num_lay.addWidget(val_lbl)
            num_lay.addWidget(unit_lbl)
            num_lay.addStretch()
            
            v_lay.addWidget(t_lbl)
            v_lay.addLayout(num_lay)
            c_lay.addLayout(v_lay)
            
            kpi_layout.addWidget(card)
            
        return kpi_layout

    def build_tables_row(self):
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(12)
        
        # 1. جدول آخرین مکاتبات
        panel1 = self.create_card_container("آخرین مکاتبات", "✉️")
        table1 = QTableWidget(5, 3)
        table1.setHorizontalHeaderLabels(["نوع", "طرف مقابل", "تاریخ/ساعت"])
        table1.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table1.verticalHeader().setVisible(False)
        self.apply_table_style(table1)
        
        corrs = [
            ("📩 ارسالی", "Ocean استعلام نرخ", "1404/04/20\n09:45"),
            ("📥 دریافتی", "پاسخ پیشنهاد همکاری", "1404/04/20\n08:15"),
            ("📩 ارسالی", "درخواست مدارک", "1404/04/19\n16:30"),
            ("📥 دریافتی", "تأیید شرایط قرارداد", "1404/04/19\n11:20"),
            ("📩 ارسالی", "دعوت به جلسه آنلاین", "1404/04/18\n14:05")
        ]
        for r, (typ, partner, dt) in enumerate(corrs):
            table1.setItem(r, 0, QTableWidgetItem(typ))
            table1.setItem(r, 1, QTableWidgetItem(partner))
            table1.setItem(r, 2, QTableWidgetItem(dt))
            
        panel1.layout().addWidget(table1)
        btn1 = QPushButton("مشاهده همه مکاتبات  >")
        btn1.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        panel1.layout().addWidget(btn1)
        mid_layout.addWidget(panel1, 3)
        
        # 2. جدول جلسات پیش رو
        panel2 = self.create_card_container("جلسات پیش رو", "📅")
        table2 = QTableWidget(5, 5)
        table2.setHorizontalHeaderLabels(["نوع", "طرف مقابل", "موضوع", "ساعت", "تاریخ"])
        table2.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table2.verticalHeader().setVisible(False)
        self.apply_table_style(table2)
        
        meetings = [
            ("حضوری", "Ocean Global Ltd", "بررسی همکاری‌های جدید", "10:00", "1404/04/21"),
            ("آنلاین", "Trans Eurasia LLC", "مذاکره قرارداد حمل ریلی", "15:30", "1404/04/22"),
            ("حضوری", "Silk Road Logistics", "بررسی وضعیت پروژه‌ها", "11:00", "1404/04/23"),
            ("آنلاین", "Blue Sea Shipping", "جلسه معرفی خدمات", "09:30", "1404/04/24"),
            ("حضوری", "Global Freight Corp", "ارزیابی عملکرد سال 1403", "14:00", "1404/04/25")
        ]
        for r, (typ, partner, subj, tm, dt) in enumerate(meetings):
            table2.setItem(r, 0, QTableWidgetItem(typ))
            table2.setItem(r, 1, QTableWidgetItem(partner))
            table2.setItem(r, 2, QTableWidgetItem(subj))
            table2.setItem(r, 3, QTableWidgetItem(tm))
            table2.setItem(r, 4, QTableWidgetItem(dt))
            
        panel2.layout().addWidget(table2)
        btn2 = QPushButton("مشاهده همه جلسات  >")
        btn2.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        panel2.layout().addWidget(btn2)
        mid_layout.addWidget(panel2, 4)
        
        # 3. جدول شرکای کلیدی
        panel3 = self.create_card_container("شرکای کلیدی", "👥")
        table3 = QTableWidget(5, 4)
        table3.setHorizontalHeaderLabels(["نوع رابطه", "امتیاز", "کشور", "نام شرکت"])
        table3.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table3.verticalHeader().setVisible(False)
        self.apply_table_style(table3)
        
        partners = [
            ("استراتژیک", "★★★★★", "🇹🇷 ترکیه", "Ocean Global Ltd"),
            ("استراتژیک", "★★★★☆", "🇷🇺 روسیه", "Trans Eurasia LLC"),
            ("تجاری", "★★★★☆", "🇨🇳 چین", "Blue Sea Shipping"),
            ("تجاری", "★★★☆☆", "🇰🇿 قزاقستان", "Silk Road Logistics"),
            ("عادی", "★★★☆☆", "🇦🇪 امارات", "Global Freight Corp")
        ]
        for r, (rel, score, country, name) in enumerate(partners):
            table3.setItem(r, 0, QTableWidgetItem(rel))
            sc_item = QTableWidgetItem(score)
            sc_item.setForeground(QColor("#F59E0B"))
            table3.setItem(r, 1, sc_item)
            table3.setItem(r, 2, QTableWidgetItem(country))
            table3.setItem(r, 3, QTableWidgetItem(name))
            
        panel3.layout().addWidget(table3)
        btn3 = QPushButton("مشاهده همه شرکا  >")
        btn3.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        panel3.layout().addWidget(btn3)
        mid_layout.addWidget(panel3, 4)
        
        return mid_layout

    def build_charts_row(self):
        row = QHBoxLayout()
        row.setSpacing(12)
        
        # ۱. نقشه ارتباطات بین المللی
        map_panel = self.create_card_container("نقشه ارتباطات بین‌المللی", "🗺️")
        map_widget = MiniWorldMapWidget()
        map_panel.layout().addWidget(map_widget)
        
        legend_layout = QHBoxLayout()
        legend_layout.setSpacing(8)
        legends = [
            ("شریک استراتژیک", "#1E40AF"),
            ("شریک تجاری", "#059669"),
            ("شریک عادی", "#7C3AED"),
            ("در حال مذاکره", "#F59E0B")
        ]
        for text, color in legends:
            lbl = QLabel(f"● {text}")
            lbl.setStyleSheet(f"color: {color}; font-size: 10px; font-weight: bold; border: none;")
            legend_layout.addWidget(lbl)
            
        map_panel.layout().addLayout(legend_layout)
        row.addWidget(map_panel, 3)
        
        # ۲. وضعیت قراردادها (نمودار دایره‌ای شبیه‌سازی دونات)
        contracts_panel = self.create_card_container("وضعیت قراردادها", "📑")
        con_layout = QHBoxLayout()
        
        donut_box = QFrame()
        donut_box.setFixedSize(110, 110)
        donut_box.setStyleSheet("""
            background: qconicalgradient(cx:0.5, cy:0.5, angle:90,
                stop:0.0 #2563EB, stop:0.42 #2563EB,
                stop:0.421 #10B981, stop:0.63 #10B981,
                stop:0.631 #F59E0B, stop:0.77 #F59E0B,
                stop:0.771 #6366F1, stop:0.89 #6366F1,
                stop:0.891 #EF4444, stop:1.0 #EF4444);
            border-radius: 55px;
        """)
        d_in = QVBoxLayout(donut_box)
        d_in.setContentsMargins(15, 15, 15, 15)
        inner_circle = QFrame()
        inner_circle.setStyleSheet("background-color: #FFFFFF; border-radius: 40px;")
        ic_lay = QVBoxLayout(inner_circle)
        ic_lay.setContentsMargins(0, 0, 0, 0)
        num_lbl = QLabel("56")
        num_lbl.setAlignment(Qt.AlignCenter)
        num_lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #1E293B; border: none;")
        desc_lbl = QLabel("قرارداد فعال")
        desc_lbl.setAlignment(Qt.AlignCenter)
        desc_lbl.setStyleSheet("font-size: 9px; color: #64748B; border: none;")
        ic_lay.addWidget(num_lbl)
        ic_lay.addWidget(desc_lbl)
        d_in.addWidget(inner_circle)
        con_layout.addWidget(donut_box)
        
        # لیست راهنمای وضعیت‌ها
        status_vbox = QVBoxLayout()
        status_vbox.setSpacing(4)
        c_items = [
            ("در حال اجرا", "24 (42%)", "#2563EB"),
            ("پیش‌نویس", "12 (21%)", "#10B981"),
            ("در انتظار تایید", "8 (14%)", "#F59E0B"),
            ("به پایان رسیده", "7 (12%)", "#6366F1"),
            ("متوقف شده", "5 (9%)", "#EF4444")
        ]
        for name, pct, col in c_items:
            r_lay = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {col}; font-size: 12px; border: none;")
            n_lbl = QLabel(name)
            n_lbl.setStyleSheet("font-size: 10px; color: #334155; border: none;")
            p_lbl = QLabel(pct)
            p_lbl.setStyleSheet("font-size: 10px; font-weight: bold; color: #475569; border: none;")
            r_lay.addWidget(dot)
            r_lay.addWidget(n_lbl)
            r_lay.addStretch()
            r_lay.addWidget(p_lbl)
            status_vbox.addLayout(r_lay)
            
        con_layout.addLayout(status_vbox)
        contracts_panel.layout().addLayout(con_layout)
        
        btn_c = QPushButton("مشاهده همه قراردادها  >")
        btn_c.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        contracts_panel.layout().addWidget(btn_c)
        row.addWidget(contracts_panel, 3)
        
        # ۳. پیگیری‌های ارتباطی
        follow_panel = self.create_card_container("پیگیری‌های ارتباطی", "📈")
        
        # کامبوباکس بازه زمانی با رنگ فونت مشکی و پس‌زمینه سفید
        combo_box = QHBoxLayout()
        combo_box.addStretch()
        time_filter = QComboBox()
        time_filter.addItems(["30 روز اخیر", "60 روز اخیر", "امسال"])
        time_filter.setStyleSheet("""
            QComboBox {
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 3px 8px;
                font-size: 11px;
                background-color: #FFFFFF;
                color: #000000;
            }
            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #000000;
                selection-background-color: #EFF6FF;
                selection-color: #000000;
            }
        """)
        combo_box.addWidget(time_filter)
        follow_panel.layout().addLayout(combo_box)
        
        trend = CommunicationTrendChart()
        follow_panel.layout().addWidget(trend)
        
        # ریز آمار تماس/ایمیل/جلسه
        stats_h = QHBoxLayout()
        sub_stats = [
            ("سایر", "9", "💬"),
            ("جلسه", "14", "📅"),
            ("ایمیل", "67", "✉️"),
            ("تماس", "23", "📞")
        ]
        for s_title, s_val, s_ic in sub_stats:
            sb = QFrame()
            sb.setStyleSheet("background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 4px;")
            sb_lay = QVBoxLayout(sb)
            sb_lay.setSpacing(2)
            ic_t = QLabel(f"{s_ic} {s_title}")
            ic_t.setAlignment(Qt.AlignCenter)
            ic_t.setStyleSheet("font-size: 9px; color: #64748B; border: none;")
            val_t = QLabel(s_val)
            val_t.setAlignment(Qt.AlignCenter)
            val_t.setStyleSheet("font-size: 12px; font-weight: bold; color: #0F172A; border: none;")
            sb_lay.addWidget(ic_t)
            sb_lay.addWidget(val_t)
            stats_h.addWidget(sb)
            
        follow_panel.layout().addLayout(stats_h)
        btn_f = QPushButton("گزارش کامل  >")
        btn_f.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        follow_panel.layout().addWidget(btn_f)
        row.addWidget(follow_panel, 4)
        
        return row

    def build_quick_actions(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QHBoxLayout(panel)
        layout.setSpacing(10)
        
        actions = [
            ("افزودن شریک", "👤➕"),
            ("مکاتبه جدید", "✉️➕"),
            ("برنامه‌ریزی جلسه", "📅➕"),
            ("قرارداد جدید", "📑➕"),
            ("ثبت فرصت همکاری", "🤝"),
            ("ثبت یادداشت", "📝"),
            ("گزارش ارتباطات", "📊"),
            ("مدیریت اسناد", "📁"),
            ("تنظیمات ماژول", "⚙️")
        ]
        
        for name, ic in actions:
            btn = QPushButton(f"{ic}\n{name}")
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F8FAFC;
                    border: 1px solid #E2E8F0;
                    border-radius: 8px;
                    padding: 8px;
                    font-size: 11px;
                    color: #334155;
                    font-weight: bold;
                    min-width: 90px;
                }
                QPushButton:hover {
                    background-color: #EFF6FF;
                    border-color: #BFDBFE;
                    color: #1D4ED8;
                }
            """)
            layout.addWidget(btn)
            
        return panel

    def create_card_container(self, title, icon):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        lay = QVBoxLayout(panel)
        lay.setSpacing(10)
        
        t_box = QHBoxLayout()
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        i_lbl = QLabel(icon)
        i_lbl.setStyleSheet("font-size: 14px; border: none;")
        t_box.addWidget(t_lbl)
        t_box.addWidget(i_lbl)
        t_box.addStretch()
        lay.addLayout(t_box)
        return panel

    def apply_table_style(self, table):
        table.setStyleSheet("""
            QTableWidget {
                border: none;
                font-size: 11px;
                color: #334155;
                gridline-color: #F1F5F9;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #64748B;
                border: none;
                padding: 6px;
                font-weight: bold;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 4px;
            }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG20ForeignRelationsDashboardView()
    window.show()
    sys.exit(app.exec())
