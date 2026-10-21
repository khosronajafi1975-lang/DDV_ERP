import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QGridLayout, QPushButton, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox
)

class DG19SystemSettingsDashboardView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DDV ERP - تنظیمات سیستم (DG-19)")
        self.resize(1450, 950)
        self.setLayoutDirection(Qt.RightToLeft)
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #F8FAFC;")
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(16)
        
        # 1. Header Section
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 16px;
            }
        """)
        header_layout = QHBoxLayout(header_frame)
        
        title_layout = QVBoxLayout()
        title_label = QLabel("تنظیمات سیستم - DG19")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; border: none;")
        
        breadcrumb_label = QLabel("تنظیمات سیستم   <   داشبورد   <   🏠")
        breadcrumb_label.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(breadcrumb_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        icon_lbl = QLabel("⚙️")
        icon_lbl.setStyleSheet("font-size: 32px; background: #EFF6FF; color: #1D4ED8; padding: 12px; border-radius: 12px; border: 1px solid #DBEAFE;")
        header_layout.addWidget(icon_lbl)
        
        content_layout.addWidget(header_frame)
        
        # Subtitle description bar
        desc_box = QFrame()
        desc_box.setStyleSheet("background-color: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 8px 14px;")
        desc_lay = QHBoxLayout(desc_box)
        desc_lay.setContentsMargins(0, 0, 0, 0)
        
        info_icon = QLabel("ℹ️")
        info_icon.setStyleSheet("font-size: 14px; border: none; background: transparent;")
        desc_text = QLabel("مدیریت تنظیمات کلی سیستم، پارامترهای پیش‌فرض، قالب‌ها و گزینه‌های مختلف نرم‌افزار.")
        desc_text.setStyleSheet("font-size: 12px; color: #1E40AF; border: none; background: transparent;")
        
        desc_lay.addWidget(info_icon)
        desc_lay.addWidget(desc_text)
        desc_lay.addStretch()
        content_layout.addWidget(desc_box)
        
        # 2. Top KPI Cards (5 Cards)
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        
        kpis = [
            ("آخرین پشتیبان‌گیری", "1404/04/20 - 02:15", "موفق", "🕒"),
            ("سیاست‌های امنیتی", "24", "سیاست", "🛡️"),
            ("قالب‌ها و طرح‌ها", "18", "قالب", "🎨"),
            ("پارامترهای سیستم", "96", "مورد", "📋"),
            ("تنظیمات فعال", "128", "مورد", "⚙️")
        ]
        
        for title, val, unit, icon in kpis:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    border-radius: 10px;
                    padding: 12px;
                }
            """)
            c_lay = QHBoxLayout(card)
            
            icon_badge = QLabel(icon)
            icon_badge.setStyleSheet("font-size: 22px; border: none; padding: 4px;")
            c_lay.addWidget(icon_badge)
            
            v_lay = QVBoxLayout()
            v_lay.setSpacing(2)
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("font-size: 11px; color: #64748B; border: none;")
            
            num_lay = QHBoxLayout()
            num_lay.setSpacing(4)
            val_lbl = QLabel(val)
            val_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #0F172A; border: none;")
            unit_lbl = QLabel(unit)
            unit_lbl.setStyleSheet("font-size: 10px; color: #94A3B8; border: none;")
            num_lay.addWidget(val_lbl)
            num_lay.addWidget(unit_lbl)
            num_lay.addStretch()
            
            v_lay.addWidget(t_lbl)
            v_lay.addLayout(num_lay)
            c_lay.addLayout(v_lay)
            
            kpi_layout.addWidget(card)
            
        content_layout.addLayout(kpi_layout)
        
        # 3. Middle Section (3 Columns: Financial Settings, Numbering, Users & Access)
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(14)
        
        mid_layout.addWidget(self.build_financial_settings_panel(), 1)
        mid_layout.addWidget(self.build_numbering_panel(), 1)
        mid_layout.addWidget(self.build_users_access_panel(), 1)
        
        content_layout.addLayout(mid_layout)
        
        # 4. Bottom Section (4 Panels: Notifications, Appearance, Backup, Quick Actions)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(14)
        
        bottom_layout.addWidget(self.build_notifications_panel(), 1)
        bottom_layout.addWidget(self.build_appearance_panel(), 1)
        bottom_layout.addWidget(self.build_backup_panel(), 1)
        bottom_layout.addWidget(self.build_quick_actions_panel(), 1)
        
        content_layout.addLayout(bottom_layout)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setCentralWidget(central_widget)

    def build_financial_settings_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات مالی پیش‌فرض")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("💳")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        fields = [
            ("ارز پیش‌فرض", ["دلار آمریکا", "یورو", "درهم"]),
            ("واحد پول داخلی", ["IRR ریال", "تومان"]),
            ("نرخ مالیات ارزش افزوده", ["10 %", "9 %"]),
            ("دوره مالی پیش‌فرض", ["1404", "1403"]),
            ("روش گرد کردن", ["به نزدیک‌ترین ریال", "بدون گرد کردن"])
        ]
        
        for label_text, items in fields:
            row = QHBoxLayout()
            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-size: 11px; color: #475569; min-width: 100px; border: none;")
            combo = QComboBox()
            combo.addItems(items)
            combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
            row.addWidget(lbl)
            row.addWidget(combo)
            layout.addLayout(row)
            
        layout.addStretch()
        more_btn = QPushButton("مشاهده همه تنظیمات مالی  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_numbering_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        top_bar = QHBoxLayout()
        title = QLabel("تنظیمات اسناد و شماره‌گذاری")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("📄")
        icon.setStyleSheet("border: none;")
        top_bar.addWidget(title)
        top_bar.addWidget(icon)
        top_bar.addStretch()
        layout.addLayout(top_bar)
        
        table = QTableWidget(5, 5)
        table.setHorizontalHeaderLabels(["نوع سند", "پیش‌شماره", "الگوی شماره‌گذاری", "شماره بعدی", "وضعیت"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setStyleSheet("QTableWidget { border: none; font-size: 10px; color: #334155; } QHeaderView::section { background-color: #F8FAFC; color: #64748B; border: none; padding: 4px; font-weight: bold; }")
        
        data = [
            ("پرونده حمل", "SH", "YY/MM/DD/####", "1404/04/21/1256", "فعال"),
            ("فاکتور فروش", "INV", "INV-YY-####", "INV-1404-0895", "فعال"),
            ("فاکتور خرید", "PUR", "PUR-YY-####", "PUR-1404-0632", "فعال"),
            ("رسید پرداخت", "RCT", "RCT-YY-####", "RCT-1404-2210", "فعال"),
            ("رسید دریافت", "RCV", "RCV-YY-####", "RCV-1404-1987", "فعال")
        ]
        
        for row, (doc, pre, pat, nxt, status) in enumerate(data):
            table.setItem(row, 0, QTableWidgetItem(doc))
            table.setItem(row, 1, QTableWidgetItem(pre))
            table.setItem(row, 2, QTableWidgetItem(pat))
            table.setItem(row, 3, QTableWidgetItem(nxt))
            
            s_item = QTableWidgetItem(status)
            s_item.setTextAlignment(Qt.AlignCenter)
            s_item.setForeground(Qt.darkGreen)
            table.setItem(row, 4, s_item)
            
        layout.addWidget(table)
        
        more_btn = QPushButton("مشاهده همه الگوها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_users_access_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات کاربران و دسترسی‌ها")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("👥")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        fields = [
            ("سطح دسترسی پیش‌فرض کاربری جدید", ["کاربر عادی", "کاربر مهمان"]),
            ("دوره انقضای رمز عبور", ["90 روز", "60 روز"]),
            ("قفل خودکار پس از عدم فعالیت", ["30 دقیقه", "15 دقیقه"]),
            ("حداکثر تلاش ناموفق ورود", ["5 بار", "3 بار"])
        ]
        
        for label_text, items in fields:
            row = QHBoxLayout()
            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-size: 11px; color: #475569; min-width: 140px; border: none;")
            combo = QComboBox()
            combo.addItems(items)
            combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
            row.addWidget(lbl)
            row.addWidget(combo)
            layout.addLayout(row)
            
        # Checkbox for 2FA
        chk_row = QHBoxLayout()
        chk_lbl = QLabel("ورود دو مرحله‌ای")
        chk_lbl.setStyleSheet("font-size: 11px; color: #475569; border: none;")
        chk = QCheckBox()
        chk.setChecked(True)
        chk.setStyleSheet("QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #CBD5E1; } QCheckBox::indicator:checked { background-color: #2563EB; border-color: #2563EB; }")
        chk_row.addWidget(chk_lbl)
        chk_row.addStretch()
        chk_row.addWidget(chk)
        layout.addLayout(chk_row)
        
        layout.addStretch()
        more_btn = QPushButton("مدیریت کاربران و نقش‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_notifications_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات اعلان‌ها و پیام‌ها")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("📧")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        notifs = [
            ("اعلان ایمیل عملیات مهم", True),
            ("اعلان پیامکی", True),
            ("اعلان درون‌سیستمی", True),
            ("خلاصه روزانه گزارش‌ها", False)
        ]
        
        for n_title, checked in notifs:
            row = QHBoxLayout()
            lbl = QLabel(n_title)
            lbl.setStyleSheet("font-size: 11px; color: #334155; border: none;")
            chk = QCheckBox()
            chk.setChecked(checked)
            chk.setStyleSheet("QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #CBD5E1; } QCheckBox::indicator:checked { background-color: #2563EB; border-color: #2563EB; }")
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(chk)
            layout.addLayout(row)
            
        layout.addStretch()
        more_btn = QPushButton("تنظیمات اعلان‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_appearance_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات ظاهر و زبان")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("💻")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        fields = [
            ("زبان سیستم", ["فارسی", "English"]),
            ("تم رنگی", ["آبی (پیش‌فرض)", "تاریک", "سبز"]),
            ("تراکم نمایش", ["استاندارد", "فشرده"]),
            ("فونت سیستم", ["وزیر (پیش‌فرض)", "Tahoma"])
        ]
        
        for label_text, items in fields:
            row = QHBoxLayout()
            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-size: 11px; color: #475569; min-width: 90px; border: none;")
            combo = QComboBox()
            combo.addItems(items)
            combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 4px; font-size: 11px;")
            row.addWidget(lbl)
            row.addWidget(combo)
            layout.addLayout(row)
            
        # Dark mode toggle
        chk_row = QHBoxLayout()
        chk_lbl = QLabel("حالت تاریک")
        chk_lbl.setStyleSheet("font-size: 11px; color: #475569; border: none;")
        chk = QCheckBox()
        chk.setStyleSheet("QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #CBD5E1; } QCheckBox::indicator:checked { background-color: #2563EB; border-color: #2563EB; }")
        chk_row.addWidget(chk_lbl)
        chk_row.addStretch()
        chk_row.addWidget(chk)
        layout.addLayout(chk_row)
        
        more_btn = QPushButton("پیش‌نمایش قالب‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_backup_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات ذخیره‌سازی و پشتیبان")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("💾")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        path_box = QLineEdit("D:\\DDE\\Files")
        path_box.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px; background: #F8FAFC;")
        layout.addWidget(path_box)
        
        fields = [
            ("زمان‌بندی پشتیبان‌گیری خودکار", ["روزانه - 02:00", "هفتگی"]),
            ("مدت نگهداری پشتیبان‌ها", ["30 روز", "60 روز"])
        ]
        
        for label_text, items in fields:
            row = QHBoxLayout()
            lbl = QLabel(label_text)
            lbl.setStyleSheet("font-size: 10px; color: #475569; min-width: 110px; border: none;")
            combo = QComboBox()
            combo.addItems(items)
            combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 4px; font-size: 10px;")
            row.addWidget(lbl)
            row.addWidget(combo)
            layout.addLayout(row)
            
        toggles = [
            ("فشرده‌سازی پشتیبان‌ها", True),
            ("رمزگذاری پشتیبان‌ها", True)
        ]
        
        for t_title, checked in toggles:
            row = QHBoxLayout()
            lbl = QLabel(t_title)
            lbl.setStyleSheet("font-size: 10px; color: #334155; border: none;")
            chk = QCheckBox()
            chk.setChecked(checked)
            chk.setStyleSheet("QCheckBox::indicator { width: 14px; height: 14px; border-radius: 3px; border: 1px solid #CBD5E1; } QCheckBox::indicator:checked { background-color: #2563EB; border-color: #2563EB; }")
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(chk)
            layout.addLayout(row)
            
        more_btn = QPushButton("مدیریت پشتیبان‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_quick_actions_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title = QLabel("عملیات سریع")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        grid = QGridLayout()
        grid.setSpacing(8)
        
        actions = [
            ("تنظیمات سیستم", "⚙️"),
            ("تنظیم شرکت", "🏢"),
            ("تنظیمات شماره‌گذاری", "🔢"),
            ("مدیریت قالب‌ها", "🎨"),
            ("پاک‌سازی لاگ‌ها", "🗑️"),
            ("پشتیبان‌گیری دستی", "📥")
        ]
        
        for idx, (act_name, icon) in enumerate(actions):
            btn = QPushButton(f"{icon}\n{act_name}")
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F8FAFC;
                    border: 1px solid #E2E8F0;
                    border-radius: 8px;
                    padding: 8px;
                    font-size: 11px;
                    color: #334155;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #EFF6FF;
                    border-color: #BFDBFE;
                    color: #1D4ED8;
                }
            """)
            r = idx // 3
            c = idx % 3
            grid.addWidget(btn, r, c)
            
        layout.addLayout(grid)
        layout.addStretch()
        return panel

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG19SystemSettingsDashboardView()
    window.show()
    sys.exit(app.exec())
