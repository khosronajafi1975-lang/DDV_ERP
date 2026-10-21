import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QGridLayout, QPushButton, QSizePolicy
)

class DG16NotificationsTasksDashboardView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DDV ERP - مدیریت اعلان‌ها و وظایف (DG-16)")
        self.resize(1300, 850)
        self.setLayoutDirection(Qt.RightToLeft)
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #F8FAFC;")
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)
        
        # Scroll Area for flexibility
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(20)
        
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
        title_label = QLabel("مدیریت اعلان‌ها و وظایف - DG16")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; border: none;")
        
        breadcrumb_label = QLabel("مدیریت اعلان‌ها و وظایف   <   خانه")
        breadcrumb_label.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(breadcrumb_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Icon placeholder for header
        icon_lbl = QLabel("🔔")
        icon_lbl.setStyleSheet("font-size: 32px; background: #EEF2FF; padding: 10px; border-radius: 10px; border: none;")
        header_layout.addWidget(icon_lbl)
        
        content_layout.addWidget(header_frame)
        
        # Subtitle description
        desc_label = QLabel("مدیریت متمرکز اعلان‌های سیستم، یادآوری‌ها، وظایف و پیام‌های داخلی.")
        desc_label.setStyleSheet("font-size: 13px; color: #475569; margin-bottom: 5px;")
        content_layout.addWidget(desc_label)
        
        # 2. Top KPI Cards (5 Cards)
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)
        
        kpi_data = [
            ("اعلان‌های جدید", "24", "جدید", "#3B82F6", "#EFF6FF"),
            ("وظایف من", "18", "در انتظار", "#F59E0B", "#FEF3C7"),
            ("یادآوری‌های امروز", "12", "موعد امروز", "#10B981", "#ECFDF5"),
            ("پیام‌های داخلی", "7", "جدید", "#8B5CF6", "#F5F3FF"),
            ("اطلاعیه‌های سیستمی", "5", "جدید", "#EC4899", "#FDF2F8")
        ]
        
        for title, val, badge, color, bg in kpi_data:
            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    border-radius: 10px;
                    padding: 12px;
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setSpacing(6)
            
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet("font-size: 12px; color: #64748B; border: none;")
            
            mid_lay = QHBoxLayout()
            v_lbl = QLabel(val)
            v_lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {color}; border: none;")
            
            badge_lbl = QLabel(badge)
            badge_lbl.setStyleSheet(f"font-size: 10px; background-color: {bg}; color: {color}; padding: 3px 8px; border-radius: 6px; border: none;")
            
            mid_lay.addWidget(v_lbl)
            mid_lay.addStretch()
            mid_lay.addWidget(badge_lbl)
            
            card_layout.addWidget(t_lbl)
            card_layout.addLayout(mid_lay)
            kpi_layout.addWidget(card)
            
        content_layout.addLayout(kpi_layout)
        
        # 3. Third Row (3 Columns: My Tasks, Reminders, System Notifications)
        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(16)
        
        # Column 1: My Recent Tasks
        col1 = self.create_card_container("وظایف اخیر من", "مشاهده همه وظایف <", [
            ("بررسی پیش‌فاکتور شماره QT-1404-125", "1404/04/30", "بالا", "#FEE2E2", "#DC2626"),
            ("تأیید پرداخت هزینه حمل قابل SH-1404-089", "1404/04/30", "متوسط", "#FEF3C7", "#D97706"),
            ("ارسال اسناد به گمرک بندرعباس", "1404/04/19", "بالا", "#FEE2E2", "#DC2626"),
            ("پیگیری رسیدن کانتینر MSKU-1234567", "1404/04/18", "پایین", "#ECFDF5", "#059669"),
            ("تأیید فاکتور فروش INV-1404-196", "1404/04/18", "متوسط", "#FEF3C7", "#D97706")
        ], is_task=True)
        
        # Column 2: Upcoming Reminders
        col2 = self.create_card_container("یادآوری‌های آینده", "مشاهده همه یادآوری‌ها <", [
            ("تمدید بیمه نامه ناوگان", "1404/04/25", "📅"),
            ("تمدید مجوز ترانزیت", "1404/04/26", "📅"),
            ("جلسه با مشتری شرکت الف", "1404/04/27", "📅")
        ], is_reminder=True)
        
        # Column 3: System Notifications
        col3 = self.create_card_container("اعلان‌های سیستم", "مشاهده همه اعلان‌ها <", [
            ("به‌روزرسانی نرخ ارز", "1404/04/20 09:30", "🔔"),
            ("تغییر وضعیت پرونده SH-1404-05", "1404/04/20 06:40", "🔔"),
            ("اطلاعیه قطعی سامانه گمرک", "1404/04/19 17:15", "🔔")
        ], is_notification=True)
        
        columns_layout.addWidget(col1, 1)
        columns_layout.addWidget(col2, 1)
        columns_layout.addWidget(col3, 1)
        
        content_layout.addLayout(columns_layout)
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        self.setCentralWidget(central_widget)
        
    def create_card_container(self, title, footer_text, items, is_task=False, is_reminder=False, is_notification=False):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Header title inside card
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #1E293B; border: none;")
        layout.addWidget(t_lbl)
        
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #F1F5F9; border: none; max-height: 1px;")
        layout.addWidget(sep)
        
        # Items list
        for item in items:
            item_box = QFrame()
            item_box.setStyleSheet("background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 8px;")
            ib_layout = QHBoxLayout(item_box)
            ib_layout.setContentsMargins(8, 6, 8, 6)
            
            if is_task:
                text, date, priority, bg_c, fg_c = item
                lbl = QLabel(text)
                lbl.setStyleSheet("font-size: 12px; color: #334155; border: none;")
                ib_layout.addWidget(lbl)
                ib_layout.addStretch()
                
                date_lbl = QLabel(date)
                date_lbl.setStyleSheet("font-size: 11px; color: #64748B; border: none;")
                ib_layout.addWidget(date_lbl)
                
                prio_lbl = QLabel(priority)
                prio_lbl.setStyleSheet(f"font-size: 10px; background-color: {bg_c}; color: {fg_c}; padding: 2px 6px; border-radius: 4px; border: none;")
                ib_layout.addWidget(prio_lbl)
                
            elif is_reminder:
                text, date, icon = item
                lbl_icon = QLabel(icon)
                lbl_icon.setStyleSheet("font-size: 16px; border: none;")
                ib_layout.addWidget(lbl_icon)
                
                text_layout = QVBoxLayout()
                text_layout.setSpacing(2)
                l1 = QLabel(text)
                l1.setStyleSheet("font-size: 12px; font-weight: bold; color: #1E293B; border: none;")
                l2 = QLabel(date)
                l2.setStyleSheet("font-size: 11px; color: #64748B; border: none;")
                text_layout.addWidget(l1)
                text_layout.addWidget(l2)
                ib_layout.addLayout(text_layout)
                ib_layout.addStretch()
                
            elif is_notification:
                text, time_str, icon = item
                lbl_icon = QLabel(icon)
                lbl_icon.setStyleSheet("font-size: 16px; border: none;")
                ib_layout.addWidget(lbl_icon)
                
                text_layout = QVBoxLayout()
                text_layout.setSpacing(2)
                l1 = QLabel(text)
                l1.setStyleSheet("font-size: 12px; font-weight: bold; color: #1E293B; border: none;")
                l2 = QLabel(time_str)
                l2.setStyleSheet("font-size: 11px; color: #64748B; border: none;")
                text_layout.addWidget(l1)
                text_layout.addWidget(l2)
                ib_layout.addLayout(text_layout)
                ib_layout.addStretch()
                
            layout.addWidget(item_box)
            
        layout.addStretch()
        
        # Footer link
        footer_btn = QPushButton(footer_text)
        footer_btn.setCursor(Qt.PointingHandCursor)
        footer_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #2563EB;
                border: none;
                font-size: 12px;
                font-weight: bold;
                text-align: right;
            }
            QPushButton:hover {
                color: #1D4ED8;
            }
        """)
        layout.addWidget(footer_btn)
        
        return frame

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG16NotificationsTasksDashboardView()
    window.show()
    sys.exit(app.exec())
