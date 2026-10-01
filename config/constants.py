# D:\DDV_ERP\config\constants.py - MODIFIED

from typing import Final

class Constants:
    # Global System Constants (Retained)
    APP_NAME: Final[str] = "D.D.Vala ERP"
    APP_CODE: Final[str] = "DDV_ERP"
    DEFAULT_CHARSET: Final[str] = "utf-8"
    DEFAULT_TIMEZONE: Final[str] = "Asia/Tehran"
    
    # حذف شد: ثابت‌های مالی (Business Logic)
    # BASE_CURRENCY: Final[str] = "IRR" 
    # REPORTING_CURRENCY: Final[str] = "USD"
    # DEFAULT_SYSTEM_USER_ID: Final[int] = 1
    
    # حذف شد: ثابت‌های UI (Presentation Layer)
    # SIDEBAR_WIDTH: Final[int] = 280
    # MIN_WINDOW_WIDTH: Final[int] = 1200
    # MIN_WINDOW_HEIGHT: Final[int] = 800

constants = Constants()
