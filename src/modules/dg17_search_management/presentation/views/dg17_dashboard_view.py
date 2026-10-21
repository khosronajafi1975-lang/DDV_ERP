import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QGridLayout, QPushButton, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox
)

class DG17SearchManagementDashboardView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DDV ERP - مدیریت جستجوگرها (DG-17)")
        self.resize(1400, 950)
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
        title_label = QLabel("مدیریت جستجوگرها - DG17")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; border: none;")
        
        breadcrumb_label = QLabel("مدیریت جستجوگرها   <   داشبورد   <   🏠")
        breadcrumb_label.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(breadcrumb_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Search Icon Frame
        icon_lbl = QLabel("🔍")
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
        desc_text = QLabel("ایجاد، مدیریت و تعریف جستجوگرهای ذخیره شده برای دسترسی سریع به اطلاعات مورد نیاز.")
        desc_text.setStyleSheet("font-size: 12px; color: #1E40AF; border: none; background: transparent;")
        
        desc_lay.addWidget(info_icon)
        desc_lay.addWidget(desc_text)
        desc_lay.addStretch()
        content_layout.addWidget(desc_box)
        
        # 2. Top KPI Cards (5 Cards)
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        
        kpis = [
            ("اجراهای امروز", "156", "بار اجرا", "🕒"),
            ("جستجوهای پرکاربرد", "12", "مورد", "⭐"),
            ("جستجوهای شخصی", "20", "مورد", "🔒"),
            ("جستجوهای عمومی", "28", "مورد", "🔖"),
            ("تعداد جستجوها", "48", "جستجوگر", "📁")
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
            val_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #0F172A; border: none;")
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
        
        # 3. Middle Section (3 Columns: Categories, Recent Searches, Popular Searches)
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(14)
        
        # 3.1. Categories Panel (Right)
        mid_layout.addWidget(self.build_categories_panel(), 1)
        
        # 3.2. Recent Searches Table (Center)
        mid_layout.addWidget(self.build_recent_searches_panel(), 3)
        
        # 3.3. Popular Searches (Left)
        mid_layout.addWidget(self.build_popular_panel(), 1)
        
        content_layout.addLayout(mid_layout)
        
        # 4. Bottom Section (3 Panels: Create Search, Templates, Settings)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(14)
        
        bottom_layout.addWidget(self.build_create_search_panel(), 1)
        bottom_layout.addWidget(self.build_templates_panel(), 1)
        bottom_layout.addWidget(self.build_settings_panel(), 1)
        
        content_layout.addLayout(bottom_layout)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setCentralWidget(central_widget)

    def build_categories_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)
        
        title = QLabel("دسته‌بندی جستجوها")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        categories = [
            ("همه دسته‌بندی‌ها", "48", "#1D4ED8", "#EFF6FF", "📂"),
            ("پرونده‌های حمل", "12", "#64748B", "#F1F5F9", "🚚"),
            ("مشتریان و شرکا", "8", "#64748B", "#F1F5F9", "👥"),
            ("مالی و حسابداری", "7", "#64748B", "#F1F5F9", "💳"),
            ("رانندگان و ناوگان", "6", "#64748B", "#F1F5F9", "🚛"),
            ("کالا و خدمات", "5", "#64748B", "#F1F5F9", "📦"),
            ("گزارش‌ها و تحلیل‌ها", "4", "#64748B", "#F1F5F9", "📊"),
            ("عملیات و وظایف", "3", "#64748B", "#F1F5F9", "📋"),
            ("سایر", "3", "#64748B", "#F1F5F9", "📁")
        ]
        
        for name, count, fg, bg, icon in categories:
            row = QHBoxLayout()
            lbl_name = QLabel(f"{icon}  {name}")
            lbl_name.setStyleSheet("font-size: 12px; color: #334155; border: none;")
            
            badge = QLabel(count)
            badge.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {fg}; background-color: {bg}; padding: 2px 8px; border-radius: 6px; border: none;")
            
            row.addWidget(lbl_name)
            row.addStretch()
            row.addWidget(badge)
            layout.addLayout(row)
            
        layout.addStretch()
        
        more_btn = QPushButton("مشاهده همه دسته‌بندی‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_recent_searches_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        top_bar = QHBoxLayout()
        title = QLabel("جستجوهای اخیر")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        top_bar.addWidget(title)
        top_bar.addStretch()
        
        filter_combo = QComboBox()
        filter_combo.addItems(["همه", "پرونده‌های حمل", "مالی", "عمومی"])
        filter_combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px 8px; font-size: 11px;")
        top_bar.addWidget(filter_combo)
        layout.addLayout(top_bar)
        
        table = QTableWidget(5, 7)
        table.setHorizontalHeaderLabels(["نام جستجوگر", "دسته‌بندی", "نوع", "آخرین اجرا", "اجراها", "مالک", "عملیات"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setStyleSheet("""
            QTableWidget {
                border: none;
                font-size: 11px;
                color: #334155;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #64748B;
                border: none;
                padding: 6px;
                font-weight: bold;
            }
        """)
        
        data = [
            ("⭐ پرونده‌های حمل در حال اجرا", "پرونده‌های حمل", "عمومی", "1404/04/20 10:15", "12", "👥"),
            ("☆ فاکتورهای پرداخت نشده من", "مالی و حسابداری", "شخصی", "1404/04/20 09:45", "8", "👤"),
            ("☆ رانندگان فعال بدون ماموریت", "رانندگان و ناوگان", "عمومی", "1404/04/20 09:30", "6", "👤"),
            ("☆ مشتریان با بیشترین سود", "مشتریان و شرکا", "عمومی", "1404/04/20 09:10", "15", "👥"),
            ("☆ وظایف محول شده به من", "عملیات و وظایف", "شخصی", "1404/04/20 08:55", "7", "💼")
        ]
        
        for row, (name, cat, q_type, last_run, runs, owner) in enumerate(data):
            table.setItem(row, 0, QTableWidgetItem(name))
            table.setItem(row, 1, QTableWidgetItem(cat))
            
            type_item = QTableWidgetItem(q_type)
            type_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 2, type_item)
            
            table.setItem(row, 3, QTableWidgetItem(last_run))
            
            run_item = QTableWidgetItem(runs)
            run_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 4, run_item)
            
            owner_item = QTableWidgetItem(owner)
            owner_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, 5, owner_item)
            
            btn_action = QPushButton("•••")
            btn_action.setStyleSheet("border: 1px solid #E2E8F0; border-radius: 4px; padding: 2px 6px; font-weight: bold; color: #64748B;")
            table.setCellWidget(row, 6, btn_action)
            
        layout.addWidget(table)
        
        more_btn = QPushButton("مشاهده همه جستجوگرها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_popular_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title = QLabel("جستجوهای پرکاربرد")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(title)
        
        populars = [
            ("1", "پرونده‌های حمل در حال اجرا", "پرونده‌های حمل", "اجرا: 45"),
            ("2", "فاکتورهای پرداخت نشده من", "مالی و حسابداری", "اجرا: 38"),
            ("3", "مشتریان با بیشترین سود", "مشتریان و شرکا", "اجرا: 32"),
            ("4", "رانندگان فعال بدون ماموریت", "رانندگان و ناوگان", "اجرا: 29"),
            ("5", "وظایف محول شده به من", "عملیات و وظایف", "اجرا: 26")
        ]
        
        for rank, name, cat, run_count in populars:
            row_box = QFrame()
            row_box.setStyleSheet("background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 6px;")
            r_lay = QHBoxLayout(row_box)
            r_lay.setContentsMargins(6, 4, 6, 4)
            
            star_lbl = QLabel("☆")
            star_lbl.setStyleSheet("font-size: 13px; color: #94A3B8; border: none;")
            
            info_lay = QVBoxLayout()
            info_lay.setSpacing(2)
            n_lbl = QLabel(name)
            n_lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #1E293B; border: none;")
            c_lbl = QLabel(cat)
            c_lbl.setStyleSheet("font-size: 10px; color: #64748B; border: none;")
            info_lay.addWidget(n_lbl)
            info_lay.addWidget(c_lbl)
            
            run_lbl = QLabel(run_count)
            run_lbl.setStyleSheet("font-size: 10px; color: #059669; border: none;")
            
            rank_badge = QLabel(rank)
            rank_badge.setStyleSheet("font-size: 12px; font-weight: bold; color: #3B82F6; background: #EFF6FF; border-radius: 4px; padding: 2px 6px; border: none;")
            
            r_lay.addWidget(star_lbl)
            r_lay.addLayout(info_lay)
            r_lay.addStretch()
            r_lay.addWidget(run_lbl)
            r_lay.addWidget(rank_badge)
            
            layout.addWidget(row_box)
            
        layout.addStretch()
        more_btn = QPushButton("مشاهده همه پرکاربردها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_create_search_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("ساخت جستجوگر جدید")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("🪄")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        # Name Input
        row1 = QHBoxLayout()
        l1 = QLabel("نام جستجوگر")
        l1.setStyleSheet("font-size: 11px; color: #475569; min-width: 70px; border: none;")
        e1 = QLineEdit()
        e1.setPlaceholderText("نام جستجوگر را وارد کنید")
        e1.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px; font-size: 11px;")
        row1.addWidget(l1)
        row1.addWidget(e1)
        layout.addLayout(row1)
        
        # Category Combo
        row2 = QHBoxLayout()
        l2 = QLabel("دسته‌بندی")
        l2.setStyleSheet("font-size: 11px; color: #475569; min-width: 70px; border: none;")
        c1 = QComboBox()
        c1.addItems(["انتخاب دسته‌بندی", "پرونده‌های حمل", "مالی و حسابداری", "رانندگان و ناوگان"])
        c1.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
        row2.addWidget(l2)
        row2.addWidget(c1)
        layout.addLayout(row2)
        
        # Access Type
        row3 = QHBoxLayout()
        l3 = QLabel("نوع دسترسی")
        l3.setStyleSheet("font-size: 11px; color: #475569; min-width: 70px; border: none;")
        c2 = QComboBox()
        c2.addItems(["عمومی", "شخصی", "اشتراکی"])
        c2.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 5px; font-size: 11px;")
        row3.addWidget(l3)
        row3.addWidget(c2)
        layout.addLayout(row3)
        
        layout.addStretch()
        
        btn_submit = QPushButton("ساخت جستجوگر")
        btn_submit.setStyleSheet("""
            QPushButton {
                background-color: #1D4ED8;
                color: #FFFFFF;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1E40AF;
            }
        """)
        layout.addWidget(btn_submit)
        return panel

    def build_templates_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        title_box = QHBoxLayout()
        title = QLabel("قالب‌های جستجو")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("📑")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        templates = [
            ("پرونده‌های حمل در بازه زمانی", "جستجوی پرونده‌های حمل بر اساس تاریخ، مبدأ و مقصد"),
            ("گزارش سود و زیان مشتری", "محاسبه سود و زیان بر اساس مشتری و بازه زمانی"),
            ("لیست فاکتورهای معوق", "فاکتورهای پرداخت نشده بر اساس سررسید"),
            ("بررسی وضعیت ناوگان", "وضعیت ناوگان بر اساس نوع وسیله و وضعیت فنی")
        ]
        
        for t_title, t_desc in templates:
            t_row = QHBoxLayout()
            info_lay = QVBoxLayout()
            info_lay.setSpacing(2)
            
            lbl_t = QLabel(t_title)
            lbl_t.setStyleSheet("font-size: 12px; font-weight: bold; color: #1E293B; border: none;")
            lbl_d = QLabel(t_desc)
            lbl_d.setStyleSheet("font-size: 10px; color: #64748B; border: none;")
            
            info_lay.addWidget(lbl_t)
            info_lay.addWidget(lbl_d)
            
            use_btn = QPushButton("استفاده")
            use_btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid #CBD5E1;
                    background-color: #FFFFFF;
                    color: #1E293B;
                    border-radius: 6px;
                    padding: 4px 10px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #F1F5F9;
                }
            """)
            
            t_row.addLayout(info_lay)
            t_row.addStretch()
            t_row.addWidget(use_btn)
            layout.addLayout(t_row)
            
        layout.addStretch()
        more_btn = QPushButton("مشاهده همه قالب‌ها  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

    def build_settings_panel(self):
        panel = QFrame()
        panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px;")
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)
        
        title_box = QHBoxLayout()
        title = QLabel("تنظیمات جستجو")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B; border: none;")
        icon = QLabel("⚙️")
        icon.setStyleSheet("border: none;")
        title_box.addWidget(title)
        title_box.addWidget(icon)
        title_box.addStretch()
        layout.addLayout(title_box)
        
        settings = [
            ("ذخیره خودکار جستجوها", True),
            ("نمایش جستجوهای عمومی", True),
            ("نمایش جستجوهای شخصی", True),
            ("نمایش جستجوهای اشتراکی", False)
        ]
        
        for s_title, checked in settings:
            row = QHBoxLayout()
            s_lbl = QLabel(s_title)
            s_lbl.setStyleSheet("font-size: 12px; color: #334155; border: none;")
            
            chk = QCheckBox()
            chk.setChecked(checked)
            chk.setStyleSheet("""
                QCheckBox::indicator {
                    width: 18px;
                    height: 18px;
                    border-radius: 4px;
                    border: 1px solid #CBD5E1;
                }
                QCheckBox::indicator:checked {
                    background-color: #2563EB;
                    border-color: #2563EB;
                }
            """)
            
            row.addWidget(s_lbl)
            row.addStretch()
            row.addWidget(chk)
            layout.addLayout(row)
            
        row_limit = QHBoxLayout()
        lim_lbl = QLabel("تعداد نتایج پیش‌فرض")
        lim_lbl.setStyleSheet("font-size: 12px; color: #334155; border: none;")
        lim_combo = QComboBox()
        lim_combo.addItems(["100", "50", "25", "10"])
        lim_combo.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px 8px; font-size: 11px;")
        row_limit.addWidget(lim_lbl)
        row_limit.addStretch()
        row_limit.addWidget(lim_combo)
        layout.addLayout(row_limit)
        
        layout.addStretch()
        more_btn = QPushButton("تنظیمات بیشتر  >")
        more_btn.setStyleSheet("color: #2563EB; font-size: 11px; border: none; background: transparent; text-align: center;")
        layout.addWidget(more_btn)
        return panel

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG17SearchManagementDashboardView()
    window.show()
    sys.exit(app.exec())
