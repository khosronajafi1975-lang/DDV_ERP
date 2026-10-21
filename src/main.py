"""D.D.Vala ERP — نقطهٔ ورود انحصاری سامانه.

این ماژول تنها نقطهٔ ورود اجرایی برنامه است. پیش از این، سه ورودی رقیب
(``src/main.py``، ``src/bootstrap.py`` و ۲۱ اسکریپت ``run_dg*.py``) وجود داشت که
هیچ‌کدام کامل نبودند؛ ``src/bootstrap.py`` حتی با ایمپورت ``DDV_ERP.config`` و
امضای نادرست ``MainWindow`` حتی یک بار هم اجرا نمی‌شد.

چرخهٔ عمر اینجا تعریف می‌شود:

1. پیکربندی لاگ (کنسول + فایل چرخشی)
2. راه‌اندازی زیرساخت پایگاه داده (بدون ساخت خودسرانهٔ جداول)
3. ساخت ``QApplication`` با فونت و راستای صحیح
4. اجرای حلقهٔ رویداد و آزادسازی منابع در ``finally``
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

# اطمینان از قرار گرفتن ریشه پروژه در sys.path (اجرای مستقیم ``python src/main.py``)
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QFont  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from config.logging import logging_config  # noqa: E402
from src.presentation.main_window import MainWindow  # noqa: E402
from src.presentation.styles import resolve_ui_font  # noqa: E402

logger = logging.getLogger("DDV_ERP.Main")

__all__ = ["setup_logging", "init_database", "build_application", "main", "run"]


def setup_logging() -> None:
    """پیکربندی لاگ سامانه: کنسول + فایل چرخشی.

    این تابع هرگز استثنا پرتاب نمی‌کند؛ اگر مسیر فایل قابل نوشتن نبود،
    سامانه باید همچنان با لاگ کنسولی کار کند.
    """
    level = getattr(logging, logging_config.level.upper(), logging.INFO)
    fmt = logging_config.log_format

    root = logging.getLogger()
    root.setLevel(level)
    for handler in list(root.handlers):
        root.removeHandler(handler)

    formatter = logging.Formatter(fmt)

    if logging_config.log_to_console:
        console = logging.StreamHandler(stream=sys.stdout)
        console.setFormatter(formatter)
        root.addHandler(console)

    if logging_config.log_to_file:
        try:
            from config.paths import paths

            log_dir = Path(logging_config.log_dir)
            if not log_dir.is_absolute():
                log_dir = paths.root_dir / log_dir
            log_dir.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_dir / logging_config.log_filename,
                maxBytes=logging_config.max_bytes,
                backupCount=logging_config.backup_count,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            root.addHandler(file_handler)
        except OSError as exc:
            root.warning("امکان فعال‌سازی لاگ فایل وجود ندارد: %s", exc)


def init_database() -> object | None:
    """راه‌اندازی زیرساخت پایگاه داده.

    هرگز جدولی به‌صورت خودسرانه ساخته نمی‌شود (قانون R1): اسکیما در اختیار
    Alembic است. در صورت عدم دسترسی به پایگاه داده، سامانه **همچنان اجرا
    می‌شود** و خطا به‌صورت شفاف در لاگ ثبت می‌گردد.

    Returns
    -------
    object | None
        نمونهٔ ``DatabaseManager`` در صورت موفقیت، وگرنه ``None``.
    """
    try:
        from src.infrastructure.database import DatabaseManager, register_models

        register_models()
        db_manager = DatabaseManager()
        db_manager.init_database()
    except Exception as exc:  # noqa: BLE001 - نبود DB نباید مانع اجرای GUI شود
        logger.error("راه‌اندازی پایگاه داده ناموفق بود: %s", exc, exc_info=True)
        return None

    logger.info("زیرساخت پایگاه داده با موفقیت راه‌اندازی شد.")
    return db_manager


def build_application(argv: list[str] | None = None) -> tuple[QApplication, MainWindow, object | None]:
    """ساخت ``QApplication``، پنجرهٔ اصلی و مدیر پایگاه داده."""
    app = QApplication(argv if argv is not None else sys.argv)
    app.setApplicationName("DDV ERP")
    app.setOrganizationName("D.D.Vala")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setStyle("Fusion")

    font: QFont = resolve_ui_font(10)
    app.setFont(font)
    logger.info("فونت رابط کاربری: %s", font.family() or "پیش‌فرض سیستم‌عامل")

    db_manager = init_database()
    window = MainWindow(db_manager)
    return app, window, db_manager


def main(argv: list[str] | None = None) -> int:
    """نقطهٔ شروع برنامه. کد خروج را برمی‌گرداند."""
    setup_logging()
    logger.info("آغاز چرخهٔ عمر سامانهٔ D.D.Vala ERP ...")

    app, window, db_manager = build_application(argv)
    window.showMaximized()

    try:
        return app.exec()
    finally:
        if db_manager is not None and hasattr(db_manager, "close"):
            try:
                db_manager.close()
            except Exception as exc:  # noqa: BLE001 - آزادسازی نباید اجرا را متوقف کند
                logger.warning("آزادسازی منابع پایگاه داده با خطا مواجه شد: %s", exc)
        logger.info("سامانه با موفقیت خاتمه یافت.")


def run() -> None:
    """نقطهٔ ورود ماژول (``python -m src``)."""
    sys.exit(main())


if __name__ == "__main__":
    run()
