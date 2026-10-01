from __future__ import annotations

import logging
import sys
import os

# Ensure project root is in path to resolve top-level packages (config, src)
sys.path.insert(0, os.getcwd())

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from src.infrastructure.database.lifecycle import DatabaseManager
from src.presentation.main_window import MainWindow

logger = logging.getLogger("DDV_ERP")


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main() -> int:
    setup_logging()
    logger.info("Initializing DDV_ERP runtime environment...")

    app = QApplication(sys.argv)
    app.setApplicationName("DDV ERP")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    db_manager = DatabaseManager()
    try:
        db_manager.init_database()
    except Exception as e:
        logger.warning(f"Database pre-initialization notice: {e}")

    window = MainWindow(db_manager=db_manager)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
