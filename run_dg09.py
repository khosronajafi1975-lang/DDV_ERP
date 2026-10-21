# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.abspath("."))

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt
from src.modules.dg09_documents_correspondence.presentation.views.dg09_dashboard_view import DG09DocumentsCorrespondenceView

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft) # اجبار به راست‌چین در سطح برنامه
    
    win = QMainWindow()
    win.setWindowTitle("D.D.Vala ERP - [DG09] Documents & Correspondence Dashboard")
    win.resize(1300, 800)
    
    view = DG09DocumentsCorrespondenceView()
    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
