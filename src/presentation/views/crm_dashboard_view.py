from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
class CrmDashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLayoutDirection(Qt.RightToLeft)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        lbl = QLabel('پنل یکپارچه CRM - بازطراحی شده جهت رعایت استانداردهای بصری')
        lbl.setStyleSheet('font-size: 18px; color: #334155; padding: 20px; background: #f8fafc; border-radius: 12px;')
        layout.addWidget(lbl)
        layout.addStretch()