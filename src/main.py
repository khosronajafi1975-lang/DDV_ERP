# -*- coding: utf-8 -*-
"""
D.D.Vala ERP - سامانه یکپارچه برنامه‌ریزی منابع سازمانی و لجستیک بین‌المللی
Enterprise Resource Planning & International Logistics Core Engine
نقطه ورود انحصاری، بوت‌استرپ و ارکستراسیون لایه‌های برنامه
"""

import os
import sys
import logging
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
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QFont, QIcon
from PySide6.QtCore import Qt, QCoreApplication

from src.presentation.main_window import MainWindow
from src.presentation.styles import theme_manager


# -----------------------------------------------------------------------------
# ۴. مدیریت، وارسی سلامت و راه‌اندازی لایه پایگاه داده
# -----------------------------------------------------------------------------
def initialize_database_subsystem() -> bool:
    """
    بررسی، اعتبارسنجی اتصال و راه‌اندازی ساختار پایگاه داده بدون نادیده‌گرفتن خطاها.
    گزارش‌دهی صریح به جای مسکوت‌سازی استثناها.
    """
    logger.info("شروع فاز راه‌اندازی و بازبینی ارتباط با پایگاه داده...")
    
    # اولویت اول: استفاده از پیکربندی استاندارد config/database.py
    try:
        from config.database import init_db, check_db_connection
        logger.info("ماژول config.database با موفقیت لود شد. بررسی پینگ کانکشن...")
        if check_db_connection():
            init_db()
            logger.info("پایگاه داده با موفقیت مقداردهی اولیه شد.")
            return True
        else:
            logger.warning("برقراری اتصال پایگاه داده از طریق config.database ناموفق بود.")
    except ImportError:
        logger.debug("متد check_db_connection در config.database موجود نبود، ادامه بررسی مسیر لایه زیرساخت...")
    except Exception as e:
        logger.error(f"خطای عدم توفیق در راه‌اندازی پایگاه داده از config.database: {str(e)}")
        logger.error(traceback.format_exc())

    # اولویت دوم: بررسی لایه زیرساخت src.infrastructure.database
    try:
        from src.infrastructure.database import session_manager
        logger.info("تلاش برای راه‌اندازی از طریق session_manager لایه زیرساخت...")
        if hasattr(session_manager, "init_db"):
            session_manager.init_db()
            logger.info("پایگاه داده توسط session_manager.init_db() با موفقیت راه‌اندازی شد.")
            return True
        elif hasattr(session_manager, "initialize_database"):
            session_manager.initialize_database()
            logger.info("پایگاه داده توسط session_manager.initialize_database() با موفقیت راه‌اندازی شد.")
            return True
        else:
            logger.error("متد معتبری برای مقداردهی پایگاه داده در session_manager یافت نشد.")
    except Exception as e:
        logger.error(f"خطا در فراخوانی session_manager: {str(e)}")
        logger.error(traceback.format_exc())

    return False


# -----------------------------------------------------------------------------
# ۵. تنظیمات محیط، استایل و تایپوگرافی سازمانی
# -----------------------------------------------------------------------------
def configure_environment_and_dpi():
    """تنظیمات مقیاس‌بندی و تفکیک‌پذیری بالا برای نمایشگرهای مختلف"""
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)


def apply_corporate_typography(app: QApplication):
    """اعمال تایپوگرافی استاندارد فارسی راست‌به‌چپ با فال‌بک‌های امن"""
    preferred_fonts = ["Shabnam", "B Yekan", "Vazirmatn", "IRANSans", "Segoe UI", "Tahoma"]
    font = QFont()
    font.setFamilies(preferred_fonts)
    font.setPointSize(10)
    font.setWeight(QFont.Normal)
    app.setFont(font)


# -----------------------------------------------------------------------------
# ۶. نمایش خطاهای بحرانی اولیه در قالب دیالوگ بومی سیستم‌عامل
# -----------------------------------------------------------------------------
def display_startup_error(title: str, message: str, detailed_text: str = ""):
    """نمایش هشدار بصری در صورت بروز خطای بحرانی در زمان استارت‌آپ"""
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
def main():
    logger.info("=" * 60)
    logger.info("آغاز اجرای فرآیند اصلی DDV_ERP Core Platform...")
    logger.info(f"دایرکتوری ریشه سامانه: {BASE_DIR}")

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

    # مقداردهی و وارسی وضعیت پایگاه داده
    db_initialized = initialize_database_subsystem()
    if not db_initialized:
        logger.warning("سامانه پایگاه داده در دسترس نیست یا اتصال برقرار نشد. ادامه در حالت ایزوله/آفلاین...")

    try:
        logger.info("ساخت و راه‌اندازی پنجره اصلی سیستم (MainWindow)...")
        window = MainWindow()
        window.showMaximized()
        logger.info("پنجره اصلی با موفقیت به کاربر نمایش داده شد.")
    except Exception as exc:
        fatal_error_msg = f"خطای پیش‌بینی‌نشده در ساختار یا رندر پنجره اصلی رخ داد: {str(exc)}"
        logger.critical(fatal_error_msg)
        error_details = traceback.format_exc()
        logger.critical(error_details)
        display_startup_error("خطای اجرای پنجره اصلی", fatal_error_msg, error_details)
        sys.exit(1)

    exit_code = app.exec()
    logger.info(f"اتمام چرخه اجرای سامانه DDV_ERP با کد خروجی: {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
