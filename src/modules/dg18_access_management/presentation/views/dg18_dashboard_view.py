import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QGridLayout, QPushButton, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox
)

class DG18AccessManagementDashboardView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DDV ERP - مدیریت دسترسی‌ها (DG-18)")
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
        title_label = QLabel("مدیریت دسترسی‌ها - DG18")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; border: none;")
        
        breadcrumb_label = QLabel("مدیریت دسترسی‌ها   <   داشبورد   <   🏠")
        breadcrumb_label.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(breadcrumb_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        icon_lbl = QLabel("🛡️")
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
        desc_text = QLabel("تعریف و مدیریت کاربران، نقش‌ها، مجوزها و سیاست‌های دسترسی در سیستم.")
        desc_text.setStyleSheet("font-size: 12px; color: #1E40AF; border: none; background: transparent;")
        
        desc_lay.addWidget(info_icon)
        desc_lay.addWidget(desc_text)
        desc_lay.addStretch()
        content_layout.addWidget(desc_box)
        
        # 2. Top KPI Cards (6 Cards)
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        
        kpis = [
            ("کل کاربران", "86", "کاربر فعال", "👥"),
            ("نقش‌ها", "14", "نقش تعریف شده", "🛡️"),
            ("مجوزها", "326", "مجوز سیستمی", "🔑"),
            ("کاربران آنلاین", "12", "اکنون آنلاین", "👤"),
            ("ورود ناموفق امروز", "5", "تلاش ناموفق", "🔒"),
            ("آخرین ورود سیستم", "10:15", "امروز", "🕒")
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
            icon_badge.setStyleSheet("font-size: 20px; border: none; padding: 4px;")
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
            
        content_layout.addLayout(kpi_layout)
        
        # 3. Middle Section (3 Columns: System Users, Roles & Access, Permissions Structure)
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(14)
        
        mid_layout.addWidget(self.build_users_panel(), 1)
        mid_layout.addWidget(self.build_roles_panel(), 1)
        mid_layout.addWidget(self.build_permissions_panel(), 1)
        
        content_layout.addLayout(mid_layout)
        
        # 4. Bottom Section (3 Panels: Access Policies, Activity Log, Quick Actions)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(14)
        
        bottom_layout.addWidget(self.build_policies_panel(), 1)
        bottom_layout.addWidget(self.build_activity_panel(), 1)
        bottom_layout.addWidget(self.build_quick_actions_panel(), 1)
        
        content_layout.addLayout(bottom_layout)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setCentralWidget(central_widget)

    def build_users_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        top_bar = QHBoxLayout()
        title = QLabel("کاربران سیستم")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        top_bar.addWidget(title)
        top_bar.addStretch()
        
        filter_combo = QComboBox()
        filter_combo.addItems(["همه", "فعال", "غیرفعال"])
        filter_combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px 8px; font-size: 11px;")
        top_bar.addWidget(filter_combo)
        layout.addLayout(top_bar)
        
        search_box = QLineEdit()
        search_box.setPlaceholderText("🔍 جستجو در کاربران...")
        search_box.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
        layout.addWidget(search_box)
        
        table = QTableWidget(6, 4)
        table.setHorizontalHeaderLabels(["نام کاربر", "نقش", "وضعیت", "آخرین ورود"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setStyleSheet("QTableWidget { border: none; font-size: 11px; color: #334155; } QHeaderView::section { background-color: #F8FAFC; color: #64748B; border: none; padding: 6px; font-weight: bold; }")
        
        users_data = [
            ("مدیر سیستم", "مدیر ارشد", "فعال", "10:15 امروز"),
            ("علی محمدی", "کارشناس عملیات", "فعال", "09:42 امروز"),
            ("سارا یوسفی", "کارشناس مالی", "فعال", "08:55 امروز"),
            ("محمد رضایی", "کارشناس بازرگانی", "فعال", "دیروز دیروز"),
            ("نرگس احمدی", "کارشناس ترخیص", "فعال", "دیروز دیروز"),
            ("حسین کریمی", "کاربر انبار", "غیرفعال", "2 روز قبل")
        ]
        
        for row, (name, role, status, last_in) in enumerate(users_data):
            table.setItem(row, 0, QTableWidgetItem(name))
            table.setItem(row, 1, QTableWidgetItem(role))
            
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignCenter)
            if status == "فعال":
                status_item.setForeground(Qt.darkGreen)
            else:
                status_item.setForeground(Qt.red)
            table.setItem(row, 2, status_item)
            
            table.setItem(row, 3, QTableWidgetItem(last_in))
            
        layout.addWidget(table)
        
        more_btn = QPushButton("مشاهده همه کاربران  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_roles_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        top_bar = QHBoxLayout()
        title = QLabel("نقش‌ها و سطح دسترسی")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        top_bar.addWidget(title)
        top_bar.addStretch()
        
        btn_new = QPushButton("+ نقش جدید")
        btn_new.setStyleSheet("background-color: #2563EB; color: #FFFFFF; border-radius: 6px; padding: 4px 10px; font-size: 11px; font-weight: bold;")
        top_bar.addWidget(btn_new)
        layout.addLayout(top_bar)
        
        filter_bar = QHBoxLayout()
        f_combo = QComboBox()
        f_combo.addItems(["همه وضعیت‌ها", "فعال", "غیرفعال"])
        f_combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px 8px; font-size: 11px;")
        filter_bar.addWidget(f_combo)
        layout.addLayout(filter_bar)
        
        table = QTableWidget(6, 5)
        table.setHorizontalHeaderLabels(["نام نقش", "تعداد کاربران", "سطح دسترسی", "وضعیت", "عملیات"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setStyleSheet("QTableWidget { border: none; font-size: 11px; color: #334155; } QHeaderView::section { background-color: #F8FAFC; color: #64748B; border: none; padding: 6px; font-weight: bold; }")
        
        roles_data = [
            ("مدیر ارشد", "2", "کامل", "فعال"),
            ("مدیر مالی", "3", "بالا", "فعال"),
            ("مدیر عملیات", "4", "بالا", "فعال"),
            ("کارشناس مالی", "8", "متوسط", "فعال"),
            ("کارشناس عملیات", "15", "متوسط", "فعال"),
            ("کاربر انبار", "9", "پایین", "غیرفعال")
        ]
        
        for row, (r_name, count, level, status) in enumerate(roles_data):
            table.setItem(row, 0, QTableWidgetItem(r_name))
            
            c_item = QTableWidgetItem(count)
            c_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 1, c_item)
            
            l_item = QTableWidgetItem(level)
            l_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 2, l_item)
            
            s_item = QTableWidgetItem(status)
            s_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 3, s_item)
            
            btn_act = QPushButton("•••")
            btn_act.setStyleSheet("border: 1px solid #E2E8F0; border-radius: 4px; padding: 2px 6px; color: #64748B;")
            table.setCellWidget(row, 4, btn_act)
            
        layout.addWidget(table)
        
        more_btn = QPushButton("مشاهده همه نقش‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_permissions_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title = QLabel("ساختار مجوزها")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        search_box = QLineEdit()
        search_box.setPlaceholderText("🔍 جستجو در مجوزها...")
        search_box.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
        layout.addWidget(search_box)
        
        all_chk = QCheckBox("همه مجوزها")
        all_chk.setChecked(True)
        layout.addWidget(all_chk)
        
        perms = [
            ("مدیریت پرونده‌ها (Shipment)", "28"),
            ("مدیریت مشتریان (CRM)", "24"),
            ("مدیریت شرکا و نمایندگان", "18"),
            ("مدیریت کالا", "22"),
            ("مدیریت ناوگان", "26"),
            ("مدیریت رانندگان", "20"),
            ("مدیریت مالی و حسابداری", "42")
        ]
        
        for p_name, p_count in perms:
            row = QHBoxLayout()
            chk = QCheckBox(f"📁  {p_name}")
            chk.setChecked(True)
            chk.setStyleSheet("font-size: 11px; color: #334155; border: none;")
            
            badge = QLabel(p_count)
            badge.setStyleSheet("font-size: 10px; font-weight: bold; color: #1D4ED8; background-color: #EFF6FF; padding: 2px 8px; border-radius: 6px;")
            
            row.addWidget(chk)
            row.addStretch()
            row.addWidget(badge)
            layout.addLayout(row)
            
        layout.addStretch()
        more_btn = QPushButton("مشاهده همه مجوزها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_policies_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)
        
        title = QLabel("سیاست‌های دسترسی")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        policies = [
            ("احراز هویت دو مرحله‌ای", True),
            ("قفل حساب بعد از 5 بار ورود ناموفق", True),
            ("تغییر رمز عبور هر 90 روز", True),
            ("انقضای خودکار نشست بعد از 30 دقیقه", True)
        ]
        
        for p_title, checked in policies:
            row = QHBoxLayout()
            lbl = QLabel(p_title)
            lbl.setStyleSheet("font-size: 12px; color: #334155; border: none;")
            
            chk = QCheckBox()
            chk.setChecked(checked)
            chk.setStyleSheet("QCheckBox::indicator { width: 18px; height: 18px; border-radius: 4px; border: 1px solid #CBD5E1; } QCheckBox::indicator:checked { background-color: #2563EB; border-color: #2563EB; }")
            
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(chk)
            layout.addLayout(row)
            
        layout.addStretch()
        more_btn = QPushButton("تنظیمات سیاست‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_activity_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title = QLabel("گزارش فعالیت کاربران")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        table = QTableWidget(4, 4)
        table.setHorizontalHeaderLabels(["زمان", "ماژول", "عملیات", "کاربر"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setStyleSheet("QTableWidget { border: none; font-size: 11px; color: #334155; } QHeaderView::section { background-color: #F8FAFC; color: #64748B; border: none; padding: 6px; font-weight: bold; }")
        
        act_data = [
            ("10:12 امروز", "مدیریت پرونده‌ها", "ایجاد پرونده جدید", "علی محمدی"),
            ("09:58 امروز", "مدیریت مالی", "ثبت فاکتور خرید", "سارا یوسفی"),
            ("09:40 امروز", "مدیریت مشتریان", "به‌روزرسانی اطلاعات مشتری", "محمد رضایی"),
            ("16:25 دیروز", "مدیریت ترخیص", "ویرایش اظهارنامه", "نرگس احمدی")
        ]
        
        for row, (time, mod, op, user) in enumerate(act_data):
            table.setItem(row, 0, QTableWidgetItem(time))
            table.setItem(row, 1, QTableWidgetItem(mod))
            table.setItem(row, 2, QTableWidgetItem(op))
            table.setItem(row, 3, QTableWidgetItem(user))
            
        layout.addWidget(table)
        
        more_btn = QPushButton("مشاهده گزارش کامل  >")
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
            ("افزودن کاربر جدید", "👤"),
            ("افزودن نقش جدید", "🛡️"),
            ("افزودن مجوز جدید", "🔑"),
            ("تنظیم سطح دسترسی", "⚙️"),
            ("کپی نقش", "📋"),
            ("گزارش دسترسی‌ها", "📊")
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
    window = DG18AccessManagementDashboardView()
    window.show()
    sys.exit(app.exec())
