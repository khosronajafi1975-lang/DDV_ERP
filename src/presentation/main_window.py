from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, 
    QListWidget, QListWidgetItem, QLabel, QFrame
)
from PySide6.QtCore import Qt, QSize
from src.presentation.views.shipping_inquiry_view import ShippingInquiryView

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("D.D.Vala ERP - سامانه جامع لجستیک و زنجیره تأمین")
        self.resize(1366, 850)
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---------------- Sidebar ----------------
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("background-color: #0F172A; border-left: 1px solid #1E293B;")
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(10, 20, 10, 20)
        sb_layout.setSpacing(10)

        lbl_logo = QLabel("🚢 D.D.Vala ERP")
        lbl_logo.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: bold; padding: 10px;")
        lbl_logo.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(lbl_logo)

        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet("""
            QListWidget { background-color: transparent; border: none; outline: none; }
            QListWidget::item { color: #94A3B8; padding: 12px 16px; border-radius: 8px; font-size: 13px; margin-bottom: 4px; }
            QListWidget::item:hover { background-color: #1E293B; color: #FFFFFF; }
            QListWidget::item:selected { background-color: #2563EB; color: #FFFFFF; font-weight: bold; }
        """)
        
        items = [
            ("داشبورد مدیریت", 0),
            ("مدیریت پرونده‌ها (حمل)", 1),
            ("مدیریت ارتباط با مشتریان", 2),
            ("مدیریت حمل و نقل", 3),
            ("مدیریت اسناد", 4),
            ("تنظیمات سیستم", 5)
        ]
        for name, _ in items:
            it = QListWidgetItem(name)
            it.setSizeHint(QSize(200, 42))
            self.nav_list.addItem(it)

        self.nav_list.currentRowChanged.connect(self._on_navigation)
        sb_layout.addWidget(self.nav_list)
        sb_layout.addStretch()

        main_layout.addWidget(sidebar)

        # ---------------- Stack Views ----------------
        self.stack = QStackedWidget()
        
        # View 0: Dashboard Placeholder
        dash_widget = QWidget()
        dash_layout = QVBoxLayout(dash_widget)
        lbl_dash = QLabel("داشبورد مدیریتی و گزارشات آماری در دسترس است")
        lbl_dash.setStyleSheet("font-size: 16px; color: #64748B;")
        lbl_dash.setAlignment(Qt.AlignCenter)
        dash_layout.addWidget(lbl_dash)
        self.stack.addWidget(dash_widget)

        # View 1: Shipping Inquiry Form
        self.inquiry_view = ShippingInquiryView()
        self.stack.addWidget(self.inquiry_view)

        main_layout.addWidget(self.stack)
        self.nav_list.setCurrentRow(1)

    def _on_navigation(self, index):
        if index == 1:
            self.stack.setCurrentIndex(1)
        else:
            self.stack.setCurrentIndex(0)
