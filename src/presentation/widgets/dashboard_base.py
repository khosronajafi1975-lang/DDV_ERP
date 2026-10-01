# Path: src/presentation/widgets/dashboard_base.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from abc import ABC, abstractmethod
from typing import Optional

class BaseDashboard(QWidget, ABC):
    def __init__(self, title: str, db_manager: Optional[object] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.title = title
        self.db_manager = db_manager
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self._init_ui()

    @abstractmethod
    def _init_ui(self) -> None:
        """Initialize dashboard-specific UI components."""
        pass

    @abstractmethod
    def refresh_data(self) -> None:
        """Refresh dashboard data from database."""
        pass
