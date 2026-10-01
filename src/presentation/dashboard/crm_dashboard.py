from PySide6.QtWidgets import QGridLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from src.presentation.widgets.dashboard_base import BaseDashboard

class CRMDashboard(BaseDashboard):
    """Implementation of CRM Dashboard (DG02 Analysis)."""
    def init_ui(self):
        self.grid = QGridLayout()
        self.layout.addLayout(self.grid)

        # KPI Cards (Mockup structure per DG02 visual)
        self.grid.addWidget(self._create_kpi_card("مشتریان فعال", "124"), 0, 0)
        self.grid.addWidget(self._create_kpi_card("قراردادهای جاری", "45"), 0, 1)
        self.grid.addWidget(self._create_kpi_card("نرخ تبدیل", "68%"), 0, 2)

    def _create_kpi_card(self, title, value) -> QFrame:
        frame = QFrame()
        frame.setFrameStyle(QFrame.StyledPanel)
        layout = QVBoxLayout(frame)
        lbl_title = QLabel(title)
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        return frame

    def refresh_data(self):
        # Implementation to be connected to Service Layer in next sprint
        pass
