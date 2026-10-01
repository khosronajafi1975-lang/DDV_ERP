# src/presentation/views/crm_view.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QScrollArea
)
from PySide6.QtCore import Qt

class CRMView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CRMView")
        self.setLayoutDirection(Qt.RightToLeft)
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: #F4F7FC;")

        container = QWidget()
        container.setStyleSheet("background-color: #F4F7FC;")
        content_layout = QVBoxLayout(container)
        content_layout.setContentsMargins(25, 20, 25, 30)
        content_layout.setSpacing(20)

        content_layout.addWidget(self._build_header_banner())
        content_layout.addWidget(self._build_kpi_cards_section())

        sub_title = QLabel("زیر مجموعه‌ها")
        sub_title.setStyleSheet("font-size: 15px; font-weight: 900; color: #1E293B; border-bottom: 3px solid #0284C7; padding-bottom: 4px; max-width: 110px;")
        content_layout.addWidget(sub_title)

        content_layout.addWidget(self._build_submodules_grid())

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _build_header_banner(self) -> QFrame:
        card = QFrame()
        card.setFixedHeight(120)
        card.setStyleSheet("QFrame { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #EBF3FA, stop:1 #F8FAFC); border-radius: 14px; border: 1px solid #E2E8F0; }")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(25, 15, 25, 15)

        text_layout = QVBoxLayout()
        text_layout.setAlignment(Qt.AlignVCenter)
        title = QLabel("DG02 - مدیریت ارتباط با مشتریان (CRM)")
        title.setStyleSheet("font-size: 19px; font-weight: 900; color: #0F172A; background: transparent; border: none;")
        breadcrumb = QLabel("داشبورد  /  مدیریت ارتباط با مشتریان (CRM) 🏠")
        breadcrumb.setStyleSheet("font-size: 12px; color: #64748B; background: transparent; border: none;")
        desc = QLabel("این بخش شامل مدیریت جامع اطلاعات مشتریان، پیگیری ارتباطات، فرصت‌های فروش، قراردادها، رضایت مشتری و تحلیل عملکرد مشتریان می‌باشد.")
        desc.setStyleSheet("font-size: 12px; color: #475569; margin-top: 3px; background: transparent; border: none;")

        text_layout.addWidget(title)
        text_layout.addWidget(breadcrumb)
        text_layout.addWidget(desc)
        layout.addLayout(text_layout)
        layout.addStretch()

        icon_box = QLabel("📊 CRM")
        icon_box.setStyleSheet("background-color: #0284C7; color: white; font-size: 16px; font-weight: 900; padding: 12px 22px; border-radius: 12px;")
        layout.addWidget(icon_box)
        return card

    def _build_kpi_cards_section(self) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        kpis = [
            ("رضایت مشتری", "4.6 / 5", "↑ 7% نسبت به ماه قبل", "#EF4444", "#FEE2E2", "❤️"),
            ("قراردادهای فعال", "128", "↑ 9% نسبت به ماه قبل", "#F59E0B", "#FEF3C7", "🤝"),
            ("ارتباطات این ماه", "240", "↑ 15% نسبت به ماه قبل", "#10B981", "#D1FAE5", "🎧"),
            ("مشتریان جدید", "86", "↑ 8% نسبت به ماه قبل", "#0284C7", "#E0F2FE", "👤+"),
            ("کل مشتریان", "1,248", "↑ 12% نسبت به ماه قبل", "#8B5CF6", "#EDE9FE", "👥"),
        ]
        for title, val, trend, color, bg_color, icon_text in kpis:
            card = self._create_kpi_card(title, val, trend, color, bg_color, icon_text)
            layout.addWidget(card)
        return widget

    def _create_kpi_card(self, title: str, val: str, trend: str, color: str, bg_color: str, icon_text: str) -> QFrame:
        card = QFrame()
        card.setFixedHeight(105)
        card.setStyleSheet("QFrame { background-color: #FFFFFF; border-radius: 12px; border: 1px solid #E2E8F0; }")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(15, 12, 15, 12)

        icon_lbl = QLabel(icon_text)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setFixedSize(44, 44)
        icon_lbl.setStyleSheet(f"background-color: {bg_color}; color: {color}; border-radius: 22px; font-size: 18px; font-weight: bold; border: none;")

        v_layout = QVBoxLayout()
        v_layout.setSpacing(3)
        v_layout.setAlignment(Qt.AlignVCenter)
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("font-size: 11px; color: #64748B; background: transparent; border: none;")
        val_lbl = QLabel(val)
        val_lbl.setStyleSheet("font-size: 18px; font-weight: 900; color: #0F172A; background: transparent; border: none;")
        trend_lbl = QLabel(trend)
        trend_lbl.setStyleSheet("font-size: 10px; color: #10B981; font-weight: 700; background: transparent; border: none;")

        v_layout.addWidget(t_lbl)
        v_layout.addWidget(val_lbl)
        v_layout.addWidget(trend_lbl)
        layout.addWidget(icon_lbl)
        layout.addLayout(v_layout)
        layout.addStretch()
        return card

    def _build_submodules_grid(self) -> QWidget:
        widget = QWidget()
        grid = QGridLayout(widget)
        grid.setSpacing(15)
        grid.setContentsMargins(0, 0, 0, 0)

        modules = [
            ("01", "مشتریان", "مدیریت اطلاعات اشخاص حقیقی و حقوقی، طبقه‌بندی و سطح‌بندی مشتریان", "👥"),
            ("02", "ارتباطات و تاریخچه", "ثبت و پیگیری تمامی تماس‌ها، ایمیل‌ها، جلسات و مکاتبات با مشتریان", "📞"),
            ("03", "فرصت‌های فروش", "مدیریت فرصت‌های فروش از مرحله ایجاد تا تبدیل به قرارداد", "🎯"),
            ("04", "قراردادها", "ثبت و مدیریت قراردادها و توافقات با مشتریان", "📄"),
            ("05", "پیش فاکتورها و پیشنهادها", "ایجاد و مدیریت پیشنهادهای قیمت و پیش فاکتورها", "📝"),
            ("06", "فاکتورها", "مدیریت فاکتورها و وضعیت پرداخت مشتریان", "💳"),
            ("07", "خدمات به مشتری", "مدیریت درخواست‌ها، شکایات و پیگیری خدمات مشتریان", "🎧"),
            ("08", "سطح‌بندی مشتریان", "تعریف سطوح و گروه‌بندی مشتریان بر اساس معیارهای مختلف", "🏷️"),
            ("09", "تحلیل مشتریان", "تحلیل رفتار، خرید و ارزش طول عمر مشتریان (CLV)", "📊"),
            ("10", "وظایف و پیگیری‌ها", "مدیریت کمپین‌ها، ایمیل مارکتینگ و فعالیت‌های تبلیغاتی", "📢"),
            ("11", "فعالیت‌های بازاریابی", "مدیریت وظایف مرتبط با مشتریان و یادآوری‌ها", "📋"),
            ("12", "اسناد و پیوست‌ها", "مدیریت اسناد، فایل‌ها و پیوست‌های مرتبط با هر مشتری", "📁"),
            ("13", "گزارش‌های CRM", "گزارش‌های جامع از عملکرد فروش و رضایت مشتریان", "📈"),
            ("14", "داشبورد CRM", "تعریف فیلدهای سفارشی، مراحل فروش و تنظیمات ارتباطات", "⚙️"),
            ("15", "تنظیمات CRM", "نمای کلی KPIها و شاخص‌های کلیدی ارتباط با مشتریان", "🎛️"),
            ("16", "پشتیبان‌گیری و بایگانی", "پشتیبان‌گیری دوره‌ای و مدیریت فایل‌های بایگانی", "💾"),
        ]

        row, col = 0, 0
        for code, title, desc, icon in modules:
            card = self._create_submodule_card(code, title, desc, icon)
            grid.addWidget(card, row, col)
            col += 1
            if col == 4:
                col = 0
                row += 1
        return widget

    def _create_submodule_card(self, code: str, title: str, desc: str, icon: str) -> QFrame:
        card = QFrame()
        card.setFixedHeight(115)
        card.setCursor(Qt.PointingHandCursor)
        card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border-radius: 12px; border: 1px solid #E2E8F0; }
            QFrame:hover { border: 1.5px solid #0284C7; background-color: #F8FAFC; }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        top_layout = QHBoxLayout()
        code_badge = QLabel(code)
        code_badge.setStyleSheet("background-color: #0284C7; color: white; font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 6px; border: none;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 13px; font-weight: 800; color: #1E293B; background: transparent; border: none;")
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 18px; background: transparent; border: none;")

        top_layout.addWidget(code_badge)
        top_layout.addSpacing(6)
        top_layout.addWidget(title_lbl)
        top_layout.addStretch()
        top_layout.addWidget(icon_lbl)

        desc_lbl = QLabel(desc)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet("font-size: 10.5px; color: #64748B; line-height: 1.3; background: transparent; border: none;")

        layout.addLayout(top_layout)
        layout.addWidget(desc_lbl)
        layout.addStretch()
        return card
