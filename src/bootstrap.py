# Path: src/bootstrap.py
from __future__ import annotations

import logging
import sys
from typing import Optional

from PySide6.QtWidgets import QApplication

from DDV_ERP.config.settings import settings
from DDV_ERP.src.infrastructure.database.lifecycle import DatabaseManager
from DDV_ERP.src.infrastructure.database.registry import register_models
from DDV_ERP.src.presentation.main_window import MainWindow

logger = logging.getLogger("DDV_ERP.Bootstrap")


def setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.logging.level.upper(), logging.INFO),
        format=settings.logging.format_str,
    )


def bootstrap_database() -> DatabaseManager:
    logger.info("Initializing Master Data Registry...")
    register_models()
    db_manager = DatabaseManager()
    db_manager.init_database()
    logger.info("Database Foundation bootstrapped successfully.")
    return db_manager


def run_application() -> int:
    setup_logging()
    logger.info("Starting DDV ERP Application Lifecycle...")
    db_manager = bootstrap_database()

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = MainWindow(db_manager)
    window.show()

    exit_code = app.exec()
    db_manager.close()
    logger.info(f"DDV ERP Application terminated with code: {exit_code}")
    return exit_code


if __name__ == "__main__":
    sys.exit(run_application())
