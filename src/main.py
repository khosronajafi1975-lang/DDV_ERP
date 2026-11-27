# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - سامانه یکپارچه برنامه‌ریزی منابع سازمانی و لجستیک بین‌المللی
Enterprise Resource Planning & International Logistics Core Engine
نقطه ورود انحصاری، بوت‌استرپ و ارکستراسیون لایه‌های برنامه
"""

from __future__ import annotations

import logging
import os
import sys
import traceback
from pathlib import Path

# -----------------------------------------------------------------------------
# ۱. پیکربندی مسیرهای پایه و رجیستری سیستمی
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# -----------------------------------------------------------------------------
# ۲. راه‌اندازی و تنظیم ساختار لاگینگ استاندارد
# -----------------------------------------------------------------------------
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "ddv_erp_app.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s",
    handlers=[
        logging.FileHandler(str(LOG_FILE), encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("DDV_ERP.Bootstrap")

# -----------------------------------------------------------------------------
# ۳. بارگذاری پیش‌نیازهای رابط کاربری PySide6 و مدیریت تم
# -----------------------------------------------------------------------------
from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from src.presentation.main_window import MainWindow
from src.presentation.styles import theme_manager


# -----------------------------------------------------------------------------
# ۴. مدیریت و وارسی read-only لایه پایگاه داده و مهاجرت‌های Alembic
# -----------------------------------------------------------------------------
def initialize_database_subsystem() -> bool:
    """ثبت مدل‌ها و وارسی اتصال/مهاجرت‌ها با بوت‌استرپ رسمی زیرساخت.

    ``bootstrap_database`` فقط ساختار ORM را ثبت و وضعیت پایگاه داده و
    مهاجرت‌های Alembic را بررسی می‌کند؛ تغییر schema باید با Alembic انجام شود.
    هر شکست در این مرحله بحرانی است و اجرای برنامه را متوقف می‌کند.
    """
    logger.info("شروع ثبت مدل‌ها و وارسی اتصال و مهاجرت‌های پایگاه داده...")
    try:
        from src.infrastructure.database import bootstrap_database

        # verify_schema=True مسیر پیش‌فرض بوت‌استرپ است: اتصال و revision
        # اعمال‌شده را بدون ایجاد/تغییر جداول بررسی می‌کند.
        bootstrap_database(verify_schema=True)
        logger.info("ثبت مدل‌ها و وارسی read-only پایگاه داده موفق بود.")
        return True
    except Exception as exc:
        error_message = (
            "راه‌اندازی سامانه به دلیل در دسترس نبودن پایگاه داده یا نامنطبق/"
            "انجام‌نشده بودن مهاجرت‌های Alembic متوقف شد. اجرای برنامه بدون "
            "پایگاه داده مجاز نیست."
        )
        details = f"{type(exc).__name__}: {exc}\n\n{traceback.format_exc()}"
        logger.critical("وارسی پایگاه داده ناموفق بود: %s", exc)
        logger.critical("جزئیات خطای پایگاه داده:\n%s", traceback.format_exc())
        display_startup_error("خطای بحرانی پایگاه داده", error_message, details)
        sys.exit(1)


# -----------------------------------------------------------------------------
# ۵. تنظیمات محیط، استایل و تایپوگرافی سازمانی
# -----------------------------------------------------------------------------
def configure_environment_and_dpi() -> None:
    """تنظیمات مقیاس‌بندی و تفکیک‌پذیری بالا برای نمایشگرهای مختلف."""
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)


def apply_corporate_typography(app: QApplication) -> None:
    """اعمال تایپوگرافی استاندارد فارسی راست‌به‌چپ با فال‌بک‌های امن."""
    preferred_fonts = [
        "Shabnam",
        "B Yekan",
        "Vazirmatn",
        "IRANSans",
        "Segoe UI",
        "Tahoma",
    ]
    font = QFont()
    font.setFamilies(preferred_fonts)
    font.setPointSize(10)
    font.setWeight(QFont.Normal)
    app.setFont(font)


# -----------------------------------------------------------------------------
# ۶. نمایش خطاهای بحرانی اولیه در قالب دیالوگ بومی سیستم‌عامل
# -----------------------------------------------------------------------------
def display_startup_error(title: str, message: str, detailed_text: str = "") -> None:
    """نمایش هشدار بصری در صورت بروز خطای بحرانی در زمان استارت‌آپ."""
    error_box = QMessageBox()
    error_box.setIcon(QMessageBox.Critical)
    error_box.setWindowTitle(title)
    error_box.setText(message)
    if detailed_text:
        error_box.setDetailedText(detailed_text)
    error_box.setStandardButtons(QMessageBox.Ok)
    error_box.exec()


# -----------------------------------------------------------------------------
# ۷. نقطه ورود اصلی (Main Loop)
# -----------------------------------------------------------------------------
def main() -> None:
    logger.info("=" * 60)
    logger.info("آغاز اجرای فرآیند اصلی DDV_ERP Core Platform...")
    logger.info("دایرکتوری ریشه سامانه: %s", BASE_DIR)

    configure_environment_and_dpi()

    app = QApplication(sys.argv)

    # اعمال سیستم مدیریت تم یکپارچه پیش از ساخت پنجره‌ها
    theme_manager.apply_theme(app)

    app.setApplicationName("DDV_ERP")
    app.setApplicationDisplayName("سامانه جامع لجستیک و حمل و نقل بین‌المللی D.D.Vala")
    app.setOrganizationName("D.D.Vala Logistics")
    app.setOrganizationDomain("ddvala.com")
    app.setLayoutDirection(Qt.RightToLeft)

    apply_corporate_typography(app)

    # Fail-fast: در صورت هر خطای پایگاه داده/مهاجرت، تابع با کد ۱ خاتمه می‌یابد.
    initialize_database_subsystem()

    try:
        logger.info("ساخت و راه‌اندازی پنجره اصلی سیستم (MainWindow)...")
        window = MainWindow()
        window.showMaximized()
        logger.info("پنجره اصلی با موفقیت به کاربر نمایش داده شد.")
    except Exception as exc:
        fatal_error_msg = f"خطای پیش‌بینی‌نشده در ساختار یا رندر پنجره اصلی رخ داد: {exc}"
        error_details = traceback.format_exc()
        logger.critical(fatal_error_msg)
        logger.critical(error_details)
        display_startup_error("خطای اجرای پنجره اصلی", fatal_error_msg, error_details)
        sys.exit(1)

    exit_code = app.exec()
    logger.info("اتمام چرخه اجرای سامانه DDV_ERP با کد خروجی: %s", exit_code)
    sys.exit(exit_code)


def run() -> None:
    """نقطه ورود سازگار با ``python -m src`` و ``src.__main__``."""
    main()


if __name__ == "__main__":
    run()
