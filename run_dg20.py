import sys
from PySide6.QtWidgets import QApplication
from src.modules.dg20_foreign_relations.presentation.views.dg20_dashboard_view import DG20ForeignRelationsDashboardView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DG20ForeignRelationsDashboardView()
    window.show()
    sys.exit(app.exec())
